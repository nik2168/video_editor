"""comet-final: comet-5-even geometry, optically centred, plus a simplified small-size cut and an export set."""
import math, sys, subprocess
from pathlib import Path
OUT=Path(sys.argv[1]); P="#ebe2d9"; K="#141210"; C=512; ROT=-30
R,TH,GAP=318,136,50
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
def rotp(x,y):
    t=math.radians(ROT); dx,dy=x-C,y-C
    return C+dx*math.cos(t)-dy*math.sin(t), C+dx*math.sin(t)+dy*math.cos(t)
def geom(small):
    comet=(752,512,112)
    rows=[(440,-46,64),(360,46,64)] if small else [(440,-66,44),(350,0,44),(460,66,44)]
    trails=[]
    for x0,dy,h in rows:
        x1=comet[0]-math.sqrt(comet[2]**2-dy*dy)-(36 if small else 30); trails.append((x0,dy,h,x1))
    return comet,trails
def offset(small):  # optical centring: centre the ink bounding box
    comet,trails=geom(small); pts=[]
    for d in range(GAP,361-GAP): t=math.radians(d); pts.append((C+(R+TH/2)*math.cos(t),C+(R+TH/2)*math.sin(t)))
    for s in (1,-1):
        cx,cy=C+R*math.cos(math.radians(GAP)),C+s*R*math.sin(math.radians(GAP))
        pts+= [(cx+TH/2*math.cos(math.radians(k)),cy+TH/2*math.sin(math.radians(k))) for k in range(0,360,5)]
    cx,cy,cr=comet; pts+=[(cx+cr*math.cos(math.radians(k)),cy+cr*math.sin(math.radians(k))) for k in range(0,360,5)]
    for x0,dy,h,x1 in trails: pts+=[(x0,C+dy-h/2),(x0,C+dy+h/2),(x1,C+dy-h/2),(x1,C+dy+h/2)]
    r=[rotp(*p) for p in pts]; xs=[p[0] for p in r]; ys=[p[1] for p in r]
    return C-(min(xs)+max(xs))/2, C-(min(ys)+max(ys))/2
def mark(f,small=False,scale=1.0):
    comet,trails=geom(small); ox,oy=offset(small)
    a=math.radians(GAP); p1=f"{C+R*math.cos(a):.1f} {C+R*math.sin(a):.1f}"; p2=f"{C+R*math.cos(a):.1f} {C-R*math.sin(a):.1f}"
    b=f'<path d="M{p1} A{R} {R} 0 1 1 {p2}" fill="none" stroke="{f}" stroke-width="{TH}" stroke-linecap="round"/>'
    b+=f'<circle cx="{comet[0]}" cy="{comet[1]}" r="{comet[2]}" fill="{f}"/>'
    b+="".join(f'<rect x="{x0}" y="{C+dy-h/2}" width="{x1-x0:.1f}" height="{h}" rx="{h/2}" fill="{f}"/>' for x0,dy,h,x1 in trails)
    return f'<g transform="translate({C} {C}) scale({scale}) translate({-C+ox:.1f} {-C+oy:.1f}) rotate({ROT} {C} {C})">{b}</g>'
def svg(body,size=1024,bg=True):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="{size}" height="{size}">'
            + (f'<rect width="1024" height="1024" fill="{P}"/>' if bg else "") + body + '</svg>')
files={  # name: (svg text, pixel size)
 "comet-final":               (svg(mark(K)),1024),
 "comet-final-black":         (svg(mark(K),bg=False),1024),
 "comet-final-light":         (svg(mark(P),bg=False),1024),
 "comet-final-small":         (svg(mark(K,small=True)),1024),
 "comet-avatar-800":          (svg(mark(K,scale=0.86),800),800),
 "comet-watermark-150":       (svg(mark(P,small=True,scale=0.92),150,bg=False),150),
 "comet-favicon-48":          (svg(mark(K,small=True,scale=0.95),48),48),
}
for n,(s,px) in files.items():
    f=OUT/f"{n}.svg"; f.write_text(s)
    subprocess.run([CHROME,"--headless=new","--disable-gpu","--hide-scrollbars","--default-background-color=00000000",
                    f"--window-size={px},{px}",f"--screenshot={OUT/(n+'.png')}",f.as_uri()],check=True,capture_output=True)
for n in ("comet-avatar-800","comet-watermark-150","comet-favicon-48"): (OUT/f"{n}.svg").unlink()   # raster-only exports
print(offset(False), offset(True))
