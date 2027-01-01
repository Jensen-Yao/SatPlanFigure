"use strict";
const $ = id => document.getElementById(id);
const figures = {
  planning: {
    title: "三次观测，如何覆盖更多需求？",
    text: "先从 ACD 移除 A、D，保留 C。再按新增收益插入 B、E。相同的观测次数，多覆盖了 4 个网格。",
    metric: "202 → <b>221</b><small>净收益增加 19，满足需求的比例从 73.5% 提高到 80.4%。</small>",
    alt: "卫星成像几何、六个观测时间窗和一次 ALNS 破坏修复的空间效果"
  },
  search: {
    title: "为什么选择 E，放弃 D？",
    text: "已有 B、C 时，D 的原值是 89，其中 64 已被覆盖。E 的原值只有 50，却全部来自尚未观测的网格。",
    metric: "D +25　<b>E +50</b><small>新增收益按首次覆盖的网格权重计算。</small>",
    alt: "两次贪心插入的候选分支、D 与现有观测的重叠以及按时间累计的收益"
  },
  tradeoff: {
    title: "覆盖格数与净收益如何权衡？",
    text: "ADF 覆盖 46 格，BCE 覆盖 42 格。后者捕获了更多高权重需求，净收益反而高出 1。",
    metric: "ADF 220　<b>BCE 221</b><small>下方可逐一比较所有可行的三次观测方案。</small>",
    alt: "六条观测带的需求分布、可行方案的覆盖与收益关系，以及重复覆盖对新增收益的影响"
  }
};
let active = "planning", oldView = false;
function showFigure(name) {
  active = name;
  const item = figures[name];
  $("paper").src = name + ".webp";
  $("paper").alt = item.alt;
  $("number").textContent = "图 0" + (Object.keys(figures).indexOf(name) + 1) + "　/　ALNS";
  $("title").textContent = item.title;
  $("insight").textContent = item.text;
  $("takeaway").innerHTML = item.metric;
  document.querySelectorAll("[data-figure]").forEach(b => b.setAttribute("aria-pressed", b.dataset.figure === active));
  $("downloads").replaceChildren();
  for (const ext of ["pdf", "svg", "png", "webp", "json"]) {
    const link = document.createElement("a");
    link.download = link.href = name + "." + ext;
    link.textContent = ext.toUpperCase();
    link.title = ext === "json" ? "下载布局与算例数据" : "下载 " + link.textContent;
    $("downloads").append(link);
  }
}
document.querySelectorAll("[data-figure]").forEach(b => b.onclick = () => showFigure(b.dataset.figure));
showFigure(active);
function view(old) {
  oldView = old;
  $("full").src = old ? "../trials/architecture.webp" : $("paper").src;
  $("full").alt = old ? "上版四栏式卫星规划架构图" : $("paper").alt;
  $("view-title").textContent = old ? "上版 · 四栏框架" : $("number").textContent;
  $("switch").textContent = old ? "查看新版" : "对照上版四栏图";
  $("full").classList.remove("large");
  $("zoom").textContent = "原始尺寸";
  if (!$("viewer").open) $("viewer").showModal();
}
$("previous").onclick = () => view(true);
$("enlarge").onclick = () => view(false);
$("switch").onclick = () => view(!oldView);
$("close").onclick = () => $("viewer").close();
$("zoom").onclick = $("full").onclick = () => {
  $("zoom").textContent = $("full").classList.toggle("large") ? "适应屏幕" : "原始尺寸";
};

// Mirrors satplan_figure/templates/_mission_data.py DEFAULT. Cells are row-major.
const ids = Array.from("ABCDEF");
const starts = [0,3,8,12,15,21], lengths = [4,4,3,4,3,4], slew = 1;
const tracks = [[1,2],[-1,3],[-1,1],[1,4],[-1,5],[1,0]];
const colors = ["#b64e2f","#186496","#097f76","#925078","#c87d16","#637488"];
const cells = Array.from({length:64}, (_, k) => {
  const r = Math.floor(k/8), c = k%8;
  const weight = 1 + (7*r+5*c)%4 + Math.max(0,10-3*Math.abs(c-5)-2*Math.abs(r-3));
  const hits = ids.filter((_,i) => {
    const [direction, offset] = tracks[i];
    const first = offset + Math.floor((direction === 1 ? r : 7-r)/2);
    return c >= first && c < first+2;
  });
  return {r,c,weight,hits};
});
const total = cells.reduce((sum,cell) => sum+cell.weight,0);
const intersect = (s,cell) => cell.hits.filter(id => s.includes(id));
function score(s) {
  return cells.reduce((sum,cell) => sum + (intersect(s,cell).length ? cell.weight : 0),0);
}
function clash(a,b) {
  const i = Math.min(ids.indexOf(a),ids.indexOf(b));
  const j = Math.max(ids.indexOf(a),ids.indexOf(b));
  return starts[i]+lengths[i]+slew > starts[j];
}
const triples = [];
for (let i=0;i<6;i++) for (let j=i+1;j<6;j++) for (let k=j+1;k<6;k++) {
  const [a,b,c] = [ids[i],ids[j],ids[k]];
  if (!clash(a,b) && !clash(a,c) && !clash(b,c)) triples.push(a+b+c);
}
triples.sort((a,b) => score(b)-score(a) || a.localeCompare(b));
$("alternatives").innerHTML = triples.map(t => '<button data-plan="'+t+'">'+t+'<span>'+score(t)+'</span></button>').join("");
let chosen = "BCE", heat = false, timer;
const horizon = starts[5] + lengths[5] + slew;
const rows = ids.map((id,i) => {
  const button = document.createElement("button");
  button.className = "track";
  button.style.setProperty("--color",colors[i]);
  button.innerHTML = '<strong>'+id+'</strong><span>'+starts[i]+'–'+(starts[i]+lengths[i])+'</span>'+
      '<span class="trackline"><i class="band"></i></span><span>'+score(id)+'</span><span class="action"></span>';
  const bar = button.querySelector(".band");
  bar.style.left = 100*starts[i]/horizon+"%";
  bar.style.width = 100*lengths[i]/horizon+"%";
  bar.style.setProperty("--gap",100*slew/lengths[i]+"%");
  button.onclick = () => {
    stop();
    if (chosen.includes(id)) return draw(chosen.replace(id,""));
    const other = Array.from(chosen).find(x => clash(id,x));
    if (other || chosen.length === 3) {
      $("message").textContent = other ? id+" 与 "+other+" 的时间窗冲突，请先取消 "+other+"。" : "已选满 3 次，请先取消一条观测带。";
      return;
    }
    draw(chosen+id);
  };
  $("tracks").append(button);
  return button;
});
for (let n=0;n<=25;n+=5) {
  const tick = document.createElement("span");
  tick.textContent = n;
  tick.style.left = 100*n/horizon+"%";
  $("ticks").append(tick);
}

// Choose legible text against each actual swatch, including intermediate shades.
function paint(el, a, b, fraction) {
  const channels = color => color.match(/[0-9a-f]{2}/gi).map(h => parseInt(h,16));
  const end = channels(b);
  const rgb = channels(a).map((n,i)=>Math.round(n+(end[i]-n)*fraction));
  const light = rgb.map(n=>n/255).map(x=>x<=.04045 ? x/12.92 : ((x+.055)/1.055)**2.4);
  const luminance = .2126*light[0]+.7152*light[1]+.0722*light[2];
  el.style.background = "rgb("+rgb.join(",")+")";
  el.style.color = luminance > .179 ? "#000" : "#fff";
}
function draw(s, detail) {
  chosen = Array.from(s).sort().join("");
  const value = score(chosen);
  const raw = Array.from(chosen).reduce((sum,x) => sum+score(x),0);
  let covered = 0;
  $("grid").replaceChildren();
  cells.forEach(cell => {
    const el = document.createElement("span");
    const incl = intersect(chosen,cell), fraction = cell.weight/13;
    el.textContent = cell.weight;
    el.className = "cell";
    if (incl.length) covered++;
    if (heat) {
      const ramp = ["#fbf4d9","#fdbe6e","#e56b3c","#85203c"];
      const i = Math.min(2,Math.floor((cell.weight-1)/4));
      paint(el,ramp[i],ramp[i+1],(cell.weight-1)/4-i);
    } else if (incl.length>1) {
      el.classList.add("overlap");
    } else if (incl.length) {
      const color = colors[ids.indexOf(incl[0])];
      paint(el,"#ffffff",color,.54+.40*fraction);
    } else {
      el.style.background = "#edf2f4";
      el.style.color = "#516672";
    }
    el.setAttribute("role","img");
    el.title = "第 "+(cell.r+1)+" 行，第 "+(cell.c+1)+" 列，需求 "+cell.weight+"，"+(incl.length ? incl.join("、")+" 覆盖" : "未覆盖");
    el.setAttribute("aria-label",el.title);
    $("grid").append(el);
  });
  $("legend").innerHTML = heat ? '低 <i class="ramp"></i> 高　需求权重 1–13' :
     Array.from(chosen).map(id => '<i style="background:'+colors[ids.indexOf(id)]+'"></i>'+id).join(" ")+'<i class="overlap"></i>重叠 <i style="background:#edf2f4"></i>未覆盖';
  rows.forEach((b,i) => {
    const id = ids[i], selected = chosen.includes(id);
    const other = Array.from(chosen).find(x => clash(id,x));
    const action = selected ? "✓ 已选" : other ? "与 "+other+" 冲突" : chosen.length===3 ? "已满" : "+"+(score(chosen+id)-value);
    b.querySelector(".action").textContent = action;
    b.setAttribute("aria-pressed",selected);
    b.setAttribute("aria-disabled",!selected && Boolean(other || chosen.length===3));
    b.title = selected ? "取消 "+id+"，净收益减少 "+(value-score(chosen.replace(id,""))) : action.startsWith("+") ? "新增收益 "+action : action;
  });
  $("plan").textContent = chosen || "—";
  $("count").textContent = s.length+" / 3";
  $("cells").textContent = covered;
  $("duplicate").textContent = raw-value;
  $("value").textContent = value;
  $("message").textContent = detail || (s.length ? "原值总和 "+raw+" − 重复收益 "+(raw-value)+" = "+value+"，占全部需求的 "+(value/total*100).toFixed(1)+"%。" : "选择一条观测带，右侧数字表示新增收益。");
  document.querySelectorAll("[data-plan]").forEach(b => b.setAttribute("aria-pressed", b.dataset.plan === chosen));
}
function stop() {
  clearTimeout(timer);
  timer = null;
  $("play").textContent = "▶ 演示一次破坏与修复";
}
$("mode").onclick = () => {
  heat = !heat;
  $("grid-title").textContent = heat ? "网格需求" : "观测覆盖";
  $("mode").setAttribute("aria-pressed",heat);
  $("mode").textContent = heat ? "返回覆盖图" : "查看需求热力图";
  draw(chosen);
};
document.querySelectorAll("[data-plan]").forEach(b => b.onclick = () => { stop();draw(b.dataset.plan); });
$("clear").onclick = () => { stop();draw(""); };
$("play").onclick = () => {
  if (timer) return stop();
  if (heat) $("mode").click();
  const steps = ["ACD","C","BC","BCE"];
  const notes = ["初始排程 ACD，净收益 202。","移除 A 和 D，保留 C，净收益降到 74。","插入 B，新增 97。接下来 D 只增加 25，E 可增加 50。","插入 E，净收益达到 221，比初始排程多 19。"];
  $("play").textContent = "Ⅱ 停止演示";
  function step(i) {
    draw(steps[i],notes[i]);
    if (i===steps.length-1) stop();
    else timer = setTimeout(()=>step(i+1),1600);
  }
  step(0);
};
draw(chosen);
