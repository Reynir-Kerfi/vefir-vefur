import math,random,sys
W,H=1440,900; S=46; CX,CY=720,470
def P(x,y,z=0): return (CX+(x-y)*.866*S, CY+(x+y)*.5*S-z*S)
def XY(u,v): return ((u+v)/2,(v-u)/2)
NIGHT=False; LIF={}; SK=[]; SH=[]; GL=[]
def rgb(c): return [int(c[i:i+2],16) for i in (1,3,5)]
def col(c,k=1.0):
    r,g,b=rgb(c); r,g,b=[v*k for v in (r,g,b)]
    if k>1: 
        r,g,b=[min(255,v) for v in (r,g,b)]
    if NIGHT: r,g,b=r*.30+10,g*.36+18,b*.50+36
    return '#%02x%02x%02x'%tuple(max(0,min(255,round(v))) for v in (r,g,b))
def f(p): return ' '.join('%.1f,%.1f'%q for q in p)
def poly(p,c,k=1,ex=''): return f'<polygon points="{f(p)}" fill="{col(c,k)}" {ex}/>'
def raw(p,c,ex=''): return f'<polygon points="{f(p)}" fill="{c}" {ex}/>'
def ell(x,y,rx,ry,c,k=1,ex=''): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col(c,k)}" {ex}/>'
def line(p,c,w,k=1,ex=''): return f'<polyline points="{f(p)}" fill="none" stroke="{col(c,k)}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {ex}/>'
def add(v,s): SK.append((v,s))
def shadow(pts): SH.append(raw([P(*p) for p in pts],'#0d2a30','opacity=".20"'))
KX,KY,KT=.74,1.0,1.1   # right face, left face, top
def box(x,y,z,w,d,h,c,top=None):
    a,b,p,q=x-w/2,x+w/2,y-d/2,y+d/2; t=z+h
    return (poly([P(a,q,z),P(b,q,z),P(b,q,t),P(a,q,t)],c,KY)+poly([P(b,p,z),P(b,q,z),P(b,q,t),P(b,p,t)],c,KX)
      +poly([P(a,p,t),P(b,p,t),P(b,q,t),P(a,q,t)],top or c,KT))
def shbox(x,y,w,d,h):
    a,b,p,q=x-w/2,x+w/2,y-d/2,y+d/2; L=h*.75
    shadow([(a,p),(a,q),(b,q),(b+L,q-L),(b+L,p-L),(a+L,p-L)])
# faces: 'L' (+y, runs along x)  'R' (+x, runs along y, left->right on screen = q..p)
def fl(x,y,w,d,z): return lambda s,t:P(x-w/2+s,y+d/2,z+t)
def fr(x,y,w,d,z): return lambda s,t:P(x+w/2,y+d/2-s,z+t)
def rect(F,s,t,w,h,c,k=1): return poly([F(s,t),F(s+w,t),F(s+w,t+h),F(s,t+h)],c,k)
def win(F,s,t,w,h,k=1,frame='#FFFDF8'):
    o=rect(F,s-.06,t-.06,w+.12,h+.12,frame,k)
    if NIGHT:
        o+=raw([F(s,t),F(s+w,t),F(s+w,t+h),F(s,t+h)],'#FFD27A'); m=F(s+w/2,t+h/2); GL.append((m[0],m[1],52))
    else: o+=rect(F,s,t,w,h,'#5E93A6',k*1.05)+poly([F(s,t+h),F(s+w*.55,t+h),F(s,t+h*.35)],'#A9CFD6',k)
    o+=line([F(s+w/2,t),F(s+w/2,t+h)],frame,2,k)
    return o
def door(F,s,w,h,c,k=1): 
    m=F(s+w*.78,h*.5); return rect(F,s-.06,0,w+.12,h+.06,'#FFFDF8',k)+rect(F,s,0,w,h,c,k)+ell(m[0],m[1],2,2,'#F0B23E')
def gable(x,y,w,d,h,r,wall,roof,z=0,ov=.18,axis='x',deco=None,rdeco=None):
    shbox(x,y,w,d,h+r*.6)
    o=box(x,y,z,w,d,.14,'#8b8f8c'); zz=z+.14; o+=box(x,y,zz,w,d,h,wall); t=zz+h
    if axis=='x': # gable on R
        o+=poly([P(x-w/2-ov,y-d/2-ov,t-ov*r/(d/2)),P(x+w/2+ov,y-d/2-ov,t-ov*r/(d/2)),P(x+w/2+ov,y,t+r),P(x-w/2-ov,y,t+r)],roof,.7)
        o+=poly([P(x+w/2,y-d/2,t),P(x+w/2,y+d/2,t),P(x+w/2,y,t+r)],wall,KX)
        L,R=fl(x,y,w,d,zz),fr(x,y,w,d,zz)
        if deco:o+=deco(L,R)
        e=t-ov*r/(d/2)
        o+=poly([P(x+w/2,y,t+r),P(x+w/2+ov,y,t+r),P(x+w/2+ov,y-d/2-ov,e),P(x+w/2,y-d/2-ov,e)],roof,.6)
        A=[P(x-w/2-ov,y+d/2+ov,e),P(x+w/2+ov,y+d/2+ov,e),P(x+w/2+ov,y,t+r),P(x-w/2-ov,y,t+r)]
        G=lambda s,q:P(x-w/2-ov+s*(w+2*ov),y+(d/2+ov)*(1-q),e+(t+r-e)*q)
        o+=poly(A,roof,1.06)
        if rdeco:o+=rdeco(G)
        o+=line([A[0],A[1],A[2]],'#FFFDF8',4,.95)+line([A[2],P(x+w/2+ov,y-d/2-ov,e)],'#FFFDF8',4,.8)
    else:
        e=t-ov*r/(w/2)
        o+=poly([P(x-w/2-ov,y-d/2-ov,e),P(x-w/2-ov,y+d/2+ov,e),P(x,y+d/2+ov,t+r),P(x,y-d/2-ov,t+r)],roof,1.1)
        o+=poly([P(x-w/2,y+d/2,t),P(x+w/2,y+d/2,t),P(x,y+d/2,t+r)],wall,KY)
        L,R=fl(x,y,w,d,zz),fr(x,y,w,d,zz)
        if deco:o+=deco(L,R)
        A=[P(x+w/2+ov,y+d/2+ov,e),P(x+w/2+ov,y-d/2-ov,e),P(x,y-d/2-ov,t+r),P(x,y+d/2+ov,t+r)]
        G=lambda s,q:P(x+(w/2+ov)*(1-q),y+d/2+ov-s*(d+2*ov),e+(t+r-e)*q)
        o+=poly(A,roof,.82)
        if rdeco:o+=rdeco(G)
        o+=poly([P(x,y+d/2,t+r),P(x,y+d/2+ov,t+r),P(x-w/2-ov,y+d/2+ov,e),P(x-w/2-ov,y+d/2,e)],roof,.7)
        o+=line([A[1],A[0],A[3]],'#FFFDF8',4,.9)+line([A[3],P(x-w/2-ov,y+d/2+ov,e)],'#FFFDF8',4,1)
    return o
def Q(G,s,t,w,h,c,k=1): return poly([G(s,t),G(s+w,t),G(s+w,t+h),G(s,t+h)],c,k)
def chimney(x,y,z,c='#8d5a4a'): return box(x,y,z,.34,.34,.7,c)
def ground(u,v,ru,rv,n=22,seed=1,wob=.08):
    R=random.Random(seed); pts=[]
    for i in range(n):
        a=2*math.pi*i/n; k=1+R.uniform(-wob,wob); pts.append(XY(u+ru*k*math.cos(a),v+rv*k*math.sin(a)))
    return pts
def smooth(pts):
    n=len(pts); d='M%.1f,%.1f'%((pts[0][0]+pts[-1][0])/2,(pts[0][1]+pts[-1][1])/2)
    for i in range(n):
        a=pts[i]; b=pts[(i+1)%n]; d+=' Q%.1f,%.1f %.1f,%.1f'%(a[0],a[1],(a[0]+b[0])/2,(a[1]+b[1])/2)
    return d+'Z'
def blob(pts,z,c,k=1,ex='',scale=1,c0=(0,0)):
    pp=[P(c0[0]+(x-c0[0])*scale,c0[1]+(y-c0[1])*scale,z) for x,y in pts]
    return f'<path d="{smooth(pp)}" fill="{col(c,k)}" {ex}/>'
def spruce(u,v,h=1.5,z=0):
    x,y=XY(u,v); o=''; a=P(x,y,z); SH.append(f'<ellipse cx="{a[0]+h*14:.1f}" cy="{a[1]-1:.1f}" rx="{h*19:.1f}" ry="{h*6:.1f}" fill="#0d2a30" opacity=".2"/>')
    o+=line([a,P(x,y,z+.3)],'#6b4a35',5)
    for i in range(3):
        b=z+.22+i*h*.26; r=h*(.33-.075*i); q=P(x,y,b); t=P(x,y,b+h*.48); rr=r*S
        o+=f'<path d="M{q[0]-rr:.1f},{q[1]:.1f} Q{q[0]:.1f},{q[1]+rr*.62:.1f} {q[0]+rr:.1f},{q[1]:.1f} L{t[0]:.1f},{t[1]:.1f}Z" fill="{col("#2f7a5e")}"/>'
        o+=f'<path d="M{q[0]+rr*.1:.1f},{q[1]+rr*.31:.1f} Q{q[0]+rr*.6:.1f},{q[1]+rr*.25:.1f} {q[0]+rr:.1f},{q[1]:.1f} L{t[0]:.1f},{t[1]:.1f}Z" fill="{col("#1D5C5A")}"/>'
    add(v,o)
def birch(u,v,h=1.2,c='#a9c25a'):
    x,y=XY(u,v); a=P(x,y); t=P(x,y,h); r=h*17
    SH.append(f'<ellipse cx="{a[0]+r*.9:.1f}" cy="{a[1]-1:.1f}" rx="{r*1.1:.1f}" ry="{r*.38:.1f}" fill="#0d2a30" opacity=".2"/>')
    add(v,line([a,t],'#f1ece0',4)+ell(t[0]+r*.18,t[1]+r*.12,r,r*.98,c,.78)+ell(t[0],t[1],r*.94,r*.92,c)+ell(t[0]-r*.3,t[1]-r*.32,r*.42,r*.36,c,1.14))
def sheep(u,v,m=1):
    a=P(*XY(u,v)); X,Y=a
    o=ell(X+3,Y+1,12,4,'#000000',1,'opacity=".15"')+''.join(line([(X+i,Y-6),(X+i,Y)],'#3b3733',2.4) for i in(-5,-1,4,7))
    o+=ell(X,Y-10,11,8,'#FFFDF8',.93)+ell(X-3,Y-13,7,5,'#ffffff')+ell(X+m*11,Y-13,4.4,3.8,'#3b3733')
    add(v,o)
def person(u,v,c,hair='#5b3d2b',z=0,dv=0):
    X,Y=P(*XY(u,v),z)
    add(v+dv,ell(X+6,Y,10,3.4,'#000000',1,'opacity=".16"')+line([(X-2.6,Y),(X-2.6,Y-8)],'#1B2B3A',4)+line([(X+2.6,Y),(X+2.6,Y-8)],'#1B2B3A',4)
      +f'<rect x="{X-6:.1f}" y="{Y-22:.1f}" width="12" height="16" rx="5.5" fill="{col(c)}"/>'+ell(X,Y-27,5,5.4,'#f0c9a4')+f'<path d="M{X-5.4:.1f},{Y-27:.1f} a5.4,5.8 0 0 1 10.8,0 q-5,-3 -10.8,0Z" fill="{col(hair)}"/>')
def boat(X,Y,c,m=1,sail=False):
    o=f'<g transform="translate({X},{Y}) scale({m},1)">'+ell(2,7,40,8,'#0e4a5c',.8,'opacity=".35"')
    o+=f'<path d="M-32,-8 Q-26,9 -10,10 L16,10 Q30,8 38,-12 Q4,-2 -32,-8Z" fill="{col(c)}"/><path d="M-32,-8 Q4,-2 38,-12 Q4,-15 -32,-8Z" fill="{col("#f2e3c6")}"/>'
    if sail: o+=line([(2,-6),(2,-62)],'#7a5a40',3)+f'<path d="M5,-60 Q34,-34 28,-14 L5,-12Z" fill="{col("#FFFDF8")}"/><path d="M-1,-54 L-1,-12 L-20,-13Z" fill="{col("#F0B23E")}"/>'
    else: o+=f'<rect x="-12" y="-24" width="17" height="17" rx="2" fill="{col("#FFFDF8")}"/><rect x="-9" y="-21" width="11" height="6" fill="{"#FFD27A" if NIGHT else "#5E93A6"}"/>'+line([(14,-10),(14,-40)],'#7a5a40',2.5)
    return o+'</g>'
def mountain(X,Y,w,h,c,seed=0):
    R=random.Random(seed); p=(X,Y-h); l=(X-w/2,Y); r=(X+w/2,Y); m=(X+w*.06,Y)
    mid=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    o=poly([l,p,m],c,1.08)+poly([p,r,m],c,.8)+poly([mid(l,m,.45),mid(l,p,.62),mid(p,m,.55),m],c,1.18)
    a,b,d=mid(p,l,.36),mid(p,m,.34),mid(p,r,.33)
    o+=poly([p,a,mid(p,(a[0]+(b[0]-a[0])*.35,a[1]),.72),mid(p,(a[0]+(b[0]-a[0])*.55,a[1]),1.08),mid(p,(a[0]+(b[0]-a[0])*.8,a[1]),.8),b],'#FFFFFF')
    o+=poly([p,b,mid(p,(b[0]+(d[0]-b[0])*.4,b[1]),.72),mid(p,(b[0]+(d[0]-b[0])*.65,b[1]),1.05),d],'#cfdfe6')
    return o
def path(pts,w=17):
    pp=[P(*XY(*q)) for q in pts]; d='M%.1f,%.1f'%pp[0]
    if len(pp)==3: d+=' Q%.1f,%.1f %.1f,%.1f'%(pp[1]+pp[2])
    else: d+=' L%.1f,%.1f'%pp[1]
    return ''.join(f'<path d="{d}" fill="none" stroke="{col(c)}" stroke-width="{ww}" stroke-linecap="round"/>' for c,ww in(('#c9b98a',w+5),('#ecdcb0',w)))
HOUSES=dict(verk=(0,-1.6),strengir=(-9.6,-4.6),amma=(-11,3.6),lopi=(-4.8,9.2),kyrrd=(11.4,2.4),afl=(5.6,8.6),kontor=(-1.2,-9.4),thor=(8.6,-6.6))
ROOF=dict(verk=3.9,strengir=3.2,amma=2.9,lopi=3.0,kyrrd=3.5,afl=3.1,kontor=4.0,thor=4.9)
def flagstrip(F): pass
def build(night):
    global NIGHT; NIGHT=night; SK.clear(); SH.clear(); GL.clear(); random.seed(4)
    out=[]; LIF.clear(); LIF.update(sky=[],batar=[])
    sky=('#0b1730','#1d3a5c') if night else ('#8fcbd8','#fbe6bd'); sea=('#0d2540','#123a52') if night else ('#5fb3bd','#2f8c9e')
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-560 -80 2560 1180" width="2560" height="1180"><defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient><linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sea[0]}"/><stop offset="1" stop-color="{sea[1]}"/></linearGradient><radialGradient id="g"><stop offset="0" stop-color="#FFD27A" stop-opacity=".55"/><stop offset="1" stop-color="#FFD27A" stop-opacity="0"/></radialGradient><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6df2b4" stop-opacity="0"/><stop offset=".7" stop-color="#6df2b4" stop-opacity=".55"/><stop offset="1" stop-color="#6df2b4" stop-opacity="0"/></linearGradient><linearGradient id="a2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a88bf0" stop-opacity="0"/><stop offset=".6" stop-color="#6fd9d0" stop-opacity=".45"/><stop offset="1" stop-color="#6df2b4" stop-opacity="0"/></linearGradient></defs>')
    out.append(f'<rect x="-560" y="-80" width="2560" height="315" fill="url(#s)"/>')
    if night:
        for i in range(170): out.append(f'<circle cx="{random.randint(-560,2000)}" cy="{random.randint(-80,200)}" r="{random.choice([.8,1.1,1.6])}" fill="#fff" opacity="{random.uniform(.4,.9):.2f}"/>')
        out.append('<g transform="translate(-560,-50) scale(1.7778,1.2)"><path d="M0,40 C200,-30 380,110 620,30 S1050,-10 1440,60 L1440,190 C1100,110 900,190 640,150 S220,210 0,160Z" fill="url(#a)"/><path d="M0,0 H1440 V120 C1200,160 980,90 720,130 S300,70 0,130Z" fill="url(#a2)"/></g>')
        out.append('<circle cx="1290" cy="140" r="22" fill="#fdf3d2"/><circle cx="1281" cy="134" r="20" fill="#14294a"/>')
    else:
        out.append('<circle cx="150" cy="190" r="110" fill="#fff3cf" opacity=".45"/><circle cx="150" cy="190" r="40" fill="#ffe9a6"/>')
        for X,Y,k in((330,120,1),(1190,110,1.2),(1010,60,.7)): LIF['sky'].append(f'<g opacity=".85" transform="translate({X},{Y}) scale({k})"><ellipse rx="52" ry="13" fill="#fff"/><ellipse cx="-14" cy="-10" rx="24" ry="14" fill="#fff"/><ellipse cx="16" cy="-7" rx="19" ry="11" fill="#fff"/></g>')
    out.append(f'<rect x="-560" y="225" width="2560" height="875" fill="url(#h)"/>')
    # far mountains
    for X,w,h in((-470,380,66),(-190,330,50),(1660,330,62),(1920,360,54),(90,340,60),(330,300,46),(1180,360,58),(1400,300,80)): out.append(mountain(X,236,w,h,'#8fb3bd'))
    # waves
    for i in range(110):
        X,Y=random.randint(-560,2000),random.randint(250,1090); out.append(f'<path d="M{X},{Y} q8,-5 16,0 t16,0" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity="{.10 if night else .32}"/>')
    isl=ground(0,1,16.6,15.2,26,7,.045)
    out.append(blob(isl,-1.0,'#9fdcdc',1,'opacity=".45"',1.09)); out.append(blob(isl,-.95,'#c9efe9',1,'opacity=".55"',1.045))
    out.append(blob(isl,-.8,'#7d705f')); out.append(blob(isl,-.55,'#94836b'))
    out.append(blob(isl,-.25,'#e9d6a4')); out.append(blob(isl,0,'#8dbf6a',1,'',.975)); out.append(blob(isl,0,'#9acb74',1,'',.90))
    for X,Y,w,h,c in((600,215,330,150,'#6d8f94'),(900,218,360,172,'#638790'),(480,240,250,96,'#7fa28d'),(1060,250,260,100,'#7ba08c'),(735,232,300,205,'#5b7f8a')): out.append(mountain(X,Y,w,h,c))
    out.append(blob(ground(0,-11.3,10.6,3.0,22,3,.04),0,'#86b866'))
    # paths
    hub=(0,4.2)
    for q in([hub,(-.4,2),(0,.9)],[hub,(-5,2),(-8.2,-2)],[hub,(-6,5.5),(-9.6,5.9)],[hub,(-2.4,6),(-3.6,11.2)],[hub,(6,3),(9,4.0)],[hub,(3,6.5),(5.4,11)],[(-3,2.4),(-4.6,-3),(-2.4,-6.8)],[(3.6,3.5),(4.8,-1),(7.2,-3.4)],[hub,(1,8),(1,12)]): out.append(path(q))
    out.append(blob(ground(0,4.2,1.7,1.8,14,5,.04),0,'#ecdcb0'))
    # hill for Thor
    hx=(8.6,-6.6)
    for i in range(6): out.append(blob(ground(hx[0],hx[1],4.2-.42*i,3.9-.45*i,18,9,.03),i*.2,'#8dbf6a' if i<5 else '#a5d27d',.86+.035*i))
    # ---- verk
    x,y=XY(*HOUSES['verk']); w,d=3.6,2.6
    shbox(x,y,w,d,1.9); o=box(x,y,0,w,d,1.7,'#2f5871','#24455a')+box(x,y,1.7,w+.3,d+.3,.16,'#F0B23E','#34596d')
    L,R=fl(x,y,w,d,0),fr(x,y,w,d,0)
    o+=win(L,.25,.55,1.0,.75)+win(L,1.45,.55,.7,.75)+door(L,2.5,.72,1.25,'#B5443A')
    o+=rect(R,.35,0,1.9,1.3,'#FFFDF8',KX+.1)+''.join(rect(R,.42,.08+i*.3,1.76,.24,'#d9dfe0',KX+.08) for i in range(4))
    for i in range(3): 
        G=lambda s,t,i=i:P(x-1.2+i*.95+s*.8,y+.75-t*1.1,1.95+t*.45); o+=Q(G,0,0,1,1,'#1f4f78',1.1)+line([G(.5,0),G(.5,1)],'#9cc3d8',1.2)+line([G(0,.5),G(1,.5)],'#9cc3d8',1.2)
    mx,my=x+1.45,y-.9; b=P(mx,my,1.86); t=P(mx,my,4.1)
    o+=line([(b[0]-9,b[1]),t,(b[0]+9,b[1])],'#dfe6e6',3)+line([P(mx,my,2.6),P(mx,my,4.4)],'#dfe6e6',3)
    for i,yy in enumerate((.35,.6)): o+=line([(b[0]-9*(1-yy),b[1]-(b[1]-t[1])*yy),(b[0]+9*(1-yy),b[1]-(b[1]-t[1])*yy)],'#dfe6e6',2)
    tt=P(mx,my,4.4); o+=f'<circle cx="{tt[0]:.1f}" cy="{tt[1]:.1f}" r="5" fill="#F0B23E"/>'+''.join(f'<path d="M{tt[0]-r:.1f},{tt[1]-r*.7:.1f} a{r*1.2:.1f},{r*1.2:.1f} 0 0 1 {2*r:.1f},0" fill="none" stroke="#F0B23E" stroke-width="2.5" stroke-linecap="round"/>' for r in(9,16))
    add(-1.6,o); mast=P(mx,my,3.9)
    # ---- strengir
    x,y=XY(*HOUSES['strengir'])
    add(-2.9,box(*XY(-7.3,-2.3),0,1.6,2.4,.22,'#b98a58','#d9ad78'))
    def dk(L,R):
        o=win(L,.3,.55,.62,.7)+win(L,2.0,.55,.62,.7)+door(L,1.15,.6,1.15,'#1B2B3A')
        c=R(1.2,1.5); o+=f'<g transform="matrix(.866,-.5,0,1,{c[0]:.1f},{c[1]:.1f})"><circle r="33" fill="{col("#8a4b22",.95)}"/><circle r="27" fill="{col("#FFFDF8",.95)}"/><circle r="23" fill="{"#FFD27A" if night else col("#3a2418")}"/>'
        o+=''.join(f'<line x1="{i*5-12.5}" x2="{i*5-12.5}" y1="-46" y2="50" stroke="{col("#FFFDF8")}" stroke-width="1.6"/>' for i in range(6))+f'<rect x="-22" y="48" width="44" height="8" rx="2" fill="{col("#3a2418")}"/></g>'
        return o
    add(-4.6,gable(x,y,2.9,2.4,1.55,1.15,'#e79a3c','#1B2B3A',deco=dk)+chimney(x-.8,y-.4,2.3))
    # standing guitar
    gx,gy=P(*XY(-12.4,-2.6)); 
    add(-2.6,f'<ellipse cx="{gx+14:.1f}" cy="{gy:.1f}" rx="26" ry="7" fill="#0d2a30" opacity=".2"/><g transform="translate({gx:.1f},{gy:.1f}) rotate(-8)"><rect x="-4.5" y="-118" width="9" height="70" fill="{col("#3a2418")}"/><rect x="-8" y="-134" width="16" height="20" rx="3" fill="{col("#8a4b22")}"/><circle cy="-22" r="23" fill="{col("#B5443A")}"/><circle cy="-50" r="17" fill="{col("#B5443A")}"/><circle cy="-40" r="8" fill="{col("#2a1a12")}"/><rect x="-10" y="-20" width="20" height="4" fill="{col("#2a1a12")}"/><path d="M-3,-18V-114M0,-18V-114M3,-18V-114" stroke="{col("#FFFDF8")}" stroke-width="1"/></g>')
    person(-7.6,-2.6,'#1D5C5A',z=.22,dv=.2); person(-6.4,-1.9,'#B5443A',z=.22,dv=.2)
    # ---- amma (granny squares)
    x,y=XY(*HOUSES['amma']); cs=['#B5443A','#F0B23E','#1D5C5A','#e58f7b','#5E93A6']
    def dk(L,R):
        o=''
        for F,wd,k in((L,2.6,1),(R,2.4,.8)):
            n=4
            for i in range(n):
                for j in range(3):
                    a=wd/n; b=.5
                    for m,(ins,ci) in enumerate(((.03,0),(.11,1),(.19,2))):
                        o+=rect(F,i*a+ins,j*b+ins*.9,a-2*ins,b-1.8*ins,['#FFFDF8',cs[(i+j*2)%5],cs[(i*2+j+2)%5]][m],k)
        o+=win(L,.35,.5,.62,.62)+door(L,1.55,.62,1.15,'#1D5C5A')+win(R,.8,.5,.75,.62,.85)
        return o
    add(3.6,gable(x,y,2.6,2.4,1.5,1.0,'#f3dcc8','#a8465f',deco=dk)+chimney(x-.7,y-.35,2.2))
    a=P(*XY(-13.7,5.4)); o=ell(a[0]+16,a[1],30,8,'#0d2a30',1,'opacity=".2"')+ell(a[0],a[1]-22,25,24,'#F0B23E')+''.join(f'<path d="M{a[0]-22+i*3:.1f},{a[1]-30+i*7:.1f} Q{a[0]+i*2:.1f},{a[1]-46+i*9:.1f} {a[0]+20-i*1.5:.1f},{a[1]-14+i*4:.1f}" fill="none" stroke="{col("#c98a22")}" stroke-width="2"/>' for i in range(4))
    o+=f'<path d="M{a[0]+8:.1f},{a[1]-14:.1f} L{a[0]+34:.1f},{a[1]-76:.1f} q4,-12 -6,-12 q-6,1 -5,8" fill="none" stroke="{col("#5E93A6")}" stroke-width="6" stroke-linecap="round"/>'
    add(5.4,o); person(-9.3,6.5,'#e58f7b','#d8d8d8')
    # ---- lopi
    x,y=XY(*HOUSES['lopi'])
    def dk(L,R): return win(L,.3,.5,.62,.66)+door(L,1.2,.62,1.15,'#B5443A')+win(L,2.1,.5,.62,.66)+win(R,.8,.5,.8,.66,.85)
    def rd(G):
        o=''; n=12
        for q,c in((.10,'#FFFDF8'),(.52,'#FFFDF8')): 
            for i in range(n*2): 
                if i%2==0:o+=Q(G,i/(2*n),q,1/(2*n),.07,c)
        for i in range(n):
            s=i/n; m=1/n; o+=poly([G(s,.24),G(s+m/2,.42),G(s+m,.24)],'#FFFDF8')+poly([G(s+m*.25,.24),G(s+m/2,.33),G(s+m*.75,.24)],'#B5443A')
        for i in range(8): s=(i+.5)/8; o+=poly([G(s-.035,.74),G(s,.64),G(s+.035,.74),G(s,.84)],'#F0B23E')
        return o+Q(G,0,.92,1,.04,'#FFFDF8')
    add(9.2,gable(x,y,3.0,2.4,1.45,1.15,'#f6ecd9','#4a5b63',deco=dk,rdeco=rd))
    # sweater line
    A,B=P(*XY(-9.3,9.4),1.5),P(*XY(-7.6,11.6),1.5); o=line([P(*XY(-9.3,9.4)),A],'#7a5a40',4)+line([P(*XY(-7.6,11.6)),B],'#7a5a40',4)+line([A,((A[0]+B[0])/2,(A[1]+B[1])/2+7),B],'#FFFDF8',1.6)
    for t,c in((.22,'#8b9aa0'),(.62,'#B5443A')):
        X=A[0]+(B[0]-A[0])*t; Y=A[1]+(B[1]-A[1])*t+5
        o+=f'<g transform="translate({X:.1f},{Y:.1f}) skewY(28)"><path d="M0,0 h22 l9,22 -6,3 -5,-10 v26 h-18 v-26 l-5,10 -6,-3Z" fill="{col(c)}"/><path d="M1,7 h20" stroke="{col("#FFFDF8")}" stroke-width="3" stroke-dasharray="3 2"/><path d="M1,12 h20" stroke="{col("#1B2B3A")}" stroke-width="2" stroke-dasharray="2 2"/></g>'
    add(10.6,o)
    for q in((-10.6,8.3,1),(-9.7,7.3,-1),(-12,7.4,1),(3.0,-3.8,1),(5.0,-4.6,-1),(-5.6,-8.6,1),(-6.8,-7.7,-1)): sheep(*q)
    person(-2.4,11.7,'#5E93A6')
    # ---- kyrrd
    x,y=XY(*HOUSES['kyrrd']); w=3.1; shbox(x,y,w,w,1.5)
    o=box(x,y,0,w+.5,w+.5,.24,'#b98a58','#dcb580')
    for q in((-1,-1),(-1,1),(1,-1)): 
        px,py=x+q[0]*w*.42,y+q[1]*w*.42; o+=line([P(px,py,.24),P(px,py,2.45)],'#8a5f3c',7)
    for i,c in((-.8,'#1D5C5A'),(.15,'#B5443A'),(1.05,'#F0B23E')): 
        G=lambda s,t:P(x+i-.25+s*.5,y-.9+t*1.8,.26); o+=Q(G,0,0,1,1,c)
    a=P(x+.3,y+.95,.3); X,Y=a # seated figure
    o+=f'<path d="M{X-15:.1f},{Y+2:.1f} Q{X:.1f},{Y-9:.1f} {X+15:.1f},{Y+2:.1f} Q{X:.1f},{Y+8:.1f} {X-15:.1f},{Y+2:.1f}Z" fill="{col("#1B2B3A")}"/><rect x="{X-6:.1f}" y="{Y-22:.1f}" width="12" height="20" rx="5" fill="{col("#FFFDF8")}"/>'+line([(X-5,Y-17),(X-12,Y-3)],'#f0c9a4',3.5)+line([(X+5,Y-17),(X+12,Y-3)],'#f0c9a4',3.5)+ell(X,Y-28,5.4,5.8,'#f0c9a4')+ell(X,Y-33,4,3.4,'#5b3d2b')
    a=P(x-.8,y+1.0,.3); X,Y=a; o+=line([(X-2,Y),(X,Y-14),(X,Y-24)],'#e58f7b',6)+line([(X,Y-14),(X+7,Y-9),(X,Y-5)],'#1B2B3A',4)+line([(X-1,Y-22),(X,Y-42)],'#f0c9a4',3)+line([(X+2,Y-22),(X,Y-42)],'#f0c9a4',3)+ell(X,Y-30,4.6,5,'#f0c9a4')
    px,py=x+w*.42,y+w*.42; o+=line([P(px,py,.24),P(px,py,2.45)],'#8a5f3c',7)
    e=w/2+.12; T=P(x,y,3.5); z=2.4
    o+=poly([P(x-e,y+e,z),P(x+e,y+e,z),P(x+e*.45,y+e*.45,2.85),P(x-e*.45,y+e*.45,2.85)],'#2f7a6e',1.05)+poly([P(x+e,y-e,z),P(x+e,y+e,z),P(x+e*.45,y+e*.45,2.85),P(x+e*.45,y-e*.45,2.85)],'#2f7a6e',.78)
    o+=poly([P(x-e*.45,y+e*.45,2.85),P(x+e*.45,y+e*.45,2.85),T],'#2f7a6e',1.18)+poly([P(x+e*.45,y-e*.45,2.85),P(x+e*.45,y+e*.45,2.85),T],'#2f7a6e',.88)+ell(T[0],T[1]-3,5,5,'#F0B23E')
    if night: 
        m=P(x,y,1.2); GL.append((m[0],m[1],110)); 
        for q in(-1,0,1): m=P(x+q*1.2,y+e,2.25); o+=f'<circle cx="{m[0]:.1f}" cy="{m[1]:.1f}" r="4" fill="#FFD27A"/>'
    add(2.4,o)
    # ---- afl
    x,y=XY(*HOUSES['afl'])
    def dk(L,R):
        o=win(L,.3,.55,.6,.6)+win(L,1.25,.55,.6,.6)+win(L,2.2,.55,.6,.6)
        k=.86; o+=rect(R,.55,0,1.5,1.35,'#FFFDF8',k)+rect(R,.62,0,1.36,1.28,'#8f2f28',k)
        for a in(.62,1.3): o+=line([R(a+.03,.03),R(a+.65,1.25)],'#FFFDF8',3,k)+line([R(a+.65,.03),R(a+.03,1.25)],'#FFFDF8',3,k)
        o+=line([R(1.3,0),R(1.3,1.28)],'#FFFDF8',3,k)
        c=R(1.3,1.85); return o+f'<g transform="matrix(.866,-.5,0,1,{c[0]:.1f},{c[1]:.1f})" fill="{col("#FFFDF8",.95)}"><rect x="-20" y="-2" width="40" height="4"/><rect x="-22" y="-10" width="6" height="20" rx="2"/><rect x="16" y="-10" width="6" height="20" rx="2"/><rect x="-15" y="-7" width="4" height="14" rx="1"/><rect x="11" y="-7" width="4" height="14" rx="1"/></g>'
    add(8.6,gable(x,y,3.1,2.6,1.55,1.2,'#B5443A','#6b7a80',deco=dk))
    for i,(u,v,r) in enumerate(((8.4,9.5,8),(9.2,9.0,11),(10.2,8.3,15),(11.6,7.4,20))):
        a=P(*XY(u,v)); add(v,ell(a[0]+r*.6,a[1],r*1.3,r*.4,'#0d2a30',1,'opacity=".2"')+ell(a[0],a[1]-r*.8,r*1.1,r*.95,'#9aa3a3',.85)+ell(a[0]-r*.2,a[1]-r*1.0,r*.75,r*.6,'#b9c1c0'))
    person(7.6,10.8,'#F0B23E'); X,Y=P(*XY(7.6,10.8)); add(10.9,line([(X-24,Y-38),(X+24,Y-38)],'#8f9a9c',3.5)+line([(X-6,Y-20),(X-10,Y-37)],'#f0c9a4',3.4)+line([(X+6,Y-20),(X+10,Y-37)],'#f0c9a4',3.4)+''.join(f'<rect x="{X+q-3:.1f}" y="{Y-48:.1f}" width="6" height="20" rx="2.5" fill="{col("#1B2B3A")}"/>' for q in(-24,24)))
    # ---- kontor
    x,y=XY(*HOUSES['kontor'])
    def dk(L,R):
        o=''.join(win(L,s,t,.5,.62) for s in(.25,1.55) for t in(.35,1.4))+door(L,.92,.48,1.05,'#F0B23E')+win(L,.9,1.4,.5,.62)+''.join(win(R,s,t,.5,.62,.85) for s in(.35,1.2) for t in(.35,1.4))
        c=L(1.15,2.62); hand='#1B2B3A'
        return o+f'<g transform="matrix(.866,.5,0,1,{c[0]:.1f},{c[1]:.1f})"><circle r="15" fill="{col("#F0B23E")}"/><circle r="12" fill="{"#fff0c4" if night else col("#FFFDF8")}"/><path d="M0,0V-9M0,0L6,3" stroke="{hand}" stroke-width="2.4" stroke-linecap="round"/></g>'
    add(-9.4,gable(x,y,2.3,2.1,2.2,1.0,'#cfd9c4','#1D5C5A',axis='y',deco=dk))
    bx,by=XY(-4.3,-7.7); o=''; z=0
    for w_,d_,h_,c in((1.1,.8,.24,'#B5443A'),(1.0,.75,.2,'#1B2B3A'),(1.05,.7,.26,'#F0B23E'),(.85,.62,.2,'#5E93A6')): o+=box(bx,by,z,w_,d_,h_,c)+rect(fr(bx,by,w_,d_,z),.05,.05,d_-.1,h_-.1,'#FFFDF8',.85); z+=h_
    add(-7.7,o); person(.9,-6.7,'#1B2B3A')
    # ---- thor
    x,y=XY(*HOUSES['thor']); z0=1.0; r=1.05*S
    def cyl(z1,z2,ra,c):
        a,b=P(x,y,z1),P(x,y,z2); R=ra*S*1.0
        o=f'<path d="M{a[0]-R:.1f},{b[1]:.1f} V{a[1]:.1f} A{R:.1f},{R*.5:.1f} 0 0 0 {a[0]+R:.1f},{a[1]:.1f} V{b[1]:.1f}Z" fill="{col(c)}"/><path d="M{a[0]+R*.15:.1f},{b[1]:.1f} V{a[1]+R*.49:.1f} A{R:.1f},{R*.5:.1f} 0 0 0 {a[0]+R:.1f},{a[1]:.1f} V{b[1]:.1f}Z" fill="{col(c,.8)}"/>'
        return o+ell(b[0],b[1],R,R*.5,c,1.08)
    o=ell(P(x,y,z0)[0]+30,P(x,y,z0)[1],70,20,'#0d2a30',1,'opacity=".18"')+cyl(z0,z0+1.7,1.0,'#FFFDF8')
    a=P(x,y,z0); wy=a[1]
    for q in(-26,0,24):
        yy=wy+ (23 if q==0 else 17); 
        if q==0: o+=f'<path d="M-9,0V-34a9,9 0 0 1 18,0V0Z" transform="translate({a[0]:.1f},{yy:.1f})" fill="{col("#B5443A")}"/>'
        else:
            o+=f'<rect x="{a[0]+q-7:.1f}" y="{yy-44:.1f}" width="14" height="19" rx="7" fill="{"#FFD27A" if night else col("#5E93A6")}"/>'
            if night: GL.append((a[0]+q,yy-34,45))
    o+=cyl(z0+1.7,z0+1.9,1.14,'#F0B23E'); b=P(x,y,z0+1.9); R=.95*S
    o+=f'<path d="M{b[0]-R:.1f},{b[1]:.1f} a{R:.1f},{R*1.0:.1f} 0 0 1 {2*R:.1f},0 a{R:.1f},{R*.45:.1f} 0 0 1 {-2*R:.1f},0Z" fill="{col("#5E93A6")}"/><path d="M{b[0]+4:.1f},{b[1]-R:.1f} a{R:.1f},{R:.1f} 0 0 1 {R-4:.1f},{R:.1f} a{R:.1f},{R*.45:.1f} 0 0 1 {-R+10:.1f},{R*.45:.1f}Z" fill="{col("#5E93A6",.82)}"/><path d="M{b[0]-13:.1f},{b[1]+R*.36:.1f} L{b[0]-7:.1f},{b[1]-R*.96:.1f} H{b[0]+5:.1f} L{b[0]+4:.1f},{b[1]+R*.42:.1f}Z" fill="{"#FFD27A" if night else col("#1B2B3A")}"/>'
    m=(b[0],b[1]-R); o+=line([m,(m[0],m[1]-36)],'#dfe6e6',3)+line([(m[0]-16,m[1]-36),(m[0]+16,m[1]-32)],'#dfe6e6',2.4)+ell(m[0]-17,m[1]-36,5,5,'#B5443A')+ell(m[0]+17,m[1]-32,5,5,'#B5443A')+ell(m[0]+3,m[1]-41,4.4,4.4,'#B5443A')
    add(-6.6,o)
    a=P(*XY(11.5,-4.9),.45); add(-4.9,line([a,(a[0],a[1]-64)],'#dfe6e6',3.4)+f'<path d="M{a[0]:.1f},{a[1]-64:.1f} l40,7 v9 l-40,5Z" fill="{col("#F0B23E")}"/><path d="M{a[0]+13:.1f},{a[1]-61.5:.1f} l10,1.8 v15 l-10,1.4Z" fill="{col("#B5443A")}"/>')
    a=P(*XY(6.0,-5.0),.45); add(-5,line([(a[0]-8,a[1]),(a[0]-8,a[1]-18)],'#FFFDF8',3)+line([(a[0]+8,a[1]),(a[0]+8,a[1]-18)],'#FFFDF8',3)+f'<rect x="{a[0]-13:.1f}" y="{a[1]-40:.1f}" width="26" height="24" rx="2" fill="{col("#FFFDF8")}"/>'+''.join(line([(a[0]-10,a[1]-36+i*5),(a[0]+10,a[1]-36+i*5)],'#a9b6b8',1.6) for i in range(4))+f'<path d="M{a[0]-16:.1f},{a[1]-39:.1f} h32 l-6,-7 h-20Z" fill="{col("#FFFDF8",.85)}"/>')
    # ---- signpost
    a=P(*XY(0,4.2)); X,Y=a; o=ell(X+12,Y,20,6,'#0d2a30',1,'opacity=".2"')+line([(X,Y),(X,Y-86)],'#7a5a40',7)
    for i,(c,m) in enumerate((('#B5443A',1),('#F0B23E',-1),('#1D5C5A',1),('#5E93A6',-1))): o+=f'<path transform="translate({X:.1f},{Y-80+i*15:.1f}) scale({m},1)" d="M-9,-6 h42 l8,6 -8,6 h-42Z" fill="{col(c)}"/>'
    add(4.2,o); person(1.5,4.8,'#5E93A6'); person(-1.6,5.4,'#F0B23E','#2a1a12')
    # ---- free plot
    cx,cy=XY(1.0,13.0); pts=[(-1.1,-.9),(1.1,-.9),(1.1,.9),(-1.1,.9)]; o=poly([P(cx+a,cy+b) for a,b in pts],'#c9a877')
    tp=[P(cx+a,cy+b,.42) for a,b in pts]
    for (a,b),t in zip(pts,tp): o+=line([P(cx+a,cy+b),t],'#7a5a40',4.5)
    o+=line(tp+[tp[0]],'#FFFDF8',1.8,1,'stroke-dasharray="6 5"'); a=P(cx,cy); o+=line([a,(a[0],a[1]-30)],'#7a5a40',5)+f'<rect x="{a[0]-23:.1f}" y="{a[1]-52:.1f}" width="46" height="28" rx="4" fill="{col("#FFFDF8")}"/>'+line([(a[0],a[1]-45),(a[0],a[1]-31)],'#1D5C5A',4)+line([(a[0]-7,a[1]-38),(a[0]+7,a[1]-38)],'#1D5C5A',4)
    add(13,o)
    # trees
    for q in((-13.2,-4,1.7),(-12.3,-6.2,1.9),(-10.8,-7.8,1.6),(-7.6,-9.4,1.9),(-6.4,-10.6,1.7),(-14.6,-1.8,1.5),(-14.8,1.0,1.6),(3.4,-10.2,1.8),(4.7,-9.4,1.5),(2.6,-8.4,1.4),(12.8,-3.4,1.5),(14.2,-1.6,1.7),(14.6,4.6,1.5),(-1.6,14.0,1.4),(10.8,10.6,1.6),(11.9,9.6,1.3),(-7.6,1.6,1.4),(-6.6,1.0,1.6)): spruce(*q)
    for q in((-4.0,-4.0,1.2),(4.4,1.3,1.2),(6.2,4.9,1.3,'#e2b04a'),(-7.6,4.3,1.2,'#d9a441'),(3.2,8.3,1.0),(-14.5,3.2,1.1),(8.3,5.6,1.0),(-5.2,-6.2,1.1,'#e2b04a'),(13.7,1.0,1.2),(-11.2,10.0,1.1),(4.0,13.2,1.1,'#e2b04a'),(6.2,-.8,1.1)): birch(*q)
    for _ in range(70):
        u,v=random.uniform(-14,14),random.uniform(-8,13)
        if (u/15)**2+((v-1)/13.4)**2>1: continue
        a=P(*XY(u,v)); out.append(ell(a[0],a[1],2,1.6,random.choice(['#FFFDF8','#F0B23E','#e58f7b','#7fb25c'])))
    out+=SH
    # jetty + boats
    jx,jy=XY(-13.5,10.6)
    LIF['batar'].append([70,700,boat(0,0,'#B5443A')]); LIF['batar'].append([1330,690,boat(0,0,'#1D5C5A',-1,True)]); LIF['batar'].append([1235,800,boat(0,0,'#F0B23E')]); LIF['batar'].append([250,800,boat(0,0,'#1B2B3A',-1,True)]); LIF['batar'].append([85,400,boat(0,0,'#F0B23E',1,True)])
    for v,s in sorted(SK,key=lambda t:t[0]): out.append(s)
    # power/net wires from mast to every house
    for k,(u,v) in HOUSES.items():
        if k=='verk': continue
        z={'thor':3.4,'kontor':3.2,'kyrrd':3.5}.get(k,2.7); e=P(*XY(u,v),z); m=((mast[0]+e[0])/2,(mast[1]+e[1])/2+26)
        out.append(f'<path d="M{mast[0]:.1f},{mast[1]:.1f} Q{m[0]:.1f},{m[1]:.1f} {e[0]:.1f},{e[1]:.1f}" fill="none" stroke="{"#3a4d66" if night else "#1B2B3A"}" stroke-width="1.8" opacity=".6"/>')
        n=max(5,int(math.dist(mast,e)/30))
        for i in range(1,n):
            t=i/n; X=(1-t)**2*mast[0]+2*t*(1-t)*m[0]+t*t*e[0]; Y=(1-t)**2*mast[1]+2*t*(1-t)*m[1]+t*t*e[1]
            c=['#F0B23E','#FFFDF8','#e58f7b'][i%3]
            if night: out.append(f'<circle cx="{X:.1f}" cy="{Y+3:.1f}" r="11" fill="url(#g)"/>')
            out.append(f'<circle cx="{X:.1f}" cy="{Y+3:.1f}" r="{3.2 if night else 2.6}" fill="{"#FFE3A1" if night else c}"/>')
    if night:
        for X,Y,r in GL: out.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{r}" fill="url(#g)"/>')
    else:
        pass
    out.append('</svg>'); return ''.join(out)
def quad(p,n=14):
    a,b,c=p; return [((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in (i/n for i in range(n+1))]
if __name__=='__main__':
    import json,os
    R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); lif={}
    for n,b in(('dagur',False),('kvold',True)):
        open(f'{R}/myndir/{n}.svg','w').write(build(b)); lif[n]=[x[:] for x in LIF['batar']]
    hub=(0,4.2)
    leid=dict(verk=[hub,(-.4,2),(-.1,1.3)],strengir=[hub,(-5,2),(-7.7,-1.0)],amma=[hub,(-6,5.5),(-9.2,5.8)],lopi=[hub,(-2.4,6),(-3.6,11.0)],kyrrd=[hub,(6,3),(8.4,3.9)],afl=[hub,(3,6.5),(5.2,10.8)],kontor=[(-3,2.4),(-4.6,-3),(-2.6,-6.2)],thor=[(3.6,3.5),(4.8,-1),(7.0,-3.4)])
    ut={k:[[round(q) for q in P(*XY(*p))] for p in ([hub] if v[0]!=hub else [])+quad(v)] for k,v in leid.items()}
    NIGHT=False; SK.clear(); person(0,0,'#B5443A'); X,Y=P(0,0)
    madur=f'<g transform="translate({-X:.1f},{-Y:.1f})">'+SK[0][1]+'</g><path d="M-6,-29 q6,-9 12,0 q-6,-3 -12,0Z" fill="#F0B23E"/><circle cy="-35" r="2.6" fill="#FFFDF8"/>'
    open(f'{R}/lif.js','w').write('// Búið til af verkfaeri/teikna.py\nexport const BATAR='+json.dumps(lif)+';\nexport const LEIDIR='+json.dumps(ut)+';\nexport const MADUR='+json.dumps(madur)+';\n')
