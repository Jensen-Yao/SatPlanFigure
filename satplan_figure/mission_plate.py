"""Composable vector panels for one spatial scheduling instance, in 500 pt design units."""
from __future__ import annotations

from pathlib import Path
import json
import math
from matplotlib import patches
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextToPath
import numpy as np

from .templates import _mechanisms as m
from .templates._mission_data import Instance, IDS
from .critic import audit_figure

INK = "#152e41"
STEEL = "#516876"
GRAY = "#a3b2bb"
EDGE = "#c7d4da"
PALE = "#eaf0f3"
ICE = "#f5f8f9"
RED = "#b94e36"
CYAN = "#007c82"
BLUE = "#2759a1"
GOLD = "#e49b28"
WHITE = "white"
PASS = dict(A="#c65b38", B="#16619b", C="#098479", D="#93507b", E="#d6841b", F="#667485")
HEAT = LinearSegmentedColormap.from_list("energy",["#f3f3e6","#f3d694","#f6a54d","#e46132","#bc324a","#711842"])
fmt=m.fmt


def tint(col,strength):
    return tuple(1-strength*(1-v) for v in to_rgb(col))


def poly(ax,points,face,edge="none",lw=.5,z=2,**kwargs):
    ax.add_patch(patches.Polygon(points,closed=True,facecolor=face,edgecolor=edge,
                                 linewidth=lw,zorder=z,joinstyle="round",**kwargs))


def line(ax,x,y,u,v,c=STEEL,w=.65,ls="-",z=3):
    m.line(ax,x,y,u,v,c,w,ls,z)


def txt(ax,x,y,s,size=7.5,c=INK,bold=False,anchor="left"):
    m.label(ax,x,y,s,c,size,anchor,bold)


def title(ax,x,y,w,letter,label):
    txt(ax,x,y,letter,11,INK,True)
    font=FontProperties(size=9.6, weight="bold")
    width=TextToPath().get_text_width_height_descent(label,font,False)[0]
    txt(ax,x+14,y,label,min(9.6,(w-17)*9.6/max(width,1)),INK,True)


def satellite(ax,x,y,scale=1.0):
    """Draw the optical bus, solar panel lattice, coupling booms and lens in a local frame."""
    def at(s,t):
        return x+scale*(s*.965+t*.26), y+scale*(-s*.26+t*.965)
    def shape(coords,col,edge=INK,width=.45,z=8):
        poly(ax,[at(a,b) for a,b in coords],col,edge,width,z)
    def seg(a,b,c=INK,w=.5):
        line(ax,*at(*a),*at(*b),c,w,z=9)
    for sign in (-1,1):
        seg((0,0),(sign*22,0),INK,2.5)
        seg((0,-.6),(sign*22,-.6),"#b0c2cc",.9)
        def pv(i,j):
            return (sign*(16+i*5.2+(j-1.5)*1.5), (j-1.5)*4.2)
        shape([pv(0,0),pv(6,0),pv(6,3),pv(0,3)],"#1d405d",INK,.7,10)
        for row in range(3):
            for col in range(6):
                shape([pv(col+.045,row+.045),pv(col+.955,row+.045),
                       pv(col+.955,row+.955),pv(col+.045,row+.955)],
                      ["#225989","#3573a5","#528ab1"][row],"#bed9e9",.28,11)
        for i in (0,3,6):
            line(ax,*at(*pv(i,0)),*at(*pv(i,3)),INK,.65,z=12)
    shape([(-10,-5),(-3,-11),(10,-10),(5,-4)],"#fff2d8",z=12)
    shape([(-10,-5),(5,-4),(5,8),(-10,6)],"#edb456",z=12)
    shape([(5,-4),(10,-10),(11,2),(5,8)],"#b97b35",z=12)
    for i in range(4):
        line(ax,*at(-8+3*i,-4),*at(-8+3*i,5),"#bd8033",.35,z=13)
    shape([(-5,2),(4,2),(5,11),(-5,11)],"#48647c",z=13)
    for off,rx,ry,col in [(10,6,2.7,"#e1edf1"),(11.5,5.4,2.5,"#0e2b43"),(12,3.1,1.5,"#4292b1")]:
        ax.add_patch(patches.Ellipse(at(0,off),2*rx*scale,2*ry*scale,angle=-15,fc=col,ec=INK,lw=.42,zorder=14))
    line(ax,*at(-3,-11),*at(-5,-15),INK,.7,z=14)
    m.dot(ax,*at(-5,-15),1.05,GOLD,INK,.4)


def edge_trace(ax,mask,xy,color,width=1.05,ls="-",z=4):
    for r,c in zip(*np.where(mask)):
        for dr,dc in [(-1,0),(0,1),(1,0),(0,-1)]:
            if 0<=r+dr<8 and 0<=c+dc<8 and mask[r+dr,c+dc]:
                continue
            u,v=c+.5+dc*.5,r+.5+dr*.5
            line(ax,*xy(u-dr*.5,v-dc*.5),*xy(u+dr*.5,v+dc*.5),color,width,ls,z)


def footprint(ax,x,y,I,spec):
    key=spec["focus"]
    color=PASS[key]
    def P(u,v):
        return x+116+14.6*(u-4)-11.5*(v-4), y+107+4.85*(u-4)+6.2*(v-4)
    def cell(u,v):
        return [P(u,v),P(u+1,v),P(u+1,v+1),P(u,v+1)]
    # A thin elevated plane keeps the spatial registration legible in print.
    for a,b,clr in [((0,8),(8,8),"#d9e2e4"),((8,0),(8,8),"#a8bec7")]:
        u,v=P(*a),P(*b)
        poly(ax,[u,v,(v[0],v[1]+4),(u[0],u[1]+4)],clr,EDGE,.35)
    for r in range(8):
        for c in range(8):
            poly(ax,cell(c,r),HEAT(I.heat[r,c]/I.heat.max()),WHITE,.45)
    mask=I.masks[key]
    edge_trace(ax,mask,P,WHITE,2.15)
    edge_trace(ax,mask,P,color,1.1,z=5)
    # Thin dashed centreline between sampled rows, with a single instantaneous field of view.
    cells=[(int(r),np.where(mask[r])[0]) for r in range(8) if mask[r].any()]
    r,cs=cells[len(cells)//2]
    base=[P(cs.min(),r),P(cs.max()+1,r),P(cs.max()+1,r+1),P(cs.min(),r+1)]
    mid=P(cs.mean()+.5,r+.5)
    sensor=(x+98,y+32)
    poly(ax,base,tint(color,.82),WHITE,.8,6)
    for k in range(4):
        poly(ax,[sensor,base[k],base[(k+1)%4]],"#4ea3c7","none",0,6,alpha=.105)
    left=min(base,key=lambda a:a[0]); right=max(base,key=lambda a:a[0])
    for v in [left,right]:
        line(ax,*sensor,*v,color,.62,z=7)
    line(ax,*sensor,*mid,color,.56,":",7)
    for first,last in zip(cells,cells[1:]):
        line(ax,*P(first[1].mean()+.5,first[0]+.5),*P(last[1].mean()+.5,last[0]+.5),color,.6,"--",7)
    xx=np.linspace(5,228,70)
    yy=20-.055*(xx-94)+.00078*(xx-94)**2
    ax.plot(x+xx,y+yy,color=STEEL,lw=.7,ls=(0,(5,2)),zorder=3)
    m.arrow(ax,x+xx[-5],y+yy[-5],x+xx[-1],y+yy[-1],STEEL,.75)
    satellite(ax,x+95,y+20,.94)
    txt(ax,x+166,y+8,"Flight direction",7.25,STEEL)
    txt(ax,x+4,y+50,"Sensor field",7.0,STEEL)
    txt(ax,x+4,y+59,"of view",7.0,STEEL)
    line(ax,x+47,y+54,x+70,y+54,STEEL,.5)
    line(ax,x+70,y+54,sensor[0]+(left[0]-sensor[0])*.4,sensor[1]+(left[1]-sensor[1])*.4,STEEL,.5,z=7)
    txt(ax,x+160,y+50,"Imaging strip "+key,7.6,color,True)
    txt(ax,x+160,y+60,f"{mask.sum()} cells   ·   {fmt(I.value(key))} units",7,STEEL)
    r,cs=cells[0]
    pt=P(cs.max()+1,r)
    line(ax,x+180,y+67,*pt,color,.6,z=7)
    m.dot(ax,*pt,1.65,color,WHITE,.5)
    txt(ax,x+4,y+162,"Cell demand",7.1,STEEL)
    m.scale(ax,x+63,y+162,0,fmt(I.heat.max()),width=71)
    txt(ax,x+233,y+162,"8 × 8 grid",7.1,STEEL,False,"right")


def swatch(ax,x,y,size,I,key):
    step=size/8
    for r in range(8):
        for c in range(8):
            m.rect(ax,x+step*c,y+step*r,step,step,PASS[key] if I.masks[key][r,c] else PALE,WHITE,.15)
    m.rect(ax,x,y,size,size,"none",EDGE,.34)


def windows(ax,x,y,I,spec):
    left=x+49
    step=147/I.end
    def time(t):return left+step*t
    txt(ax,x+1,y+6,"Strip",7.15,STEEL,True)
    txt(ax,x+49,y+6,"Acquisition window (min)",7.15,STEEL,True)
    txt(ax,x+233,y+6,"Raw gain",7.15,STEEL,True,"right")
    line(ax,x,y+15,x+234,y+15,EDGE,.5)
    for t in np.linspace(0,I.end-I.gap,6):
        line(ax,time(t),y+17,time(t),y+136,EDGE,.45,":")
        txt(ax,time(t),y+143,fmt(t),6.9,STEEL,False,"center")
    for n,i in enumerate(IDS):
        yy=y+26+n*19.5
        u,v=I.times[i]
        cl=PASS[i]
        txt(ax,x+2,yy,i,8.4,cl,True)
        swatch(ax,x+17,yy-7.8,15.6,I,i)
        line(ax,left,yy,time(I.end),yy,PALE,.64)
        m.rect(ax,time(u),yy-4.4,(v-u)*step,8.8,cl,zorder=4)
        if I.gap: m.rect(ax,time(v),yy-4.4,I.gap*step,8.8,"#ebeff1",STEEL,.45,hatch="///",zorder=4)
        txt(ax,x+230,yy,fmt(I.value(i)),8,INK,True,"right")
    for i,j in I.conflicts:
        a,b=I.times[i]; c,d=I.times[j]
        mx=time((c+min(d,b+I.gap))*.5)
        line(ax,mx,y+26+IDS.index(i)*19.5+5,mx,y+26+IDS.index(j)*19.5-5,RED,1.3,z=5)
    m.rect(ax,x+1,y+158,11,7,"#ebeff1",STEEL,.5,hatch="///")
    txt(ax,x+17,y+161.5,f"{fmt(I.gap)} min slew",7,STEEL)
    line(ax,x+93,y+158,x+93,y+165,RED,1.4)
    pairs="  ".join("–".join(pair) for pair in I.conflicts)
    txt(ax,x+99,y+161.5,"Conflicts   "+(pairs if len(pairs)<23 else str(len(I.conflicts))) if pairs else "No conflicts",7,RED,True)


def mosaic(ax,x,y,L,I,s,ghost="",mono=False):
    d=L/8
    def xy(c,r):return x+d*c,y+d*r
    for r in range(8):
        for c in range(8):
            observed=[i for i in s if I.masks[i][r,c]]
            color=HEAT(.15+.85*I.heat[r,c]/I.heat.max()) if mono else PALE
            if len(observed)==1:color=tint(PASS[observed[0]],.37+.6*I.heat[r,c]/I.heat.max())
            if len(observed)>1:color=INK
            m.rect(ax,*xy(c,r),d,d,color,WHITE,.46)
            if len(observed)>1:
                line(ax,*xy(c+.15,r+.85),*xy(c+.85,r+.15),WHITE,.64)
    m.rect(ax,x,y,L,L,"none",EDGE,.5)
    for i in s:edge_trace(ax,I.masks[i],xy,PASS[i],.83)
    for i in ghost:edge_trace(ax,I.masks[i],xy,PASS[i],.74,"--")


def repair(ax,x,y,I,spec):
    a,b=[move[1] for move in I.moves]
    names=["Incumbent","Destroy "+ " + ".join(I.input["remove"]),"Insert "+a,"Insert "+b]
    loc=[x+55,x+182,x+309,x+436]
    for j,(s,name,cx) in enumerate(zip(I.states,names,loc)):
        txt(ax,cx,y+5,name,8.15,INK,True,"center")
        mosaic(ax,cx-42,y+17,84,I,s,I.input["remove"] if j==1 else "")
        for pos,letter in enumerate(s):
            at=cx+(pos-(len(s)-1)/2)*20
            txt(ax,at,y+112,letter,8.2,PASS[letter],True,"center")
            if pos>0:m.arrow(ax,at-15,y+112,at-5,y+112,GRAY,.62)
        txt(ax,cx,y+127,f"{fmt(I.value(s))} / {fmt(I.total)}",8.1,INK,True,"center")
        if j:
            dx=cx-63.5
            m.arrow(ax,dx-14,y+60,dx+14,y+60,STEEL,1)
            diff=I.value(s)-I.value(I.states[j-1])
            txt(ax,dx,y+49,("+" if diff>=0 else "−")+fmt(abs(diff)),7.4,CYAN if diff>=0 else RED,True,"center")
    line(ax,x+3,y+141,x+490,y+141,EDGE,.55)
    m.rect(ax,x+4,y+151,9,9,INK);line(ax,x+5,y+159,x+12,y+152,WHITE,.7)
    txt(ax,x+18,y+155.5,"Overlap counted once",7.1,STEEL)
    m.rect(ax,x+133,y+151,9,9,PALE,EDGE,.4)
    txt(ax,x+147,y+155.5,"Uncovered",7.1,STEEL)
    m.rect(ax,x+215,y+151,9,9,WHITE,RED,.7,linestyle="--")
    txt(ax,x+229,y+155.5,"Removed",7.1,STEEL)
    txt(ax,x+489,y+155.5,f"Demand captured    {I.value(I.initial)/I.total:.1%}  →  {I.value(I.repaired)/I.total:.1%}",8,CYAN,True,"right")

def choices(ax,x,y,I,spec):
    # Candidate nodes contain the *new* cells, with only a faint trace of the retained plan.
    baseline=y+87
    for j,tag in enumerate(["Retained", "Insertion 1","Updated","Insertion 2","Repaired"]):
        cx=[26,136,242,354,462][j]
        txt(ax,x+cx,y+4,tag,7.8,STEEL,True,"center")
    for j,s in enumerate(I.states[1:]):
        cx=x+[26,242,462][j]
        mosaic(ax,cx-23,baseline-23,46,I,s)
        txt(ax,cx,baseline-35," · ".join(s),8,INK,True,"center")
        txt(ax,cx,baseline+35,fmt(I.value(s))+" units",7.7,INK,True,"center")
    for j,(moves,best) in enumerate(I.moves):
        cx=x+136+218*j
        left=x+[26,242][j]+25
        right=x+[242,462][j]-25
        for ix,(key,score) in enumerate(moves.items()):
            yy=baseline+(ix-(len(moves)-1)*.5)*29.5
            hot=key==best
            clr=CYAN if hot else (RED if score is None else GRAY)
            ax.add_patch(patches.FancyArrowPatch((left,baseline),(cx-35,yy),arrowstyle="-|>",mutation_scale=6,
                         connectionstyle="arc3,rad="+str((yy-baseline)*.0025),
                         color=clr,lw=1.4 if hot else .6,linestyle="--" if score is None else "-",zorder=2 if hot else 1))
            if hot:
                m.rect(ax,cx-33,yy-12,67,24,tint(CYAN,.085),CYAN,.65)
                m.arrow(ax,cx+35,yy,right,baseline,CYAN,1.4,connectionstyle="arc3,rad="+str((yy-baseline)*.002))
            txt(ax,cx-27,yy,key,8,PASS[key],True)
            tile=19/8
            used=I.union(I.states[1+j])
            for r in range(8):
                for c in range(8):
                    ink=PALE
                    if used[r,c]:ink="#bfccd0"
                    elif I.masks[key][r,c]:ink=PASS[key]
                    m.rect(ax,cx-16+c*tile,yy-9.5+r*tile,tile,tile,ink,WHITE,.11,zorder=3)
            if score is None:
                line(ax,cx-15,yy+8,cx+2,yy-8,RED,.97,z=4)
            txt(ax,cx+29,yy,("+"+fmt(score)) if score is not None else "Clash",
                7.6 if score is not None else 6.6,CYAN if hot else RED if score is None else STEEL,hot,"right")
    txt(ax,x+244,y+161,"Scores count only newly covered demand. Dashed branches violate the slew gap.",7,STEEL,False,"center")


def overlap(ax,x,y,I,spec):
    key=spec["contrast"]
    chosen=I.states[2]
    a=I.masks[key]
    b=I.union(chosen)
    d=14.8
    def xy(c,r):return x+1+c*d,y+14+r*d
    for r in range(8):
        for c in range(8):
            hit=a[r,c]
            both=hit and b[r,c]
            fill=INK if both else (PASS[key] if hit else ("#dae4e8" if b[r,c] else ICE))
            m.rect(ax,*xy(c,r),d,d,fill,WHITE,.45)
            if hit:
                txt(ax,*xy(c+.5,r+.5),fmt(I.heat[r,c]),6.9,WHITE,True,"center")
    edge_trace(ax,a,xy,PASS[key],1.05)
    tx=x+132
    txt(ax,tx,y+18,"Strip "+key+" after "+" + ".join(chosen),8.4,INK,True)
    for j,(msg,n,col) in enumerate([
            ("Raw demand",I.value(key),STEEL),
            ("Already covered",I.value(key)-I.gain(chosen,key),INK),
            ("Marginal gain",I.gain(chosen,key),PASS[key])]):
        ty=y+45+j*23
        m.rect(ax,tx,ty-3.5,6,7,col)
        txt(ax,tx+10,ty,msg,7.1,col,j==2)
        txt(ax,x+232,ty,fmt(n),8.7,col,True,"right")
    line(ax,tx,y+78,x+233,y+78,GRAY,.5)
    v=I.moves[-1][1]
    txt(ax,tx,y+119,"Selected strip "+v,7.1,CYAN,True)
    txt(ax,x+232,y+119,"+"+fmt(I.gain(chosen,v)),8.7,CYAN,True,"right")
    txt(ax,x+1,y+153,"Cell values show original demand within strip "+key+".",7.0,STEEL)


def cumulative(ax,x,y,I,spec):
    u=x+27
    v=y+133
    high=I.total
    def X(t):return u+194*t/I.end
    def Y(f):return v-104*f/high
    for n in range(5):
        yy=Y(high*n/4)
        line(ax,u,yy,x+224,yy,EDGE,.46,":")
        txt(ax,u-4,yy,str(n*25),6.8,STEEL,False,"right")
    for j,(s,color) in enumerate([(I.initial,RED),(I.repaired,CYAN)]):
        start=x+6+j*114
        line(ax,start,y+7,start+12,y+7,color,1.55,"--" if not j else "-")
        txt(ax,start+16,y+7,s+"    "+f"{I.value(s)/high:.1%}",7.6,color,True)
        times=[0]+[I.times[t][1] for t in s]+[I.end]
        score=[I.value(s[:k]) for k in range(len(s)+1)]+[I.value(s)]
        ax.step([X(t) for t in times],[Y(f) for f in score],where="post",lw=1.4,ls="--" if not j else "-",color=color,zorder=3)
        for k,key in enumerate(s):
            xx=X(times[k+1]); yy=Y(score[k+1])
            m.dot(ax,xx,yy,2.3,color,WHITE,.4)
            txt(ax,xx+3,yy+6 if not j else yy-7,key,7,color,True)
    for t in np.linspace(0,I.end-I.gap,6):
        xx=X(t)
        txt(ax,xx,v+8,fmt(t),6.7,STEEL,False,"center")
    txt(ax,x+125,y+157,"Acquisition end time (min)",7.1,STEEL,False,"center")
    ax.text(x+2,y+80,"Demand (%)",fontsize=7,rotation=90,ha="center",va="center",color=STEEL)


def tracks(ax,x,y,I,spec):
    for j,key in enumerate(IDS):
        xx=x+3+82*j
        txt(ax,xx+3,y+11,key,9.6,PASS[key],True)
        txt(ax,xx+70,y+11,fmt(I.value(key))+" units",7.25,STEEL,False,"right")
        d=8.9
        def xy(c,r):return xx+c*d,y+26+r*d
        for r in range(8):
            for c in range(8):
                val=I.heat[r,c]/I.heat.max()
                col=HEAT(val) if I.masks[key][r,c] else tint("#758998",.07+.27*val)
                m.rect(ax,*xy(c,r),d,d,col,WHITE,.42)
        edge_trace(ax,I.masks[key],xy,PASS[key],1.0)
        start,end=I.times[key]
        txt(ax,xx+35.6,y+111,f"{fmt(start)}–{fmt(end)} min",7.35,INK,True,"center")
        txt(ax,xx+35.6,y+124,str(I.masks[key].sum())+" cells",7.1,STEEL,False,"center")
    line(ax,x+3,y+137,x+489,y+137,EDGE,.5)
    txt(ax,x+4,y+153,"Demand inside each footprint",7.25,STEEL)
    m.scale(ax,x+126,y+153,"0",fmt(I.heat.max()),width=84)
    txt(ax,x+489,y+153,"Raw gains include cells shared by other strips.",7.15,STEEL,False,"right")


def frontier(ax,x,y,I,spec):
    values=[(int(I.union(s).sum()),f,s) for f,s in I.trials]
    lo=min(t[0] for t in values)-1
    hi=max(t[0] for t in values)+1
    low=min(t[1] for t in values);high=max(t[1] for t in values)
    span=max(1,high-low)
    def X(n):return x+29+188*(n-lo)/(hi-lo)
    def Y(v):return y+127-98*(v-low)/span
    power=10**math.floor(math.log10(span/3.5))
    tick=next(t*power for t in (1,2,2.5,5,10) if t*power>=span/3.5)
    for h in np.arange(math.ceil(low/tick)*tick,high+1e-7,tick):
        line(ax,x+28,Y(h),x+222,Y(h),EDGE,.5,":")
        txt(ax,x+23,Y(h),fmt(h),6.6,STEEL,False,"right")
    for n in range(lo+1,hi,max(1,math.ceil((hi-lo)/7))):
        txt(ax,X(n),y+142,n,6.75,STEEL,False,"center")
    txt(ax,x+125,y+157,"Distinct cells observed",7.1,STEEL,False,"center")
    txt(ax,x+3,y+4,"Demand captured (units)",7.1,STEEL)
    for ix,(n,v,s) in enumerate(values):
        xx,yy=X(n),Y(v)
        focus=ix==0 or n==hi-1 and not any(t[0]==n for t in values[:ix]) or s==I.initial
        color=CYAN if ix==0 else RED if s==I.initial else BLUE if focus else "#94aab7"
        m.dot(ax,xx,yy,3.5 if focus else 2.7,color,WHITE,.55)
        if focus:
            txt(ax,xx,yy-9 if ix==0 or n!=hi-1 else yy+10,s+" · "+fmt(v),6.9,color,True,"center")
    line(ax,x+28,y+134,x+221,y+134,GRAY,.6)


def weights(ax,x,y,I,spec):
    before=I.weights/I.weights.sum()
    after=I.after/I.after.sum()
    maximum=max(*before,*after)*1.1
    def X(p):return x+53+145*p/maximum
    txt(ax,x+3,y+7,"Prior",7.3,STEEL)
    m.dot(ax,x+28,y+7,2.7,WHITE,STEEL,.9)
    txt(ax,x+48,y+7,"Updated",7.3,CYAN)
    m.dot(ax,x+84,y+7,2.7,CYAN,CYAN,.9)
    txt(ax,x+233,y+7,"Reaction   "+fmt(I.factor),7.25,STEEL,False,"right")
    for j,t in enumerate(["Random","Worst","Related","Spatial"]):
        yy=y+37+j*25
        txt(ax,x+3,yy,t,7.45,INK,True)
        line(ax,X(0),yy,X(maximum),yy,PALE,2)
        line(ax,X(before[j]),yy,X(after[j]),yy,CYAN,1.35)
        m.dot(ax,X(before[j]),yy,3.2,WHITE,STEEL,1)
        m.dot(ax,X(after[j]),yy,2.25,CYAN,WHITE,.43)
        txt(ax,x+233,yy,f"{after[j]:.1%}",7.65,CYAN,True,"right")
    for val in np.linspace(0,maximum,4):
        txt(ax,X(val),y+133,f"{val:.0%}",6.8,STEEL,False,"center")
    txt(ax,x+117,y+155,"Operator selection probability",7.25,STEEL,False,"center")

PANELS={fn.__name__:fn for fn in (footprint,windows,repair,overlap,choices,cumulative,tracks,frontier,weights)}

def draw(instance, spec, stem, profile_id="nature-science"):
    from .mission_design import validate
    validate(spec,instance)
    ax=m.canvas(profile_id,207*len(spec["rows"])-6)
    bb=0
    for j,row in enumerate(spec['rows']):
        top=j*207
        if j:line(ax,4,top-4,496,top-4,EDGE,.65)
        for col,panel in enumerate(row):
            xx=4+col*255
            title(ax,xx,top+10,492 if len(row)==1 else 237,chr(97+bb),spec["titles"][panel])
            PANELS[panel](ax,xx,top+26,instance,spec)
            bb+=1
    return m.save(ax,stem)


def export(inst,spec,stem,profile_id="nature-science"):
    outputs=draw(inst,spec,stem,profile_id)
    report=audit_figure(outputs["png"],outputs["pdf"],profile_id)
    doc={"design":spec,"input":inst.input,"calculations":inst.evidence(),
         "issues":[i.__dict__ for i in report.issues],"metrics":report.metrics}
    stem.with_suffix(".json").write_text(json.dumps(doc,indent=2,ensure_ascii=False),encoding="utf8")
    if not report.passed:
        raise ValueError(str(report.issues))
    return {"pdf":str(outputs["pdf"]),"score":report.score,"warnings":doc["issues"]}
