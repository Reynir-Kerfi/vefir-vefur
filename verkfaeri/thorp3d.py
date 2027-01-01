import bpy, math, random, sys, json
import numpy as np
from mathutils import Vector, Matrix
A=dict(a.split('=') for a in sys.argv[1:])
NOTT=A.get('ljos','dagur')=='kvold'; W,H=int(A.get('w',1600)),int(A.get('h',1000)); SPP=int(A.get('spp',48)); SK=float(A.get('sk',1)); UT=A['ut']; SKOT=A['skot'].split(',')
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; R=random.Random(7); C=S.collection
def lin(h):
    v=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)
FOG=lin('#2b5a78') if NOTT else lin('#f6d3c4')
# ---------------------------------------------------------------- efni
M={}
def fog(nt,sh):
    n=nt.nodes; cd=n.new('ShaderNodeCameraData'); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=38; mr.inputs[2].default_value=80; mr.inputs[3].default_value=0; mr.inputs[4].default_value=.75 if NOTT else .62
    e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*FOG,1); e.inputs[1].default_value=.35 if NOTT else 1.0
    m=n.new('ShaderNodeMixShader'); o=n.new('ShaderNodeOutputMaterial'); l=nt.links
    l.new(cd.outputs['View Distance'],mr.inputs[0]); l.new(mr.outputs[0],m.inputs[0]); l.new(sh,m.inputs[1]); l.new(e.outputs[0],m.inputs[2]); l.new(m.outputs[0],o.inputs[0])
def mat(c,rough=.65,metal=0,em=0,attr=None,bump=0,sheen=0):
    k=(c,rough,metal,em,attr,bump,sheen)
    if k in M: return M[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); p=nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value=(*lin(c),1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    if sheen: p.inputs['Sheen Weight'].default_value=sheen
    if em: p.inputs['Emission Color'].default_value=(*lin(c),1); p.inputs['Emission Strength'].default_value=em
    if attr:
        a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name=attr; nt.links.new(a.outputs['Color'],p.inputs['Base Color'])
    if bump:
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=9; t.inputs['Detail'].default_value=6; b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.05
        g=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'],t.inputs[0]); nt.links.new(t.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal'])
    fog(nt,p.outputs[0]); M[k]=m; return m
LJOS=mat('#ff9c33',.4,0,4.5 if NOTT else .35); GLER=mat('#ff9d38',.15,0,1.9) if NOTT else mat('#7fb4c4',.08,0,.0); PERA=mat('#ffa840',.3,0,7 if NOTT else .9)
# ---------------------------------------------------------------- form
def new(name,me,m,par=None,bev=0,smooth=False):
    o=bpy.data.objects.new(name,me); C.objects.link(o)
    if m and not me.materials: me.materials.append(m)
    if par: o.parent=par
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.limit_method='ANGLE'
    if smooth: me.shade_smooth()
    return o
def mesh(v,f): me=bpy.data.meshes.new('m'); me.from_pydata([tuple(map(float,x)) for x in v],[],f); me.update(); return me
def box(p,x,y,z,w,d,h,m,bev=.025,rot=None):
    a,b,c=w/2,d/2,h/2; v=[(i*a,j*b,k*c) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    o=new('box',mesh(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]),m,p,min(bev,w/3,d/3,h/3)); o.location=(x,y,z+c)
    if rot: o.rotation_euler=rot
    return o
def ext(p,prof,ax,a,b,m,bev=.025,loc=(0,0,0)): # þversnið (s,z) dregið eftir ás
    n=len(prof); pt=(lambda s,z,t:(s,t,z)) if ax=='y' else (lambda s,z,t:(t,s,z))
    v=[pt(s,z,a) for s,z in prof]+[pt(s,z,b) for s,z in prof]; me=mesh(v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=new('ext',me,m,p,bev); o.location=loc; return o
def rev(p,prof,m,loc=(0,0,0),n=24,smooth=True,bev=0): # snúningsform [(r,z)]
    v=[];f=[]; k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n; v+=[(r*math.cos(a),r*math.sin(a),z) for r,z in prof]
    for i in range(n):
        for j in range(k-1): f.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1))
    me=mesh(v,f); o=new('rev',me,m,p,bev); o.location=loc
    if smooth: me.shade_smooth(); 
    return o
def cyl(p,x,y,z,r,h,m,r2=None,n=20): r2=r if r2 is None else r2; return rev(p,[(0,0),(r,0),(r2,h),(0,h)],m,(x,y,z),n,False)
KULUR={}
def ball(p,x,y,z,r,m,sub=3,sc=(1,1,1)):
    k=(m.name,sub)
    if k not in KULUR:
        import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); me=bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.shade_smooth(); KULUR[k]=me
    o=bpy.data.objects.new('k',KULUR[k]); C.objects.link(o); o.parent=p; o.location=(x,y,z); o.scale=(r*sc[0],r*sc[1],r*sc[2]); return o
def rod(p,a,b,r,m,n=8):
    a,b=Vector(a),Vector(b); d=b-a; o=cyl(p,0,0,0,r,d.length,m,n=n); o.location=a; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
def tube(p,pts,r,m,cyc=False):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; s=cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=cyc
    for q,t in zip(s.points,pts): q.co=(*t,1)
    o=bpy.data.objects.new('c',cu); cu.materials.append(m); C.objects.link(o); o.parent=p; return o
BB=[];TRE=[];SKY=[];AUR=[];REYK={}
def grp(x,y,z,rot=0,sc=1): o=bpy.data.objects.new('g',None); C.objects.link(o); o.location=(x,y,z); o.rotation_euler=(0,0,math.radians(rot)); o.scale=(sc,)*3; return o
def lamp(loc,e,c='#ffb85c',r=.15,p=None):
    l=bpy.data.lights.new('l','POINT'); l.energy=e; l.color=lin(c); l.shadow_soft_size=r; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.parent=p; return o
# ---------------------------------------------------------------- land
def vn(x,y,seed=0):
    def h(i,j): v=np.sin(i*127.1+j*311.7+seed*74.7)*43758.5453; return v-np.floor(v)
    i,j=np.floor(x),np.floor(y); u,v=x-i,y-j; u=u*u*u*(u*(u*6-15)+10); v=v*v*v*(v*(v*6-15)+10)
    return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v
def fbm(x,y,o=5,s=0): r=0;a=.5
def fbm(x,y,o=5,s=0):
    r=0;a=.5
    for k in range(o): r=r+a*vn(x,y,s+k); x,y=x*1.9+3.1*y*.3,y*1.9-x*.3; a*=.5
    return r
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
HUS=dict(verk=(0,1.2),strengir=(-6.5,3.7),amma=(-8.5,-2.7),lopi=(-3.7,-6.4),kyrrd=(8.5,-1.3),afl=(4.1,-6.2),kontor=(-1.0,6.7),thor=(6.3,4.6)); HUB=(0,-3.0)
PEAKS=[(-10.5,13.5,5.2,5.6),(-5.0,15.5,7.4,7),(1.2,14.2,5.6,5.6),(6.4,16,8.2,7.4),(12.4,13.6,5.4,5.8),(-15.5,15.5,4.2,5.5),(17.5,16,4.6,5.5)]
def land(x,y):
    wob=(fbm(x*.35,y*.35,3,5)-.45)*2.2
    r=np.sqrt((x/12.4)**2+((y+.6)/11.2)**2); e=(1-r)*11.5+wob
    r2=np.sqrt((x/20)**2+((y-14.5)/6.0)**2); e2=(1-r2)*12+wob; e=np.maximum(e,e2)
    z=np.where(e>0,.5*ss(0,1.5,e),np.maximum(e*.35,-2.2))
    z=z+ss(1.5,4,e)*(fbm(x*.7,y*.7,3,2)-.45)*.10
    hx,hy=HUS['thor']; d=np.hypot((x-hx)*.95,y-hy); z=z+1.35*(1-ss(1.75,4.1,d))
    m=0*x
    wx=x+(fbm(x*.5,y*.5,4,11)-.45)*2.0; wy=y+(fbm(x*.5,y*.5,4,17)-.45)*2.0
    for px,py,ph,pr in PEAKS:
        q=np.sqrt(np.hypot(wx-px,(wy-py)*1.15)**2+.12)/pr; a=np.arctan2(wy-py,wx-px); c=np.clip(1-q,0,1)
        m=np.maximum(m,ph*(c**1.25)*(1+.16*np.cos(a*5+px)*ss(.05,.5,q)))
    rid=1-np.abs(fbm(x*.85,y*.85,5,31)*2-1); m=m*(.78+.34*rid)
    return z+m*ss(7.6,11.5,y+.10*np.abs(x)),e,m
def hz(x,y): return float(land(np.array([float(x)]),np.array([float(y)]))[0][0])
def seg(x,y,pts):
    d=1e9+0*x
    for (ax,ay),(bx,by) in zip(pts,pts[1:]):
        t=np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1); d=np.minimum(d,np.hypot(x-ax-t*(bx-ax),y-ay-t*(by-ay)))
    return d
def bez(a,b,c,n=14): return [((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in[i/n for i in range(n+1)]]
STIGAR=[bez(HUB,(-.4,-1.5),(.3,-.6)),bez(HUB,(-4,-1.6),(-5.2,1.9)),bez(HUB,(-4,-3.6),(-6.6,-3.3)),bez(HUB,(-1.6,-4.4),(-2.9,-5.2)),bez(HUB,(4,-2),(6.4,-2.2)),bez(HUB,(1.8,-4.6),(3.2,-5)),bez((-2.4,-1.9),(-3.9,2),(-1.6,4.6)),bez((2.6,-2.6),(3.9,.6),(5.2,2.4)),bez(HUB,(.6,-6),(.4,-8.4)),bez((.4,-8.4),(.2,-10),(-.6,-11.2))]
def grid(xs,ys):
    X,Y=np.meshgrid(xs,ys); n,m=X.shape; i=np.arange(n*m).reshape(n,m); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); return X.ravel(),Y.ravel(),f
def npmesh(x,y,z,f,col=None):
    me=bpy.data.meshes.new('n'); me.vertices.add(len(x)); me.vertices.foreach_set('co',np.stack([x,y,z],1).astype('f').ravel()); k=f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype('i').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype='i')); me.update(calc_edges=True)
    if col is not None: a=me.color_attributes.new('lit','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([col,np.ones((len(x),1))],1).astype('f').ravel())
    return me
L3=lambda h:np.array(lin(h))
def mix(a,b,t): return a*(1-t[:,None])+b*t[:,None]
g=900
x,y,f=grid(np.linspace(-23,23,g),np.linspace(-14,21,int(g*.76))); z,e,m=land(x,y)
d=.05; sl=np.hypot(land(x+d,y)[0]-z,land(x,y+d)[0]-z)/d
n1=fbm(x*.55,y*.55,4,3); n2=fbm(x*3.1,y*3.1,3,8); O=np.ones_like(x)
c=mix(L3('#5d9f3f')[None]*O[:,None],L3('#93c14a'),ss(.3,.62,n1)); c=mix(c,L3('#3f8444'),ss(.5,.7,n2)*.45)
c=mix(c,L3('#3f7f4c'),ss(7.5,10,y)*.55)
pd=np.minimum.reduce([seg(x,y,p) for p in STIGAR]); pd=np.minimum(pd,np.hypot(x-HUB[0],y-HUB[1])-1.0)
c=mix(c,L3('#ecd3a0')*(.9+.2*n2[:,None]),1-ss(.30,.40,pd+(n2-.45)*.16))
c=mix(c,L3('#f0d9a6'),(1-ss(.9,1.35,e+(n2-.45)*.5))*(1-ss(.5,.75,z)*(y>6.5))); c=mix(c,L3('#c9a877'),1-ss(-.1,.12,e))
rk=np.clip(ss(1.0,1.6,sl)*ss(1.2,2.2,z)+ss(2.2,3.1,z)*(y>8),0,1)*(y>7); c=mix(c,mix(L3('#5d7391')[None]*O[:,None],L3('#8b93a8'),ss(.3,.7,n2)),rk)
sn=ss(3.2,3.9,z+(n1-.45)*2.6+(n2-.45)*1.2)*(1-ss(1.3,2.1,sl+(n2-.45)*1.2)*.8)*(y>8); c=mix(c,L3('#ffffff'),sn)
new('land',npmesh(x,y,z,f,c),mat('#ffffff',.9,0,0,'lit',.25),smooth=True)
# sjór
def sm(v,a): return np.sinh(np.linspace(-1,1,v)*a)/np.sinh(a)
x,y,f=grid(sm(520,1.6)*75,-2+np.concatenate([np.linspace(-34,-14,60)[:-1],np.linspace(-14,26,480)])); _,e,_=land(x,y); n=fbm(x*.5,y*.5,4,40)
c=mix(L3('#1c7f96')[None]*np.ones((len(x),1)),L3('#4fd0c8'),ss(-3.6,-.2,e+(n-.45)*1.4)); c=mix(c,L3('#0d5f7c'),1-ss(-12,-3,e+(n-.45)*5))
fo=np.maximum(np.exp(-((e+.05)/.13)**2),.55*np.exp(-((e+.75+(n-.45)*1.2)/.09)**2)*ss(.35,.5,n)); c=mix(c,L3('#ffffff'),np.clip(fo,0,1)*.9)
ms=mat('#ffffff',.12,0,0,'lit'); nt=ms.node_tree; p=[q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'][0]; t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.9; t.inputs['Detail'].default_value=4; b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.32; b.inputs['Distance'].default_value=.12
gg=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.6,1.5,1); nt.links.new(gg.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal'])
new('sjor',npmesh(x,y,0*x+.02,f,c),ms,smooth=True)
# gras og blóm: eitt net
def tufts(n,col,hh,seed):
    r=np.random.default_rng(seed); x=r.uniform(-12,12,n); y=r.uniform(-11,10,n); z,e,_=land(x,y); pd=np.minimum.reduce([seg(x,y,p) for p in STIGAR]+[np.hypot(x-HUB[0],y-HUB[1])-1]); ok=(e>1.5)&(pd>.42)&(fbm(x*.8,y*.8,3,9)>.42)
    for hx,hy in HUS.values(): ok&=np.hypot(x-hx,y-hy)>1.9
    x,y,z=x[ok],y[ok],z[ok]; k=len(x); V=[];F=[];cc=[]
    for b in range(4):
        a=r.uniform(0,6.28,k); h=hh*r.uniform(.6,1.3,k); dx,dy=np.cos(a),np.sin(a); ox,oy=x+r.uniform(-.06,.06,k),y+r.uniform(-.06,.06,k); w=.018
        V+=[np.stack([ox-dy*w,oy+dx*w,z-.02],1),np.stack([ox+dy*w,oy-dx*w,z-.02],1),np.stack([ox+dx*h*.35,oy+dy*h*.35,z+h],1)]
    V=np.concatenate(V); F=np.concatenate([np.stack([np.arange(k)+b*3*k+j*k for j in range(3)],1) for b in range(4)])
    new('gras',npmesh(V[:,0],V[:,1],V[:,2],F),mat(col,.8)); return x,y,z
tufts(16000,'#7cb850',.13,1); tufts(9000,'#b6d76c',.11,2); bx,by,bz=tufts(2600,'#5f9f4c',.12,3)
for i in range(0,len(bx),3): ball(None,bx[i]+R.uniform(-.1,.1),by[i],bz[i]+.13,R.uniform(.024,.042),mat(R.choice(['#fff8e6','#f0b23e','#e86f5c','#8f7fd6','#fff8e6']),.6),1)
# ---------------------------------------------------------------- hlutir
HV=mat('#fffaf0',.55); DK=mat('#1b2b3a',.5); VID=mat('#b98352',.7); VID2=mat('#d9a871',.7); STAL=mat('#dfe5e6',.3,.6); STEIN=mat('#9aa0a3',.85,bump=.3)
class Hus:
    def __init__(s,x,y,rot,w,d,h,r,vegg,thak,ax='y',sc=1.12,ov=.2,z=None,rif=True,sokk=True):
        s.g=grp(x,y,(hz(x,y) if z is None else z)-.02,rot,sc); s.w,s.d,s.h,s.r,s.ax=w,d,h,r,ax; g=s.g
        if sokk: box(g,0,0,-.25,w+.14,d+.14,.41,STEIN)
        s.b=.16; a=(w if ax=='y' else d)/2; l=(d if ax=='y' else w)/2; b=s.b; s.hl,s.l=a,l
        ext(g,[(-a,b),(a,b),(a,b+h),(0,b+h+r),(-a,b+h)],ax,-l,l,mat(vegg,.75,bump=.12))
        k=r/a; t=.11; e=b+h-ov*k; s.k=k; s.e=e; s.ov=ov; s.t=t
        ext(g,[(-a-ov,e),(0,b+h+r),(a+ov,e),(a+ov,e+t),(0,b+h+r+t*1.15),(-a-ov,e+t)],ax,-l-ov,l+ov,mat(thak,.5,bump=.06),.02)
        for q in(-1,1): # vindskeiðar
            T=.07; ext(g,[(-a-ov-.03,e-.05),(0,b+h+r-.05),(a+ov+.03,e-.05),(a+ov+.03,e+t+.03),(0,b+h+r+t*1.15+.05),(-a-ov-.03,e+t+.03)],ax,q*(l+ov)-T/2,q*(l+ov)+T/2,HV,.01)
        if rif:
            n=int((2*l+2*ov)/.17)
            for i in range(1,n):
                for q in(-1,1): s.a_thaki(q,-l-ov+i*(2*l+2*ov)/n,0,1,.035,.03,mat(thak,.5))
        s.maenir=rod(g,(0,-l-ov,b+h+r+t*1.15),(0,l+ov,b+h+r+t*1.15),.05,HV) if ax=='y' else rod(g,(-l-ov,0,b+h+r+t*1.15),(l+ov,0,b+h+r+t*1.15),.05,HV)
    def a_thaki(s,q,along,t0,t1,w,th,m,u=.0): # ræma á þakhalla q, frá þakskeggi(0) að mæni(1)
        L=s.hl+s.ov; s0,s1=L*(1-t0),L*(1-t1); z0,z1=s.e+s.t+(s.r+s.ov*s.k+.015)*t0,s.e+s.t+(s.r+s.ov*s.k+.015)*t1
        le=math.hypot(s1-s0,z1-z0); an=math.atan2(z1-z0,s0-s1); mid=(q*(s0+s1)/2,(z0+z1)/2)
        if s.ax=='y': return box(s.g,mid[0],along,mid[1]-th/2+u,le,w,th,m,.006,(0,q*an,0))
        return box(s.g,along,mid[0],mid[1]-th/2+u,w,le,th,m,.006,(-q*an,0,0))
    def a(s,f,u,z,w,h,th,m,out=0,bev=.012): # kubbur á vegg; u frá miðju, z frá sökkli
        z+=s.b; o=out+th/2-.01
        if f=='F': return box(s.g,u,-s.d/2-o,z,w,th,h,m,bev)
        q=1 if f=='R' else -1; return box(s.g,q*(s.w/2+o),u,z,th,w,h,m,bev)
    def gluggi(s,f,u,z,w,h,blom=False,karm=HV):
        s.a(f,u,z-.05,w+.13,h+.1,.05,karm); s.a(f,u,z,w,h,.03,GLER,.035,.003); s.a(f,u,z,.03,h,.03,karm,.05,.004); s.a(f,u,z+h*.58,w,.03,.03,karm,.05,.004); s.a(f,u,z-.08,w+.2,.05,.12,karm)
        if blom:
            s.a(f,u,z-.16,w+.08,.12,.13,VID,.02); p=-s.d/2-.1
            for i in range(6):
                v=u+(i-2.5)*w/5.5; m=mat(['#e86f5c','#f0b23e','#fff8e6'][i%3],.6); ball(s.g,*((v,p,z+s.b) if f=='F' else ((s.w/2+.1)*(1 if f=='R' else -1),v,z+s.b)),.055,m,2)
    def hurd(s,f,u,w,h,c,skygg=None):
        s.a(f,u,0,w+.14,h+.08,.06,HV); s.a(f,u,0,w,h,.05,mat(c,.45),.03); s.a(f,u,h*.58,w*.6,h*.28,.02,GLER,.07,.003); s.a(f,u,-.16,w+.35,.1,.34,STEIN)
        if f=='F': ball(s.g,u+w*.34,-s.d/2-.11,s.b+h*.45,.03,mat('#f0b23e',.25,.8),2)
        if skygg: s.skyggni(f,u,h+.1,w+.5,skygg)
        if f=='F': ball(s.g,u-w/2-.16,-s.d/2-.1,s.b+h*.86,.055,PERA,2); NOTT and lamp((u-w/2-.16,-s.d/2-.3,s.b+h*.86),7,p=s.g)
    def skyggni(s,f,u,z,w,c,n=7):
        for i in range(n):
            o=s.a(f,u+(i-(n-1)/2)*w/n,z,w/n,.035,.42,mat(c if i%2==0 else '#fffaf0',.6),0,.004)
            if f=='F': o.rotation_euler=(.42,0,0)
            else: o.rotation_euler=(0,(.42 if f=='R' else -.42),0)
    def reykh(s,x,y,c='#a5553f'):
        z=s.b+s.h+s.r*.45; box(s.g,x,y,z,.3,.3,s.r*.95,mat(c,.85,bump=.3)); box(s.g,x,y,z+s.r*.95,.38,.38,.08,HV); bpy.context.view_layer.update(); REYK[len(REYK)]=tuple(s.g.matrix_world@Vector((x,y,z+s.r*.95+.1)))
def madur(x,y,c,hatt='#b5443a',rot=0,z=None,p=None,sit=False):
    g=grp(x,y,hz(x,y) if z is None else z,rot,1.0); g.parent=p
    if sit: rev(g,[(0,0),(.17,.02),(.15,.1),(0,.12)],mat('#1b2b3a',.8)); q=.08
    else:
        for i in(-1,1): cyl(g,i*.055,0,0,.045,.2,mat('#26394b',.8),n=10)
        q=.16
    rev(g,[(0,0),(.115,.02),(.12,.12),(.07,.27),(0,.3)],mat(c,.8,sheen=.4),(0,0,q),16)
    ball(g,0,0,q+.37,.095,mat('#f0c39a',.6),3); rev(g,[(.102,0),(.1,.05),(.05,.11),(0,.12)],mat(hatt,.9),(0,0,q+.385),16); ball(g,0,0,q+.52,.033,HV,2)
    for i in(-1,1): rod(g,(i*.1,0,q+.22),(i*(.2 if sit else .15),-.06,q+(.04 if sit else .05)),.03,mat(c,.8))
    return g
def kind(x,y,rot,sv=False):
    g=grp(x,y,hz(x,y),rot,1.0); u=mat('#4a403b' if sv else '#fff6e6',.95,bump=.6,sheen=.3); h=mat('#2f2927',.7)
    for i,j in((-.1,-.07),(-.1,.07),(.1,-.07),(.1,.07)): cyl(g,i,j,0,.022,.15,h,n=8)
    ball(g,0,0,.24,.17,u,3,(1.25,.95,.85))
    for i in range(12): a=R.uniform(0,6.3); ball(g,.14*math.cos(a),.1*math.sin(a),.24+R.uniform(.02,.1),.075,u,2)
    ball(g,.24,0,.28,.07,h,2,(1.3,.9,.95))
    for j in(-1,1): ball(g,.22,j*.08,.31,.025,h,1,(1,1.6,.7))
def greni_net():
    v=[];out=[]
    for s in range(4):
        rr=random.Random(s); g=[]; 
        prof=[]
        me=bpy.data.meshes.new('greni'); V=[];F=[];MI=[]
        def rng(r,z,n,wob,ph): i=len(V); V.extend([(r*(1+(wob if k%2 else -wob))*math.cos(ph+6.283*k/n),r*(1+(wob if k%2 else -wob))*math.sin(ph+6.283*k/n),z-(wob*.25 if k%2 else 0)*r) for k in range(n)]); return i
        n=14; a=rng(.05,0,n,0,0); b=rng(.045,.3,n,0,0); F+= [(a+k,a+(k+1)%n,b+(k+1)%n,b+k) for k in range(n)]; MI+=[1]*n
        for t in range(5):
            r=.40*(1-t*.175); z0=.2+t*.19; ph=rr.uniform(0,6); a=rng(r,z0,n,.16,ph); b=rng(r*.12,z0+.36,n,0,ph); i=len(V); V.append((0,0,z0+.38)); j=len(V); V.append((0,0,z0+.06))
            for k in range(n): F+=[(a+k,a+(k+1)%n,b+(k+1)%n,b+k),(b+k,b+(k+1)%n,i),(a+(k+1)%n,a+k,j)]; MI+=[0]*3
        me.from_pydata(V,[],F); me.materials.append(mat(['#2f7a55','#3c8a5a','#256a50','#4a9560'][s],.85)); me.materials.append(mat('#6b4a35',.9)); me.polygons.foreach_set('material_index',MI); me.update(); out.append(me)
    return out
GR=greni_net()
def greni(x,y,h): o=bpy.data.objects.new('t',R.choice(GR)); C.objects.link(o); TRE.append(o); o.location=(x,y,hz(x,y)-.03); o.scale=(h*R.uniform(.8,1),)*2+(h,); o.rotation_euler=(0,0,R.uniform(0,6))
def birki(x,y,h,c):
    g=grp(x,y,hz(x,y),R.uniform(0,360),h); TRE.append(g); rod(g,(0,0,0),(.03,0,.62),.035,mat('#f4efe4',.7)); m=mat(c,.9,bump=.5)
    for i in range(9): a=i*2.4; r=.2*math.sqrt(i/9); ball(g,r*math.cos(a)+.03,r*math.sin(a),.78+.16*math.cos(i*1.7),R.uniform(.17,.25),m,2)
def laus(x,y,r=2.0): return all(not(abs(x-a*(1+.02*(b-y)))<2.3 and 0<b-y<4.2) for a,b in HUS.values()) and all(math.hypot(x-a,y-b)>r for a,b in HUS.values()) and min(float(seg(np.array([x]),np.array([y]),p)[0]) for p in STIGAR)>.75 and math.hypot(x-HUB[0],y-HUB[1])>1.8
n=0
while n<150:
    x,y=R.uniform(-16,16),R.uniform(6.5,11.6); zz,ee,_=land(np.array([x]),np.array([y]))
    if ee[0]>1.3 and zz[0]<2.4 and laus(x,y,2.4): greni(x,y,R.uniform(.9,1.7)); n+=1
n=0
while n<46:
    x,y=R.uniform(-12,12),R.uniform(-10.4,6.5); ee=land(np.array([x]),np.array([y]))[1][0]
    if 1.4<ee<3.6 and not(-10.6<x<-5.2 and y<-3.2) and laus(x,y,2.3) and not(-3.2<x<3.2 and y<-7): (greni(x,y,R.uniform(.8,1.5)) if R.random()<.62 else birki(x,y,R.uniform(.9,1.3),R.choice(['#b9cf55','#e0b040','#8fbf52']))); n+=1
for x,y in((-2.5,-.9),(-2.9,1.9),(3.1,-.4),(2.6,3),(-4.3,5),(5.9,-4),(1.9,-8)): birki(x,y,R.uniform(1,1.35),R.choice(['#c6d357','#e8b743','#9cc957']))
for i in range(34):
    x,y=R.uniform(-13,13),R.uniform(-11.6,8); ee=land(np.array([x]),np.array([y]))[1][0]
    if -.3<ee<1.4: ball(None,x,y,hz(x,y)+.02,R.uniform(.1,.32),STEIN,2,(1.2,.9,.65))
GOTT={}
def merki(k,x,y,z): GOTT[k]=(x,y,z)
# --- Verkstæðið
def verk():
    x,y=HUS['verk']; g=grp(x,y,hz(x,y)-.02,18,1.15); w,d,h=3.4,2.5,1.5; bl=mat('#2f6178',.6); gu=mat('#f0b23e',.5)
    box(g,0,0,-.25,w+.16,d+.16,.4,STEIN); box(g,0,0,.13,w,d,h,bl); 
    for i in range(20): box(g,-w/2+.09+i*.17,-d/2-.01,.15,.035,.05,h-.03,bl,.004)
    o=box(g,0,0,h+.14,w+.5,d+.55,.16,gu,.03,(.10,0,0)); o.location.z+=.06
    for i in range(3):
        for j in range(2): q=grp(-1.12+i*.98,-.55+j*.98,h+.44+(-.55+j*.98)*.10,0); q.parent=g; q.rotation_euler=(.2,0,0); box(q,0,0,0,.9,.88,.05,STAL,.01); [box(q,-.28+a*.28,-.27+b*.27,.045,.25,.24,.02,mat('#1d4a80',.12,.3),.004) for a in range(3) for b in range(3)]
    for u,wd in((-1.0,1.15),): box(g,u,-d/2-.03,.42,wd+.16,.07,.98,HV); box(g,u,-d/2-.06,.49,wd,.04,.84,GLER,.004); [box(g,u+k,-d/2-.09,.49,.035,.03,.84,HV,.004) for k in(-.28,.05,.33)]
    box(g,.12,-d/2-.03,.13,.64,.07,1.2,HV); box(g,.12,-d/2-.06,.13,.52,.05,1.12,mat('#b5443a',.4)); box(g,.12,-d/2-.1,.72,.32,.02,.36,GLER,.004)
    box(g,1.08,-d/2-.03,.13,1.02,.07,1.2,HV); [box(g,1.08,-d/2-.07,.15+k*.22,.92,.05,.19,mat('#e9edeb',.5),.01) for k in range(5)]
    for i in range(9): o=box(g,-.28-1.3+i*.29,-d/2-.27,1.28,.29,.5,.035,mat('#1d5c5a' if i%2 else '#fffaf0',.6),.004,(.4,0,0))
    mx,my=1.25,.75
    for a in range(3): q=a*2.094; rod(g,(mx+.28*math.cos(q),my+.28*math.sin(q),h+.3),(mx,my,4.4),.022,STAL)
    for k in range(1,7):
        r=.28*(1-k/7.5); z=h+.3+k*.37; tube(g,[(mx+r*math.cos(a*2.094),my+r*math.sin(a*2.094),z) for a in range(3)],.012,STAL,True)
    ball(g,mx,my,4.45,.09,PERA,2)
    for r in(.28,.48,.68): tube(g,[(mx+r*math.cos(a),my,4.45+r*math.sin(a)) for a in np.linspace(.5,2.64,16)],.022,gu)
    bpy.context.view_layer.update(); return g.matrix_world@Vector((mx,my,4.1))
mast=verk(); merki('verk',HUS['verk'][0]-.4,HUS['verk'][1],3.0)
# --- Strengjahúsið
def strengir():
    x,y=HUS['strengir']; s=Hus(x,y,32,2.5,2.7,1.45,1.3,'#e8963a','#22374d'); g=s.g; zc=s.b+1.42; yf=-s.d/2
    for r,m,o in((.52,mat('#8a4b22',.5),.03),(.45,mat('#fff3d6',.5),.05),(.40,mat('#b5443a',.5),.06),(.35,mat('#fff3d6',.5),.07),(.31,mat('#ff9d33',.4,0,3.5) if NOTT else mat('#2c1a10',.6),.08)):
        q=cyl(g,0,yf-o+.03,zc,r,.05,m,n=40); q.rotation_euler=(math.pi/2,0,0); q.location=(0,yf-o+.05,zc)
    for i in range(6): rod(g,(-.17+i*.068,yf-.15,.72),(-.17+i*.068,yf-.15,zc+.95),.009,mat('#fff3d6',.25,.6))
    box(g,0,yf-.1,.66,.62,.14,.09,mat('#3a2418',.5)); box(g,0,yf-.1,zc+.84,.5,.14,.08,mat('#3a2418',.5))
    s.hurd('F',-.78,.5,1.0,'#1d5c5a'); s.gluggi('F',.82,.42,.46,.58,True); s.gluggi('R',-.6,.5,.62,.62,True); s.gluggi('R',.6,.5,.62,.62,True); s.gluggi('L',0,.5,.7,.6); s.reykh(.5,.7)
    # pallur
    pd=box(g,0,yf-1.0,-.06,3.0,1.5,.2,VID2); [box(g,-1.45+i*.145,yf-1.0,.14,.13,1.5,.025,VID2 if i%2 else VID,.004) for i in range(21)]
    for i in(-1,1): rod(g,(i*1.42,yf-1.68,.1),(i*1.42,yf-1.68,1.55),.03,VID)
    perur([(-1.42,yf-1.68,1.55),(0,yf-1.68,1.22),(1.42,yf-1.68,1.55)],g,10)
    a=madur(-.5,yf-1.1,'#1d5c5a','#f0b23e',0,.16,g); gi=grp(.0,-.13,.3,0,.3); gi.parent=a; gitar(gi,(0,-.9,.5))
    a=madur(.45,yf-1.25,'#b5443a','#1b2b3a',-15,.16,g); box(g,1.05,yf-.75,.16,.36,.3,.5,DK); [cyl(g,1.05,yf-.9,.3+k*.2,.08,.02,STAL).__setattr__('rotation_euler',(math.pi/2,0,0)) for k in range(2)]
    # standandi gítar
    gi=grp(x-2.35,y-1.7,hz(x-2.3,y-1.7)+.02,25,1.25); gitar(gi,(-.16,.10,0)); merki('strengir',x,y+.2,3.4)
def gitar(p,rot):
    g=bpy.data.objects.new('g',None); C.objects.link(g); g.parent=p; g.rotation_euler=rot; m=mat('#c8622c',.25); pts=[]
    for t in np.linspace(0,2*math.pi,60,endpoint=False):
        zz=-math.cos(t)*.62; r=.44*abs(math.sin(t))**.72*(1-.20*(zz>0)-.30*math.exp(-((zz-.06)/.17)**2)); pts.append((r*(1 if t<math.pi else -1),zz+.64))
    o=ext(g,pts,'y',-.11,.11,m,.02); ext(g,[(a*1.045,(b-.64)*1.035+.64) for a,b in pts],'y',-.085,.085,mat('#fff3d6',.4),.01)
    q=cyl(g,0,0,0,.15,.02,mat('#2c1a10',.6),n=28); q.rotation_euler=(math.pi/2,0,0); q.location=(0,-.105,.78); q=rev(g,[(.15,0),(.18,.02),(.2,0)],mat('#fff3d6',.4)); q.rotation_euler=(math.pi/2,0,0); q.location=(0,-.11,.78)
    box(g,0,-.13,.9,.12,.06,1.25,mat('#3a2418',.4)); box(g,0,-.11,2.13,.2,.06,.34,mat('#3a2418',.4)); box(g,0,-.13,.34,.34,.05,.06,mat('#3a2418',.4))
    for i in range(6): rod(g,(-.045+i*.018,-.17,.37),(-.045+i*.018,-.17,2.2),.004,STAL,5)
    for i in range(3):
        for k in(-1,1): ball(g,k*.13,-.11,2.2+i*.1,.03,STAL,1)
def perur(pts,p=None,n=12,sag=0,lj=3):
    P=[]; a=[Vector(q) for q in pts]
    for i in range(len(a)-1):
        for t in np.linspace(0,1,n,endpoint=False): P.append(a[i].lerp(a[i+1],float(t))-Vector((0,0,sag*4*t*(1-t)+.12*4*t*(1-t))))
    P.append(a[-1]); tube(p,P,.009,DK)
    for i,q in enumerate(P):
        if i%2: ball(p,q.x,q.y,q.z-.045,.046,PERA,2)
    if NOTT:
        for q in P[len(P)//6::max(1,len(P)//lj)]: lamp(q-Vector((0,0,.25)),5,p=p,r=.3)
strengir()
# --- Ömmukot
def amma():
    x,y=HUS['amma']; s=Hus(x,y,38,2.7,2.5,1.5,1.05,'#f6e2cd','#9b3f5c','x'); g=s.g; cs=['#d4503f','#f0b23e','#1d7a74','#f08f74','#4f8fb0','#a8568c']
    for f,wd in(('F',2.7),('R',2.5)):
        n=6; a=wd/n
        for i in range(n):
            for j in range(3):
                u=-wd/2+a*(i+.5); z=j*.5+.01; k=i+j*2
                if f=='F' and ((i in(4,) and j<3) or (i in(1,2) and j==1)): continue
                if f=='R' and i in(2,3) and j==1: continue
                s.a(f,u,z+.01,a-.03,.47,.035,HV); s.a(f,u,z+.05,a-.11,.39,.04,mat(cs[k%6],.9,sheen=.4),.012); s.a(f,u,z+.11,a-.23,.27,.04,mat(cs[(k*2+1)%6],.9,sheen=.4),.027); s.a(f,u,z+.18,a-.35,.13,.045,mat(cs[(k+3)%6],.9),.04)
    s.gluggi('F',-.45,.52,.72,.5,True); s.hurd('F',.67,.5,1.05,'#1d5c5a','#d4503f'); s.gluggi('R',0,.52,.7,.5); s.reykh(-.75,.3)
    bx,by=x-1.9,y-1.6; b=grp(bx,by,hz(bx,by)+.5,0,1); ball(b,0,0,0,.52,mat('#e5a02f',.95),3)
    for i in range(34): a=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); u=a.orthogonal().normalized(); v=a.cross(u); tube(b,[u*.535*math.cos(t)+v*.535*math.sin(t) for t in np.linspace(0,6.283,36,endpoint=False)],.026,mat('#f4b843',.95,sheen=.5),True)
    tube(b,[(.3,-.35,-.3),(.6,-.6,-.45),(1.0,-.5,-.47),(1.2,-.9,-.47),(1.7,-.8,-.46)],.028,mat('#f4b843',.95)); rod(b,(.05,-.3,-.45),(.62,.05,1.35),.045,mat('#4f8fb0',.25)); tube(b,[(.62,.05,1.35),(.67,.08,1.5),(.6,.04,1.56),(.54,.0,1.48)],.042,mat('#4f8fb0',.25)); madur(x+1.9,y-1.35,'#a8568c','#f0b23e',20); merki('amma',x,y+.2,3.1)
amma()
# --- Lopasel
def lopi():
    x,y=HUS['lopi']; s=Hus(x,y,30,3.0,2.5,1.3,1.25,'#eef0ea','#2c4258','x',rif=False); g=s.g
    mun=["1..1..","11.11.",".111..","..1...","2.2.2.",".2.2.2","...3..","..333.",".33333","..333.","...3..","2.2.2.","1.1.1.","......"][::-1]; cc={'1':'#fff6e6','2':'#d4503f','3':'#f0b23e'}
    n=30; L=3.0+.4; 
    for r,row in enumerate(mun):
        for i in range(n):
            ch=row[i%6]
            if ch=='.': continue
            for q in(-1,): s.a_thaki(q,-L/2+L*(i+.5)/n,(r+.25)/15,(r+1.05)/15,L/n*.78,.04,mat(cc[ch],.95,sheen=.4))
    s.hurd('F',0,.52,1.0,'#b5443a'); s.gluggi('F',-.9,.42,.62,.56,True); s.gluggi('F',.9,.42,.62,.56,True); s.gluggi('R',0,.5,.75,.62); s.reykh(.9,.35)
    a,b=(x-2.6,y-.6),(x-1.9,y-2.3); za=hz(*a); T=za+1.1; rod(None,(*a,za),(*a,T+.05),.035,VID); rod(None,(*b,za),(*b,T+.05),.035,VID); tube(None,[(*a,T),((a[0]+b[0])/2,(a[1]+b[1])/2,T-.08),(*b,T)],.01,DK)
    an=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
    for k,c in enumerate(('#d4503f','#f6ead2','#4f8fb0')):
        t=.2+k*.3; q=grp(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,T-.1,an); m=mat(c,.95,sheen=.5); box(q,0,0,-.48,.32,.07,.46,m); [box(q,i*.22,0,-.34,.13,.06,.34,m,.02,(0,-i*.35,0)) for i in(-1,1)]; [box(q,0,0,-.2+i*.05,.33,.085,.022,mat('#fff6e6' if c!='#f6ead2' else '#2c4258',.9),.003) for i in range(3)]
    for p in((-5.9,-7.0,20),(-6.4,-5.9,160),(-5.2,-7.9,60),(-1.6,-8.2,200),(-4.9,-4.2,-30),(-2.2,-9.0,10)): kind(*p)
    kind(-5.6,-6.3,100,True); merki('lopi',x,y+.2,3.05)
lopi(); [kind(*p) for p in((3.6,1.9,10),(4.3,1.2,140),(-3.7,3.4,60),(9.2,2.1,200),(-9.6,.6,20),(7.9,1.6,-40))]
# --- Aflraunahlaðan
def afl():
    x,y=HUS['afl']; g=grp(x,y,hz(x,y)-.02,-34,1.12); w,d=2.9,2.7; ra=mat('#c23e33',.65,bump=.15); rt=mat('#3a4a5c',.5)
    box(g,0,0,-.25,w+.14,d+.14,.41,STEIN); pr=[(-w/2,.16),(w/2,.16),(w/2,1.55),(.95,2.35),(0,2.8),(-.95,2.35),(-w/2,1.55)]; ext(g,pr,'y',-d/2,d/2,ra)
    up=[(-w/2-.2,1.45),(-1.0,2.42),(0,2.92),(1.0,2.42),(w/2+.2,1.45)]; ro=up+[(a*1.0,b-.1) for a,b in up[::-1]]; ext(g,ro,'y',-d/2-.22,d/2+.22,rt,.01); [ext(g,up[:] and [(a*1.02,b+.03) for a,b in up]+[(a*.98,b-.15) for a,b in up[::-1]],'y',q*(d/2+.22)-.035,q*(d/2+.22)+.035,HV,.01) for q in(-1,1)]
    for i in range(1,18): box(g,-w/2+i*w/18,-d/2-.01,.18,.02,.03,1.45,mat('#a93229',.7),.003)
    yf=-d/2-.03; box(g,0,yf,.16,1.56,.08,1.36,HV)
    for q in(-1,1):
        u=q*.37; box(g,u,yf-.05,.2,.69,.05,1.24,ra); [box(g,u,yf-.09,z,.69,.04,.08,HV,.008) for z in(.2,.78,1.36)]
        for k in(-1,1): box(g,u,yf-.085,.47-.0,.07,.035,.72,HV,.006,(0,k*.86,0)); box(g,u,yf-.085,1.05-.27,.0+.07,.03,.7,HV,.006,(0,k*.86,0))
    rod(g,(-.72,yf-.12,1.98),(.72,yf-.12,1.98),.03,STAL); [cyl(g,0,0,0,r,.07,m,n=28).__setattr__('matrix_basis',Matrix.Translation((q*u-.035,yf-.12,1.98))@Matrix.Rotation(math.pi/2,4,'Y')) for q in(-1,1) for u,r,m in((.5,.25,DK),(.59,.2,mat('#f0b23e',.4)))]
    for v in(-.7,.3): 
        for q in(-1,1): box(g,q*(w/2+.02),v,.62,.06,.62,.62,HV); box(g,q*(w/2+.05),v,.67,.04,.5,.5,GLER,.004); box(g,q*(w/2+.075),v,.67,.03,.03,.5,HV,.003)
    for i,r in enumerate((.2,.26,.32,.38,.45)): a,b=x-2.7+i*.0+i*.62,y-2.35-.10*i; ball(None,a,b,hz(a,b)+r*.85,r,STEIN,3)
    q=madur(x+.9,y-2.2,'#f0b23e','#1b2b3a',0); rod(q,(-.42,-.05,.72),(.42,-.05,.72),.016,STAL); [cyl(q,0,0,0,.13,.05,DK,n=20).__setattr__('matrix_basis',Matrix.Translation((k*.38-.025,-.05,.72))@Matrix.Rotation(math.pi/2,4,'Y')) for k in(-1,1)]; [rod(q,(k*.1,0,.38),(k*.17,-.05,.72),.03,mat('#f0c39a',.6)) for k in(-1,1)]
    if NOTT: lamp((0,yf-.5,1.9),14,p=g)
    merki('afl',x,y+.2,3.6)
afl()
# --- Kyrrðarskálinn
def kyrrd():
    x,y=HUS['kyrrd']; g=grp(x,y,hz(x,y)-.02,-24,1.15); a=1.75
    box(g,0,0,-.5,2*a+.3,2*a+.3,.66,VID); [box(g,-a-.1+i*.2,0,.16,.185,2*a+.3,.035,VID2 if i%2 else mat('#e6bd88',.7),.005) for i in range(19)]
    for i in(-1,1):
        for j in(-1,1): cyl(g,i*(a-.15),j*(a-.15),.19,.07,1.95,mat('#8a4b2a',.5)); ball(g,i*(a-.15),j*(a-.15)-.0,1.45,.0001,VID)
    def thak(r0,z0,hh,top,m):
        n=12; k=9; V=[];F=[]
        for t in range(n+1):
            s=t/n; r=r0*(1-s)+top*s; z=z0+hh*(s**1.55)
            for q in range(4):
                for u in range(k): p=-1+2*u/k; lyf=.22*(abs(p)**3)*(1-s)**2; c=[(p,-1),(1,p),(-p,1),(-1,-p)][q]; V.append((c[0]*r,c[1]*r,z+lyf))
        N=4*k; F=[(t*N+i,t*N+(i+1)%N,(t+1)*N+(i+1)%N,(t+1)*N+i) for t in range(n) for i in range(N)]; o=new('thak',mesh(V,F),m,g); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.09; so.offset=-1; return o
    th=mat('#2a8f88',.45); thak(a+.22,2.05,.75,.62,th); box(g,0,0,2.7,1.1,1.1,.32,mat('#ffcf86',.5,0,3 if NOTT else .2)); thak(.92,2.95,.7,.03,th); rev(g,[(0,0),(.09,.02),(.1,.12),(.03,.2),(0,.34)],mat('#f0b23e',.25,.8),(0,0,3.6))
    for i,(u,v,c) in enumerate(((-.85,-.9,'#d4503f'),(.1,-.9,'#f0b23e'),(1.0,-.9,'#6d5aa8'),(-.85,.45,'#4f8fb0'),(.1,.45,'#f6ead2'))): box(g,u,v,.195,.55,1.1,.03,mat(c,.9),.012); i in(0,1,4) and madur(u,v,['#1d5c5a','#fff3d6',0,0,'#b5443a'][i],['#f0b23e','#4f8fb0',0,0,'#1b2b3a'][i],0,.22,g,True)
    for i,j in((-1,-1),(1,-1),(1,1),(-1,1)): ball(g,i*(a-.15),j*(a-.15)-.2*(-j),1.5,.11,mat('#ffb04d',.5,0,12 if NOTT else 1),2,(1,1,1.3)); NOTT and lamp((i*(a-.5),j*(a-.5),1.3),7,p=g)
    merki('kyrrd',x,y+.2,4.5)
kyrrd()
# --- Kontórinn
def kontor():
    x,y=HUS['kontor']; s=Hus(x,y,14,2.6,2.3,2.75,1.3,'#f3dfae','#33506b',sc=1.15); g=s.g; yf=-s.d/2
    for z in(.35,1.25,2.1): 
        for u in(-.85,0,.85):
            if z<1 and u==0: continue
            s.gluggi('F',u,z,.44,.58)
        for u in(-.65,0,.65): s.gluggi('R',u,z,.4,.58)
    s.hurd('F',0,.52,1.0,'#1b2b3a','#1d5c5a'); [s.a(f,0,z,(2.72 if f=='F' else 2.42),.07,.06,HV) for f in'FR' for z in(1.1,1.95)]
    zc=s.b+3.28
    for r,m,o in((.36,DK,.03),(.31,mat('#fff6df',.4,0,2.2) if NOTT else HV,.06)): q=cyl(g,0,0,0,r,.05,m,n=36); q.rotation_euler=(math.pi/2,0,0); q.location=(0,yf-o+.04,zc)
    box(g,0,yf-.08,zc,.035,.02,.24,DK,.003); box(g,.08,yf-.085,zc-.02,.18,.02,.035,DK,.003)
    for i in range(12): a=i*math.pi/6; box(g,.26*math.sin(a),yf-.075,zc+.26*math.cos(a)-.015,.03,.015,.03,DK,.002)
    s.reykh(-.6,.5); bx,by=x-2.3,y-1.5; z=hz(bx,by)-.02
    for i,(c,r) in enumerate((('#d4503f',8),('#2f6178',-10),('#f0b23e',14),('#1d5c5a',-4))): q=grp(bx,by,z+i*.27,r+25); m=mat(c,.55); box(q,0,0,0,1.15,.85,.045,m,.015); box(q,0,0,.21,1.15,.85,.045,m,.015); box(q,-.55,0,.0,.05,.85,.25,m,.015); box(q,.03,0,.045,1.02,.76,.165,mat('#fff6e6',.9),.005); box(q,-.585,0,.07,.02,.3,.11,HV,.003)
    merki('kontor',x,y+.2,5.3)
kontor()
# --- Þórshóll
def thor():
    x,y=HUS['thor']; g=grp(x,y,hz(x,y)-.05,-26,1.15); v=mat('#f1f3ee',.6,bump=.1); rev(g,[(0,-.2),(1.28,-.2),(1.28,.16),(0,.16)],STEIN,n=48,smooth=False); rev(g,[(1.14,.16),(1.06,1.75),(0,1.75)],v,n=48); rev(g,[(1.08,1.7),(1.24,1.74),(1.24,1.86),(0,1.88)],mat('#f0b23e',.35,.5),n=48,smooth=False)
    n=48;k=12;V=[];F=[]
    for j in range(k+1):
        a=j/k*math.pi/2; V+=[(1.12*math.cos(a)*math.cos(t*2*math.pi/n-math.pi/2),1.12*math.cos(a)*math.sin(t*2*math.pi/n-math.pi/2),1.86+1.12*math.sin(a)) for t in range(n)]
    for j in range(k):
        for t in range(n):
            if min(t,n-1-t)<3 and j<k-1: continue
            F.append((j*n+t,j*n+(t+1)%n,(j+1)*n+(t+1)%n,(j+1)*n+t))
    o=new('hv',mesh(V,F),mat('#2f5f86',.3,.35),g,smooth=True); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.06
    ball(g,0,0,2.1,.5,mat('#ffb54a',.5,0,5 if NOTT else .5),2); rod(g,(0,-.1,2.1),(0,-1.45,2.75),.16,HV,20); rod(g,(0,-1.4,2.727),(0,-1.52,2.785),.2,DK,20)
    box(g,0,-1.13,.16,.6,.16,1.1,HV); box(g,0,-1.2,.16,.46,.1,1.0,mat('#b5443a',.45)); [cyl(g,0,0,0,.2,.1,m,n=24).__setattr__('matrix_basis',Matrix.Rotation(q,4,'Z')@Matrix.Translation((0,-1.03-o,1.05))@Matrix.Rotation(math.pi/2,4,'X')) for q in(-.8,.8) for m,o in((HV,0),(GLER,.03))]
    [cyl(g,0,0,0,.15,.1,GLER,n=24).__setattr__('matrix_basis',Matrix.Rotation(q,4,'Z')@Matrix.Translation((0,-1.07,1.05))@Matrix.Rotation(math.pi/2,4,'X')) for q in(-.8,.8)]
    rod(g,(.75,.3,1.9),(.75,.3,3.7),.025,STAL)
    for a in range(3): q=a*2.094+.4; rod(g,(.75,.3,3.7),(.75+.34*math.cos(q),.3+.34*math.sin(q),3.7),.014,STAL); ball(g,.75+.36*math.cos(q),.3+.36*math.sin(q),3.7,.085,mat('#d4503f',.4),2)
    bx,by=x-2.0,y-1.15; q=grp(bx,by,hz(bx,by),15); [cyl(q,i*.16,j*.12,0,.022,.62,HV,n=8) for i in(-1,1) for j in(-1,1)]; box(q,0,0,.6,.46,.38,.42,HV); [box(q,0,-.2,.64+i*.085,.4,.03,.05,mat('#cfd8d8',.6),.004,(.5,0,0)) for i in range(4)]; ext(q,[(-.3,1.02),(0,1.2),(.3,1.02)],'y',-.25,.25,HV)
    merki('thor',x,y+.2,hz(x,y)+4.5)
    if NOTT: lamp((0,-.3,2.5),16,p=g)
thor()
# --- Torgið: vegvísir, laus lóð, ljósastaurar, bryggja, bátar, fólk
def torg():
    x,y=HUB; z=hz(x,y); 
    for r,n,w in((.95,20,.26),(.66,14,.26),(.38,8,.26)):
        for i in range(n): a=i*6.283/n+r; box(None,x+r*math.cos(a),y+r*math.sin(a),z-.03,.23,w,.06,mat(R.choice(['#d9c9a8','#cbb994','#e4d6b8','#c2b6a0']),.9),.02,(0,0,a))
    g=grp(x,y,z,0,1.25); TRE.append(g); cyl(g,0,0,0,.17,.1,STEIN); cyl(g,0,0,.05,.05,1.95,VID); ball(g,0,0,2.05,.09,mat('#f0b23e',.3,.6),2)
    for i,(c,r,q) in enumerate((('#d4503f',14,1),('#f0b23e',-20,-1),('#1d7a74',-12,1),('#2f6178',24,-1),('#fff3d6',5,1))): b=grp(0,0,1.72-i*.24,r); b.parent=g; ext(b,[(0,0),(q*.62,0),(q*.78,.09),(q*.62,.18),(0,.18)][::q],'y',-.085,-.045,mat(c,.5),.01)
    for a,b,c,h,r in((-1.3,-3.4,'#f0b23e','#1d5c5a',40),(1.25,-3.3,'#4f8fb0','#d4503f',-30),(-.5,-4.4,'#d4503f','#f6ead2',180),(1.5,-.9,'#6d5aa8','#f0b23e',0),(-3.3,-2.5,'#1d5c5a','#d4503f',60),(5.5,-2.6,'#f08f74','#2f6178',-60),(-1.6,3.8,'#2f6178','#f0b23e',0),(.7,-7.0,'#f6ead2','#a8568c',20)): madur(a,b,c,h,r)
    for a,b in((-2.1,-2.2),(2.2,-3.5),(-4.6,-.4),(-3.0,1.2),(4.5,-1.2),(3.7,1.0),(-4.7,-4.2),(.95,-5.6),(-.3,-7.6),(5.6,-4.3)):
        q=grp(a,b,hz(a,b)); TRE.append(q); cyl(q,0,0,0,.07,.08,DK); cyl(q,0,0,.05,.028,1.05,DK); rev(q,[(.05,0),(.1,.05),(.12,.2),(.0,.22)],LJOS,(0,0,1.1),12); rev(q,[(.16,0),(.03,.1),(0,.14)],DK,(0,0,1.31),12); NOTT and lamp((0,0,1.0),16,p=q,r=.12)
    lx,ly=1.5,-9.0; z=hz(lx,ly); c=[(-.95,-.6),(.95,-.6),(.95,.6),(-.95,.6)]; [rod(None,(lx+a,ly+b,z-.05),(lx+a,ly+b,z+.42),.035,VID) for a,b in c]; tube(None,[(lx+a,ly+b,z+.36) for a,b in c],.012,HV,True); box(None,lx,ly,z-.05,1.8,1.1,.07,mat('#c9a877',.95,bump=.5)); rod(None,(lx,ly,z),(lx,ly,z+.95),.035,VID); box(None,lx,ly-.04,z+.55,.7,.05,.42,mat('#4f8fb0',.5)); box(None,lx,ly-.07,z+.74,.3,.03,.05,HV,.003); box(None,lx,ly-.07,z+.62,.05,.03,.29,HV,.003)
    # bryggja
    for i in range(15): box(None,-.75-.02*i,-10.6-i*.21,.34,1.0,.18,.06,VID2 if i%2 else VID,.01,(0,0,R.uniform(-.03,.03)))
    for i in range(4):
        for k in(-1,1): cyl(None,-.8+k*.5,-10.8-i*.85,-.6,.06,1.25,VID)
    ball(None,-.25,-13.6,.75,.1,PERA,2); rod(None,(-.25,-13.6,.3),(-.25,-13.6,.75),.02,DK); NOTT and lamp((-.25,-13.7,.9),18)
def batur(x,y,rot,c,segl,sc=1):
    g=grp(x,y,.0,rot,sc); BB.append(g); V=[];n=14
    for lv,(wd,z) in enumerate(((.16,-.12),(.38,.12),(.46,.36))):
        for i in range(n+1): t=i/n*2-1; b=(1-abs(t)**2.6)**.75*wd; V.append((t*(1.05+.12*lv),b,z+.16*abs(t)**3*lv))
        for i in range(n,-1,-1): t=i/n*2-1; b=(1-abs(t)**2.6)**.75*wd; V.append((t*(1.05+.12*lv),-b,z+.16*abs(t)**3*lv))
    N=2*(n+1); F=[(l*N+i,l*N+(i+1)%N,(l+1)*N+(i+1)%N,(l+1)*N+i) for l in range(2) for i in range(N)]; o=new('bt',mesh(V,F),mat(c,.35),g,smooth=True); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.05
    new('thil',mesh([(a*.97,b*.93,.2) for a,b,_ in V[:N]] and [(V[N+i][0]*.96,V[N+i][1]*.95,.2) for i in range(N)],[tuple(range(N))]),VID2,g); tube(g,[(a,b,c+.01) for a,b,c in V[2*N:3*N]],.03,HV,True)
    if segl:
        rod(g,(.1,0,.1),(.1,0,2.9),.035,VID); rod(g,(.1,0,.62),(-1.0,0,.62),.025,VID)
        def sg(a,b,c,m,bu):
            V=[];F=[];n=10
            for i in range(n+1):
                for j in range(n+1): s,t=i/n,j/n; p=Vector(a).lerp(Vector(b),s).lerp(Vector(c),t); p.y+=bu*math.sin(math.pi*min(1,s*(1-t)+.0))*math.sin(math.pi*t)**.5*1.0 if t<1 else 0; V.append(tuple(p))
            F=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)]; new('segl',mesh(V,F),m,g,smooth=True)
        sg((.06,0,.7),(-.98,0,.7),(.06,0,2.85),mat('#fff6e6',.8),.3); sg((.2,0,.62),(1.1,0,.55),(.14,0,2.6),mat('#f0b23e',.8),-.22)
    else: box(g,-.15,0,.2,.6,.46,.5,HV); box(g,-.15,0,.44,.62,.4,.17,GLER,.005); box(g,-.15,0,.7,.74,.58,.06,mat(c,.4)); rod(g,(.5,0,.2),(.5,0,1.3),.022,VID)
    if NOTT: ball(g,.5 if not segl else .1,0,1.35 if not segl else 2.95,.05,PERA,2); lamp((0,0,1.1),8,p=g)
torg(); batur(-4.6,-12.0,12,'#d4503f',False); batur(3.9,-12.2,-10,'#2f6178',False,.95); batur(-10.6,-9.2,35,'#f6ead2',True,1.15); batur(12.9,-7.2,150,'#1d5c5a',True,1.15); batur(-15.6,1.0,70,'#d4503f',True,1.1); batur(15.6,3.2,110,'#2f6178',False,1.1); batur(10.6,-11.6,8,'#f0b23e',True,1.05)
for a,b in((-4.3,2.9),(-6.9,-.3),(-1.8,5.4),(8.0,3.4),(6.9,-.6),(3.6,-4.6),(-3.1,-4.9)):
    e=Vector((a,b,hz(a,b)+2.1)); cyl(None,a,b,hz(a,b),.035,2.15,VID,n=8); perur([mast,e],None,int(12+(mast-e).length*2),.55,3)
# ---------------------------------------------------------------- himinn
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=nt.nodes.new; Lk=nt.links.new
tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Window'],sx.inputs[0]); rp=N('ShaderNodeValToRGB'); Lk(sx.outputs['Y'],rp.inputs[0])
def ramp(r,st):
    e=r.color_ramp.elements
    while len(e)>1: e.remove(e[-1])
    e[0].position=st[0][0]; e[0].color=(*lin(st[0][1]),1)
    for p,c in st[1:]: q=e.new(p); q.color=(*lin(c),1)
ramp(rp,[(.66,'#2c6a86'),(.78,'#1f4a78'),(.9,'#142c5c'),(1,'#0b1738')] if NOTT else [(.66,'#ffdcae'),(.76,'#ffd3a8'),(.86,'#bfdde0'),(1,'#6fb6dd')])
g2=N('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Generated'],g2.inputs[0]); r2=N('ShaderNodeValToRGB'); Lk(g2.outputs['Z'],r2.inputs[0]); ramp(r2,[(0,'#2f7f8e'),(.18,'#1d4a78'),(1,'#0c1a40')] if NOTT else [(0,'#ffdcb0'),(.25,'#cfe3ea'),(1,'#6ba9e0')])
b1,b2=N('ShaderNodeBackground'),N('ShaderNodeBackground'); Lk(rp.outputs[0],b1.inputs[0]); Lk(r2.outputs[0],b2.inputs[0]); b1.inputs[1].default_value=.75 if NOTT else .95; b2.inputs[1].default_value=.55 if NOTT else .62
if NOTT:
    vo=N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=90; Lk(tc.outputs['Generated'],vo.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.0; mr.inputs[2].default_value=.085; mr.inputs[3].default_value=5; mr.inputs[4].default_value=0; Lk(vo.outputs['Distance'],mr.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; sc=N('ShaderNodeSeparateColor'); Lk(vo.outputs['Color'],sc.inputs[0]); po=N('ShaderNodeMath'); po.operation='POWER'; po.inputs[1].default_value=3; Lk(sc.outputs[0],po.inputs[0]); Lk(mr.outputs[0],mu.inputs[0]); Lk(po.outputs[0],mu.inputs[1])
    ad=N('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs[0].default_value=1; cb=N('ShaderNodeCombineColor'); [Lk(mu.outputs[0],cb.inputs[i]) for i in range(3)]; Lk(rp.outputs[0],ad.inputs[6]); Lk(cb.outputs[0],ad.inputs[7]); Lk(ad.outputs[2],b1.inputs[0])
lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); Lk(lp.outputs['Is Camera Ray'],mx.inputs[0]); Lk(b2.outputs[0],mx.inputs[1]); Lk(b1.outputs[0],mx.inputs[2]); ow=N('ShaderNodeOutputWorld'); Lk(mx.outputs[0],ow.inputs[0])
sl=bpy.data.lights.new('sol','SUN'); so=bpy.data.objects.new('sol',sl); C.objects.link(so)
if NOTT: sl.energy=.9; sl.color=lin('#9fc4ff'); sl.angle=.03; so.rotation_euler=(math.radians(48),0,math.radians(35))
else: sl.energy=5.6; sl.color=lin('#ffc98a'); sl.angle=.035; so.rotation_euler=(math.radians(63),0,math.radians(-52))
if NOTT:
    def aur(y,z0,hh,ph,amp,st,c1,c2,x0=-46,x1=46):
        n=260;V=[];F=[];uv=[]
        for i in range(n+1):
            t=i/n; x=x0+(x1-x0)*t; yy=y+amp*math.sin(t*7+ph)+amp*.5*math.sin(t*17+ph*2); zz=z0+1.5*math.sin(t*5+ph)+.5*math.sin(t*13+ph)
            V+=[(x+.9*math.sin(t*11+ph),yy,zz),(x+.9*math.sin(t*11+ph)+1.0,yy+1.5,zz+hh)]; 
        F=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)]; me=mesh(V,F); u=me.uv_layers.new(name='uv')
        for p in me.polygons:
            for li,(a,b) in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): u.data[li].uv=((p.index+a)/n,b)
        m=bpy.data.materials.new('aur'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
        t=N('ShaderNodeTexCoord'); s=N('ShaderNodeSeparateXYZ'); L(t.outputs['UV'],s.inputs[0]); r=N('ShaderNodeValToRGB'); L(s.outputs['Y'],r.inputs[0]); ramp(r,[(0,c1),(.3,c1),(.75,c2),(1,c2)])
        al=N('ShaderNodeValToRGB'); L(s.outputs['Y'],al.inputs[0]); ramp(al,[(0,'#000000'),(.10,'#ffffff'),(.35,'#909090'),(1,'#000000')]); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(48,.25,1); L(t.outputs['UV'],mp.inputs[0]); nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1; nz.inputs['Detail'].default_value=4; L(mp.outputs[0],nz.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.72; L(nz.outputs[0],mr.inputs[0])
        mp2=N('ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(5,.1,1); mp2.inputs['Location'].default_value=(ph,0,0); L(t.outputs['UV'],mp2.inputs[0]); nz2=N('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value=1; L(mp2.outputs[0],nz2.inputs[0]); mr2=N('ShaderNodeMapRange'); mr2.inputs[1].default_value=.42; mr2.inputs[2].default_value=.64; L(nz2.outputs[0],mr2.inputs[0])
        a=N('ShaderNodeMath'); a.operation='MULTIPLY'; L(al.outputs[0],a.inputs[0]); L(mr.outputs[0],a.inputs[1]); b=N('ShaderNodeMath'); b.operation='MULTIPLY'; L(a.outputs[0],b.inputs[0]); L(mr2.outputs[0],b.inputs[1]); c=N('ShaderNodeMath'); c.operation='MULTIPLY'; L(b.outputs[0],c.inputs[0]); c.inputs[1].default_value=st
        e=N('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); L(c.outputs[0],e.inputs[1]); tr=N('ShaderNodeBsdfTransparent'); ad=N('ShaderNodeAddShader'); L(e.outputs[0],ad.inputs[0]); L(tr.outputs[0],ad.inputs[1]); o=N('ShaderNodeOutputMaterial'); L(ad.outputs[0],o.inputs[0]); AUR.append(new('aur',me,m))
    Z=float(A.get('aurz',0)); aur(27,2.0+Z,9,0,2.2,2.6,'#35f0a0','#6a5bff'); aur(31,3.5+Z,10,2.1,2.6,2.2,'#4dffc0','#c05aff'); aur(24,4.5+Z,7,4.4,1.8,1.3,'#2fe0b0','#b04aff')
else:
    sk=mat('#fffaf2',1.0,0,.28)
    for i,(x,y,z,q) in enumerate(((-17,22,6.4,1.5),(-8,25,8.2,1.1),(11,24,8.8,1.35),(20,21,6.2,1.5),(1.5,27,8.6,1.0))):
        for k in range(13): a=R.uniform(-1,1); SKY.append(ball(None,x+a*2.6*q,y+R.uniform(-.5,.5),z+R.uniform(0,.5)*q*(1-abs(a))+0,q*(.35+.75*(1-abs(a)))*R.uniform(.75,1.05),sk,3))
# ---------------------------------------------------------------- myndavél
import os; from bpy_extras.object_utils import world_to_camera_view as wc
ca=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',ca); C.objects.link(co); S.camera=co; ca.sensor_width=ca.sensor_height=36; ca.clip_end=500; ca.dof.use_dof=True
# nafn: staða, horft á, linsa, B, H, lóðrétt?, (færsla x,y), ljósop
SJ=dict(
 breitt=((0,-31.5,16.6),(0,.4,1.9),36.4,2400,1400,0,(0,0),.55), hatt=((1.5,-29,17.5),(0,.6,1.6),40,2000,1850,1,(0,0),.55),
 verk=((1.9,-7.2,4.3),(0,1.2,1.7),36,1600,1060,0,(.13,-.05),.6), strengir=((-2.9,-5.2,4.2),(-6.5,3.7,1.9),36,1600,1060,0,(.13,-.06),.6), amma=((-7.5,-12.2,4.1),(-8.6,-2.7,1.7),38,1600,1060,0,(.13,-.06),.6),
 lopi=((-1.9,-15.4,4.4),(-3.7,-6.4,1.7),38,1600,1060,0,(.13,-.06),.6), afl=((1.7,-15.6,4.2),(4.0,-6.2,1.7),38,1600,1060,0,(.13,-.06),.6), kyrrd=((7.7,-11.4,3.1),(8.4,-1.3,2.0),37,1600,1060,0,(.13,-.06),.6),
 kontor=((-3.9,-2.8,5.2),(-1.2,6.7,2.6),33,1600,1060,0,(.13,-.06),.6), thor=((3.1,-4.6,5.0),(6.3,4.6,3.2),36,1600,1060,0,(.13,-.06),.6))
HREINT=dict(verk=1)
S.render.engine='CYCLES'; cy=S.cycles; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.max_bounces=6; cy.transparent_max_bounces=12; cy.sample_clamp_indirect=6; cy.caustics_reflective=False; cy.caustics_refractive=False
rs=S.render; rs.image_settings.file_format='PNG'; rs.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast' if NOTT else 'AgX - High Contrast'; S.view_settings.exposure=.65 if NOTT else .1
bpy.context.view_layer.update(); ALLT=[o for o in S.objects if o.type not in('EMPTY','LIGHT','CAMERA')]; SJOR=S.objects['sjor']; W0=S.world
def born(g): return [o for o in g.children_recursive if o.type not in('EMPTY','LIGHT')] + ([g] if g.type!='EMPTY' else [])
def sja(l,v):
    for o in l: o.visible_camera=v
BO=[o for b in BB for o in born(b)]; LJ='kvold' if NOTT else 'dagur'; NET={}
def render(nafn,spp,sc=1,border=None,gegnsaett=False,dn=True):
    rs.resolution_percentage=100; rs.resolution_x=round(bw*sc); rs.resolution_y=round(bh*sc); rs.film_transparent=gegnsaett; rs.image_settings.color_mode='RGBA' if gegnsaett else 'RGB'; rs.use_border=rs.use_crop_to_border=bool(border)
    if border: rs.border_min_x,rs.border_max_x,rs.border_min_y,rs.border_max_y=border
    cy.samples=spp; cy.use_denoising=dn; rs.filepath=f'{UT}/{nafn}.png'; bpy.ops.render.render(write_still=True)
def rammi(l,m=.012):
    P=[wc(S,co,o.matrix_world@Vector(c)) for o in l for c in o.bound_box]; x=[p.x for p in P]; y=[p.y for p in P]; X=lambda v,n:round(max(0,min(1,v))*n)/n
    return X(min(x)-m,bw),X(max(x)+m,bw),X(min(y)-m,bh),X(max(y)+m,bh)
GONGU=madur(.15,-6.6,'#f0b23e','#d4503f',0); gong=born(GONGU); sja(gong,False)
for o in gong: o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
q=float(A.get('q',1)); k=float(A.get('k',1))
for n in SKOT:
    p,t,fl,bw,bh,lod,sh,fs=SJ[n]; bw,bh=round(bw*k),round(bh*k); rs.resolution_x,rs.resolution_y=bw,bh; co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); ca.sensor_fit='VERTICAL' if lod else 'HORIZONTAL'; ca.lens=fl; ca.shift_x,ca.shift_y=sh; fd=(Vector(t)-Vector(p)).length; ca.dof.focus_distance=fd*.93; ca.dof.aperture_fstop=fs; bpy.context.view_layer.update()
    fal=[]
    if n in HUS:
        a=Vector(t)-Vector(p); a.z=0; a.normalize()
        for g in TRE: # ekkert má skyggja á húsið
            v=g.matrix_world.translation-Vector(p); v.z=0; f=v.dot(a); s_=abs(a.cross(v).z)
            if f<2.2 and v.length<5 or 0<f<fd*.80 and s_<.75+1.5*f/fd: fal+=born(g)
        for o in fal: o.hide_render=True
        render(f'{n}-{LJ}',round(30*q))
        for o in fal: o.hide_render=False
        continue
    # kort: bátar og ský eru sér lög svo þau geti hreyfst
    pj=lambda v:(lambda w:[round(w.x,5),round(1-w.y,5)])(wc(S,co,Vector(v)))
    st=[(.0,-4.2)]+[(a,b) for a,b in STIGAR[8] if b<-4.3]+[(.3,-9.2),(.2,-10)]
    d=dict(midar={k_:pj(v) for k_,v in {**GOTT,'hub':(HUB[0],HUB[1],3.1)}.items()},hus={k_:pj((*v,hz(*v)+1.3)) for k_,v in HUS.items()},reykur=[pj(v) for v in REYK.values()],stigur=[pj((a,b,hz(a,b)))+[round(pj((a,b,0))[1]-pj((a,b,.85))[1],5)] for a,b in st],batar=[])
    sja(BO,False); sja(SKY,False); render(f'{n}-{LJ}',round(34*q))
    sja(ALLT,False); SJOR.is_holdout=True; SJOR.visible_camera=True
    for i,b in enumerate(BB):
        l=born(b); r_=rammi(l)
        if r_[1]-r_[0]<.02 or r_[3]-r_[2]<.02: d['batar'].append(None); continue
        sja(l,True); render(f'{n}-{LJ}-batur{i}',round(40*q),1,r_,True); sja(l,False); d['batar'].append([r_[0],1-r_[3],r_[1]-r_[0],r_[3]-r_[2]])
    SJOR.is_holdout=False; SJOR.visible_camera=False
    for h_ in(0,180):
        GONGU.rotation_euler.z=math.radians(h_); bpy.context.view_layer.update(); sja(gong,True); r_=rammi(gong,.003); render(f'{n}-{LJ}-madur{h_}',round(48*q),3,r_,True); sja(gong,False)
    if NOTT:
        w2=bpy.data.worlds.get('svart') or bpy.data.worlds.new('svart'); w2.use_nodes=True; w2.node_tree.nodes['Background'].inputs[1].default_value=0; S.world=w2; sja(AUR,True); render(f'{n}-nordurljos',round(24*q),.5); sja(AUR,False); S.world=W0
    else: sja(SKY,True); render(f'{n}-sky',round(32*q),.7,None,True); sja(SKY,False)
    sja(ALLT,True); sja(BO+SKY+AUR+gong,False); render(f'{n}-himinn',6,.5,None,True,False) if not NOTT else None; sja(ALLT,True); sja(gong,False)
    json.dump(d,open(f'{UT}/{n}.json','w'))
print('BUID')
