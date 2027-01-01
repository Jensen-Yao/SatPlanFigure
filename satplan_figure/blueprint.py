"""Compact, deterministic geometric hints from a local reference raster.

No OCR or scene understanding. Rows and columns are projection cuts through
low-ink bands. Rectangles describe compact fills or enclosed spaces, not
necessarily workflow nodes. Measurements are independent of catalog labels.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage


def _hex(rgb: np.ndarray) -> str:
    return "#%02X%02X%02X" % tuple(int(v) for v in rgb)


def _colors(pixels: np.ndarray, limit: int) -> list[str]:
    """Select distinct frequent colors, keeping original values within each bin."""
    if len(pixels) == 0:
        return []
    pixels = pixels[:: max(1, len(pixels) // 24000)].astype(np.int32)
    bins = (pixels >> 4) @ np.array([256, 16, 1], dtype=np.int32)
    counts = np.bincount(bins)
    colors = []
    for i in np.argsort(-counts)[:48]:
        if not counts[i]:
            break
        color = np.median(pixels[bins == i], axis=0)
        if all(np.linalg.norm(color - other) >= 50 for other in colors):
            colors.append(color)
        if len(colors) == limit:
            break
    return [_hex(c) for c in colors]


def _bands(profile: np.ndarray, lo: int, hi: int, boxes: list[tuple], axis: int) -> list[tuple[int, int]]:
    """Find low-ink gutters without splitting an enclosed rectangular area."""
    span = hi - lo
    threshold = min(0.032, profile[lo:hi].mean() * 0.17)
    covered = np.zeros(len(profile), dtype=bool)
    for box in boxes:
        covered[box[axis]:box[axis + 2]] = True
    quiet = (profile[lo:hi] <= threshold) & ~covered[lo:hi]
    if len(boxes) >= 3:
        # If adjacent rows are joined by arrowheads, ordinary projections
        # miss their separator. Allow a little ink between aligned frames.
        for sl, in ndimage.find_objects(ndimage.label(~covered)[0]):
            a, b = sl.start, sl.stop
            if a <= lo or b >= hi or b - a > 0.15 * span:
                continue
            strip = profile[a:b]
            if strip.mean() < 0.34 and strip.min() < 0.09:
                quiet[a - lo:b - lo] = True
    changes = np.diff(np.r_[0, quiet, 0])
    candidates = []
    for start, stop in zip(np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)):
        if stop - start < max(2, 0.013 * span):
            continue
        a, b = lo + int(start), lo + int(stop)
        score = (b - a) * (1 - 0.65 * min(1, profile[a:b].mean() / threshold))
        candidates.append((score, a, b))
    cuts = []
    for _, a, b in sorted(candidates, reverse=True):
        left = max([lo] + [end for _, end in cuts if end <= a])
        right = min([hi] + [start for start, _ in cuts if start >= b])
        # Isolated edge labels and tight text lines do not make panels.
        if min(a - left, right - b) < 0.12 * span:
            continue
        if min(profile[left:a].sum(), profile[b:right].sum()) < profile.sum() * 0.055:
            continue
        cuts.append((a, b))
        if len(cuts) == 3:
            break
    return sorted(cuts)


def _segments(lo, hi, cuts):
    return list(zip([lo] + [b for _, b in cuts], [a for a, _ in cuts] + [hi]))


def _divider(pixels: np.ndarray) -> tuple[int, int] | None:
    """Look for a thin, pale rule with white space on both sides."""
    n = len(pixels)
    if n < 60:
        return None
    profile = (pixels >= 25).mean(axis=1)
    marks = ndimage.find_objects(ndimage.label(profile > 0.88)[0])
    cuts = []
    pad = max(3, round(n * 0.015))
    for sl, in marks:
        a, b = sl.start, sl.stop
        if a < 0.14 * n or b > 0.86 * n or b - a > pad:
            continue
        if np.median(pixels[sl]) > 130:
            continue
        if max(profile[a-pad:a].mean(), profile[b:b+pad].mean()) < 0.05:
            cuts.append((a, b))
    if len(cuts) == 1:
        return cuts[0]
    if len(cuts) >= 3:
        # Repeated rules inside a table do not delimit panels. A large
        # completely blank break after that table can separate a new panel.
        gaps = _bands(profile, 0, n, [], 0)
        largest = max(gaps, key=lambda x: x[1] - x[0], default=(0, 0))
        if largest[1] - largest[0] >= n * 0.075:
            return largest
    return None


def _ruled_panels(contrast, x0, y0, x1, y1):
    """Support spanning panels: e.g. two upper axes above a full-width strip."""
    crop = contrast[y0:y1, x0:x1]
    yc = _divider(crop)
    xc = _divider(crop.T)
    if not (xc or yc):
        return None
    cuts_x = [(x0 + xc[0], x0 + xc[1])] if xc else []
    cuts_y = [(y0 + yc[0], y0 + yc[1])] if yc else []
    panels = []
    for a, b in _segments(y0, y1, cuts_y):
        for lft, rgt in _segments(x0, x1, cuts_x):
            sub = contrast[a:b, lft:rgt]
            local_x = _divider(sub.T) if not cuts_x else None
            local_y = _divider(sub) if not cuts_y else None
            xs = [(lft + local_x[0], lft + local_x[1])] if local_x else []
            ys = [(a + local_y[0], a + local_y[1])] if local_y else []
            for t, d in _segments(a, b, ys):
                for l, r in _segments(lft, rgt, xs):
                    panels.append((l, t, r, d))
    return cuts_x, cuts_y, panels


def _avoid_axes(cuts: list[tuple], strong: np.ndarray, span: int) -> list[tuple]:
    """Reject cuts crossing long axis lines, e.g. between Gantt bars."""
    if not cuts:
        return []
    size = (span // 4) | 1
    blocked = ndimage.grey_opening(strong, size=(size, 1), mode="constant").any(axis=1)
    kept = []
    for a, b in cuts:
        mid = (a + b) // 2
        if blocked[mid]:
            continue
        # Preserve the whole axis in its panel even if a faint endpoint
        # extends past the bars into the projected low-ink interval.
        start = mid
        while start > a and not blocked[start - 1]:
            start -= 1
        end = mid + 1
        while end < b and not blocked[end]:
            end += 1
        if end - start >= 2:
            kept.append((start, end))
    return kept


def _bbox(mask: np.ndarray) -> tuple[int, int, int, int]:
    ys = np.flatnonzero(mask.any(axis=1))
    xs = np.flatnonzero(mask.any(axis=0))
    return int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1


def _rectangles(strong: np.ndarray) -> list[tuple]:
    """Use both polarities so connecting lines need not separate outlined boxes."""
    h, w = strong.shape
    found = []
    for inverse, mask in ((False, strong), (True, ~strong)):
        labels, _ = ndimage.label(mask)
        counts = np.bincount(labels.ravel())
        for idx, (ys, xs) in enumerate(ndimage.find_objects(labels), 1):
            x, y, right, bottom = xs.start, ys.start, xs.stop, ys.stop
            if inverse and (x == 0 or y == 0 or right == w or bottom == h):
                continue  # Open background.
            width, height = right - x, bottom - y
            area = width * height
            if width < 0.055 * w or height < 0.04 * h or not 0.003 < area / mask.size < 0.85:
                continue
            if counts[idx] < 0.58 * area:
                continue
            # A filled circle has good total occupancy but sparse outer strips.
            shape = labels[ys, xs] == idx
            dx, dy = max(1, width // 10), max(1, height // 10)
            if min(shape[:dy].mean(), shape[-dy:].mean(),
                   shape[:, :dx].mean(), shape[:, -dx:].mean()) < 0.54:
                continue
            found.append((area, (x, y, right, bottom)))
    largest = sorted(found, reverse=True)[:16]
    return sorted((box for _, box in largest), key=lambda b: (b[1], b[0]))


def analyze_layout(image_path: Path, figure_type: str = "") -> dict:
    """Measure a raster in [0,1] canvas coordinates. Always return JSON-ready data."""
    try:
        with Image.open(image_path) as source:
            source = ImageOps.exif_transpose(source)
            original_w, original_h = source.size
            source.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
            rgba = source.convert("RGBA")
            canvas = Image.new("RGB", source.size, "white")
            canvas.paste(rgba, mask=rgba.getchannel("A"))
            rgb = np.asarray(canvas, dtype=np.int16)
    except (OSError, ValueError, Image.DecompressionBombError):
        return {"status": "unavailable", "confidence": "none",
                "limitations": "Reference raster missing or unreadable. No geometry measured."}

    h, w, _ = rgb.shape
    # Median perimeter resists small labels touching the page boundary.
    edges = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    background = np.median(edges, axis=0).astype(np.int16)
    contrast = np.max(np.abs(rgb - background), axis=2)
    ink = contrast >= 25
    aspect = original_w / original_h
    base = {
        "image_size_px": [original_w, original_h],
        "aspect_ratio": round(aspect, 3),
        "background": _hex(background),
        "whitespace_fraction": round(1 - float(ink.mean()), 3),
    }
    if ink.sum() < max(12, ink.size * 0.0005):
        return {**base, "status": "blank", "confidence": "none",
                "limitations": "Insufficient contrast against the border. No layout inferred."}

    def norm(x0, y0, x1, y1):
        return [round(v, 3) for v in (x0 / w, y0 / h, x1 / w, y1 / h)]

    x0, y0, x1, y1 = _bbox(ink)
    strong = contrast >= 82
    rects = _rectangles(strong)
    ruled = _ruled_panels(contrast, x0, y0, x1, y1)
    if ruled:
        vertical, horizontal, panels = ruled
    else:
        vertical = _bands(ink[y0:y1].mean(axis=0), x0, x1, rects, 0)
        horizontal = _bands(ink[:, x0:x1].mean(axis=1), y0, y1, rects, 1)
        if figure_type == "schedule-gantt":
            horizontal = _avoid_axes(horizontal, strong, y1 - y0)
            vertical = _avoid_axes(vertical, strong.T, x1 - x0)
        panels = [(l, t, r, d) for t, d in _segments(y0, y1, horizontal)
                  for l, r in _segments(x0, x1, vertical)]
    regions = []
    min_ink = max(3, ink.sum() * 0.01)
    for left, top, right, bottom in panels:
        local = ink[top:bottom, left:right]
        if local.sum() < min_ink:
            continue
        a, b, c, d = _bbox(local)
        pixels = rgb[top:bottom, left:right][local]
        regions.append({"bbox": norm(left + a, top + b, left + c, top + d),
                        "ink_fraction": round(float(local.mean()), 3),
                        "dominant": _colors(pixels, 1)[0]})
    boxes = [norm(*box) for box in rects]
    palette = _colors(rgb[ink], 6)
    reliable = min(w, h) >= 128 and 0.015 < ink.mean() < 0.88
    confidence = "medium" if reliable and (len(regions) > 1 or boxes) else "low"
    arrangement = (f"Use the {len(regions)} ruled regions as separate placement guides. "
                   if ruled else f"Projection gives {len(horizontal)+1} row band(s) and "
                   f"{len(vertical)+1} column band(s). ")
    hint = (
        f"Set height to {1/aspect:.3f} times the print width. "
        f"{arrangement}"
        "For Matplotlib convert bbox to [x0, 1-y1, x1-x0, y1-y0]. "
    )
    if confidence == "low":
        hint += "Use the aspect and palette only. Choose the layout from the study design."
    elif figure_type == "schedule-gantt":
        hint += "Align time panels to the same x limits. Set durations from the schedule."
    elif figure_type == "spatiotemporal-grid":
        hint += "Keep map scale and color limits comparable across related panels. Use real grid data."
    elif len(boxes) >= 2:
        hint += "Group matching box edges into alignment guides. Confirm nodes and links from the method."
    else:
        hint += "Use the gaps for spacing. Only separate panels that match the study design."
    return {
        **base, "status": "ok", "confidence": confidence,
        "coordinates": "Normalized [x0,y0,x1,y1], origin top left, y down",
        "content_bbox": norm(x0, y0, x1, y1),
        "gutters": {"vertical": [[round(a / w, 3), round(b / w, 3)] for a, b in vertical],
                    "horizontal": [[round(a / h, 3), round(b / h, 3)] for a, b in horizontal]},
        "palette": palette, "regions": regions, "boxes": boxes, "drawing_hint": hint,
        "limitations": (
            "Pixel estimates only. Whitespace approximates the border color. "
            "Gaps can cross lines, and boxes are up to 16 rectangular areas, including fills or axes. "
            "No labels, arrow directions, scientific meaning or values inferred."
        ),
    }
