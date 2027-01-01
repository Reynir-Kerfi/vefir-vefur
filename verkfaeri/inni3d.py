# Húsin að innan: inni3d.py ut=<mappa> skot=strengir,... q=1 k=1
import re,os
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'thorp3d.py')).read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- land")])
exec(re.search(r"^HV=mat.*$",SRC,re.M)[0]); hz=lambda x,y:0
exec(SRC[SRC.index("def madur("):SRC.index("def kind(")]); exec(SRC[SRC.index("def gitar("):SRC.index("strengir()\n# --- Ömmukot")])
LAMPI=mat('#ffb454',.4,0,14); q,k=float(A.get('q',1)),float(A.get('k',1)); BW,BH=3.9,3.35
def hreinsa():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    KULUR.clear()
def mynd(x,y,z,w,h,f,st=1.6):
    m=bpy.data.materials.new('utsyni'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f,check_existing=True); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=st; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0])
    me=mesh([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)]); u=me.uv_layers.new(name='uv')
    for li,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[li].uv=c
    o=new('mynd',me,m); o.location=(x,y,z); return o
def stofa(vegg,thil,golf,nott=False,gx=-2.35,gw=1.7,gh=1.45):
    v=mat(vegg,.85,bump=.08); g1,g2=mat(golf,.45,bump=.1),None; z0=1.05
    R.seed(3); n=26
    for i in range(n):
        c=lin(golf); f=R.uniform(.82,1.12); m=mat('#%02x%02x%02x'%tuple(min(255,int(int(golf[j:j+2],16)*f)) for j in(1,3,5)),.4,bump=.12); box(None,-BW*1.3+(i+.5)*2.6*BW/n,-1.6,-.1,2.6*BW/n-.012,8.4,.1,m,.006)
    # bakveggur með glugga
    W=2.7*BW; L,RR=-W/2,W/2; a,b=gx-gw/2,gx+gw/2
    for x0,x1,zz,h in((L,a,0,BH),(b,RR,0,BH),(a,b,0,z0),(a,b,z0+gh,BH-z0-gh)): box(None,(x0+x1)/2,2.6,zz,x1-x0,.2,h,v,.001)
    for s in(-1,1): box(None,s*(BW*1.22),-1,0,.2,7.4,BH,v,.001)
    box(None,0,-.6,BH,W,6.6,.15,mat('#f6ecda',.9)); [box(None,-4.2+i*1.68,-.6,BH-.17,.17,6.4,.18,mat(thil,.6,bump=.1)) for i in range(6)]
    t=mat(thil,.6); box(None,0,2.46,0,W,.07,.14,HV); box(None,0,2.47,.95,W,.07,.07,HV); [box(None,L+.3+i*.42,2.48,.14,.38,.05,.8,t,.02) for i in range(25)]
    for w_,h_,d in((gw+.24,gh+.24,.05),): [box(None,gx+s*(gw/2+.05),2.47,z0-.1,.12,.1,gh+.2,HV) for s in(-1,1)]; [box(None,gx,2.47,z,gw+.34,.12,.11,HV) for z in(z0-.13,z0+gh+.02)]
    [box(None,gx+u,2.52,z0,.05,.06,gh,HV,.008) for u in(-gw/6,gw/6)]; box(None,gx,2.52,z0+gh*.62,gw,.06,.05,HV,.008); box(None,gx,2.33,z0-.17,gw+.4,.32,.06,VID2)
    mynd(gx*1.3,5.5,2.0,*((6.6,4.15) if gw>2 else (4.6,2.9)),os.path.dirname(os.path.abspath(__file__))+('/uts-kvold.png' if nott else '/uts-dagur.png'),1.5 if nott else 1.9)
def ljosin(nott,lit='#ffd9ae'):
    w=bpy.data.worlds.new('wi'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*lin('#35507c' if nott else '#ffe9d0'),1); b.inputs[1].default_value=.42 if nott else .5
    def ar(loc,at,e,s,c): l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=s; l.color=lin(c); o=bpy.data.objects.new('a',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if nott: ar((-2.3,2.2,2.2),(0,-1.5,.3),110,1.4,'#7fd8c8'); ar((3,-5,3),(0,1,1),120,3,'#ffc98f')
    else:
        sl=bpy.data.lights.new('s','SUN'); sl.energy=3.4; sl.color=lin('#ffd2a0'); sl.angle=.03; o=bpy.data.objects.new('s',sl); C.objects.link(o); o.rotation_euler=(math.radians(50),0,math.radians(-38)); ar((-3.6,-6,3.2),(0,1.5,1.2),170,2.5,'#fff0dc'); ar((-2.3,2.3,2),(0,-2,.2),60,1.4,'#fff0d8')
def hang(x,y,z,c,e=38,r=.3): rod(None,(x,y,z+.1),(x,y,BH),.008,DK); rev(None,[(r,0),(r*.86,.1),(.07,.27),(.03,.3)],mat(c,.45),(x,y,z-.02),28); ball(None,x,y,z+.03,.075,LAMPI,2); lamp((x,y,z-.1),e,r=.1)
def motta(x,y,rs,sc=(1,.62)):
    for i,(r,c) in enumerate(rs): o=rev(None,[(r,0),(r,.018),(0,.02)],mat(c,.95,sheen=.4),(x,y,.002+i*.006),48,False); o.scale=(*sc,1)
def planta(x,y,h=1.0,c='#3f9a5a',pot='#d4703f'):
    g=grp(x,y,0,0,h); rev(g,[(0,0),(.15,0),(.2,.3),(.17,.3),(.15,.26),(0,.26)],mat(pot,.7),n=24)
    for i in range(15):
        a=i*2.4; hh=.45+.5*((i*7)%10)/10; r=.1+.2*((i*3)%5)/5; p=[(0,0,.25),(r*.5*math.cos(a),r*.5*math.sin(a),hh*.75),(r*1.5*math.cos(a),r*1.5*math.sin(a),hh+.1)]; tube(g,p,.009,mat('#4d7a3c',.8)); o=ball(g,*p[2],.1,mat(c,.6),2,(1.5,.7,.16)); o.rotation_euler=(0,.5,a)
def hilla(x,z,w,m=VID,d=.34): box(None,x,2.3,z,w,d,.055,m); [box(None,x+s*(w/2-.15),2.36,z-.16,.05,.2,.16,m) for s in(-1,1)]
def bord(x,y,w,d,h,m=VID2,f=VID): box(None,x,y,h,w,d,.07,m); [box(None,x+i*(w/2-.1),y+j*(d/2-.1),0,.08,.08,h,f) for i in(-1,1) for j in(-1,1)]
def stoll(x,y,c,rot=0):
    g=grp(x,y,0,rot); m=mat(c,.9,sheen=.5); box(g,0,0,.2,.95,.9,.28,m,.1); box(g,0,.36,.3,.98,.26,.85,m,.12); [box(g,s*.46,0,.28,.2,.85,.42,m,.09) for s in(-1,1)]; box(g,0,-.06,.44,.72,.72,.17,m,.07); [cyl(g,i*.36,j*.33,0,.03,.22,VID) for i in(-1,1) for j in(-1,1)]; return g
def hnyk(x,y,z,r,c,p=None):
    g=grp(x,y,z,R.uniform(0,300),r); g.parent=p; ball(g,0,0,0,.97,mat(c,.95),3)
    for i in range(18): a=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); u=a.orthogonal().normalized(); v=a.cross(u); tube(g,[u*math.cos(t)+v*math.sin(t) for t in np.linspace(0,6.283,26,endpoint=False)],.05,mat(c,.9,sheen=.5),True)
def karfa(x,y,cs): rev(None,[(0,0),(.34,0),(.42,.34),(.38,.34),(.32,.05),(0,.05)],mat('#c89555',.9,bump=.6),(x,y,0),28); [tube(None,[((.36+.015*i)*math.cos(t)+x,(.36+.015*i)*math.sin(t)+y,.06+i*.065) for t in np.linspace(0,6.283,30,endpoint=False)],.022,mat('#b98352' if i%2 else '#d9a871',.9),True) for i in range(5)]; [hnyk(x+.19*math.cos(i*6.283/len(cs)),y+.19*math.sin(i*6.283/len(cs)),.38+.05*(i%2),.17,c) for i,c in enumerate(cs)]
def baekr(x,z,cs,y=2.3,hh=.4):
    for i,c in enumerate(cs): h=hh*R.uniform(.8,1); w=R.uniform(.05,.1); box(None,x,y-.02,z,w,.24,h,mat(c,.6),.008); box(None,x,y-.145,z+h*.7,w*.7,.01,.05,mat('#fff3d6',.6),.002); x+=w+.008
LT=['#d4503f','#f0b23e','#1d7a74','#4f8fb0','#f6ead2','#a8568c','#2c4258','#f08f74']
def strengir():
    stofa('#f2c68a','#a9633a','#b9793f'); motta(.5,-.7,[(1.9,'#8a2f2a'),(1.6,'#f0b23e'),(1.45,'#b5443a'),(.9,'#f6ead2'),(.78,'#1d5c5a')])
    for i,(x,z) in enumerate(((-.55,.95),(.55,1.02),(1.65,.95))): g=grp(x,2.28,z,0,.62); gitar(g,(0,(-.06,.05,-.04)[i],0)); rod(None,(x,2.45,z+1.42),(x,2.2,z+1.42),.03,VID)
    hilla(3.3,1.15,1.7); hilla(3.3,1.95,1.7); [box(None,2.62+i*.1,2.28,1.21,.05,.28,.34,mat(R.choice(LT),.6),.005) for i in range(14)]; planta(3.9,1.6,1.0); [cyl(None,2.85+i*.45,2.16,2.2,.19,.02,mat(LT[i],.5),n=28).__setattr__('rotation_euler',(1.35,0,0)) for i in range(3)]
    a=madur(.2,-.5,'#1d5c5a','#f0b23e',0,.5,None,True); a.scale=(1.9,)*3; g=grp(0,-.14,.16,0,.3); g.parent=a; gitar(g,(0,-1.0,.35)); cyl(None,.2,-.5,0,.28,.5,VID2); cyl(None,.2,-.5,.48,.33,.06,mat('#b5443a',.8))
    box(None,1.55,.3,0,.95,.5,.85,DK,.05); box(None,1.55,.03,.08,.82,.03,.55,mat('#8b8378',.95,bump=.8)); box(None,1.55,.02,.68,.82,.03,.12,mat('#f0b23e',.4)); [cyl(None,1.25+i*.15,.0,.74,.03,.03,DK,n=12).__setattr__('rotation_euler',(1.57,0,0)) for i in range(5)]
    rod(None,(-.75,-.5,0),(-.75,-.5,1.35),.02,DK); cyl(None,-.75,-.5,0,.2,.03,DK); box(None,-.75,-.52,1.3,.55,.03,.38,mat('#fff6e6',.8),.01,(-.3,0,0)); hang(.2,.1,2.45,'#1d5c5a'); perur([(-4.4,2.3,3.0),(-1,2.3,2.75),(1.6,2.3,2.8),(4.4,2.3,3.0)],None,9)
def ferningur(x,y,z,s,i,rot=None,p=None):
    g=grp(x,y,z); g.parent=p
    if rot: g.rotation_euler=rot
    for j,(f,c) in enumerate(((1,'#fff6e6'),(.8,LT[i%8]),(.56,LT[(i*3+2)%8]),(.3,LT[(i+4)%8]))): box(g,0,-.012*j,-s*f/2,s*f,.03,s*f,mat(c,.95,sheen=.5),.01)
def amma():
    stofa('#f6dcc6','#b9566e','#c08a56'); motta(.4,-.6,[(1.95,'#a8465f'),(1.72,'#fff6e6'),(1.58,'#f08f74'),(1.15,'#fff6e6'),(1.0,'#1d7a74'),(.55,'#f0b23e')])
    [ferningur(.0+i*.56,2.44,2.55-j*.56,.5,i+j*3) for i in range(5) for j in range(3)]; rod(None,(-.35,2.4,2.86),(2.6,2.4,2.86),.03,VID)
    g=stoll(-.6,.2,'#1d7a74',18); [ferningur(-.3+i*.3,-.03-.0,1.08-j*.28,.27,i*2+j+1,(-.06,0,0),grp(-.6,.2,0,18)) for i in range(3) for j in range(2)]
    g=stoll(1.5,.35,'#e8a33c',-20); a=madur(1.47,.2,'#a8568c','#f6ead2',-20,.6,None,True); a.scale=(1.8,)*3; karfa(.45,-.35,['#d4503f','#f0b23e','#4f8fb0','#a8568c','#fff3d6']); hnyk(.95,-1.1,.16,.16,'#d4503f'); tube(None,[(.95,-1.1,.02),(1.3,-1.0,.03),(1.2,-.6,.03),(1.5,-.5,.03),(1.5,-.1,.6)],.014,mat('#d4503f',.9))
    hilla(3.45,1.15,1.5); hilla(3.45,1.85,1.5); baekr(2.95,1.21,LT[:6]); [hnyk(2.95+i*.36,2.25,2.07,.16,LT[i]) for i in range(4)]; hnyk(3.85,2.25,1.37,.16,LT[5]); planta(-4.0,1.7,1.05); hang(.4,.2,2.5,'#a8465f')
    bord(3.3,.9,.9,.7,.7); cyl(None,3.2,.85,.77,.11,.17,mat('#4f8fb0',.3)); cyl(None,3.5,.8,.77,.09,.11,HV)
def peysa(x,y,z,s,c,i):
    g=grp(x,y,z,0,s); m=mat(c,.95,sheen=.5,bump=.5); box(g,0,0,-1.0,.72,.14,1.0,m,.05); [box(g,sd*.5,0,-.82,.24,.13,.86,m,.05,(0,-sd*.38,0)) for sd in(-1,1)]; rev(g,[(.17,0),(.17,.1),(.13,.1),(.13,0)],m,(0,0,-.03)); a=['#fff6e6','#d4503f','#f0b23e']; 
    for r in range(4):
        for u in range(9):
            if (u+r+i)%(2+r%2)==0: box(g,-.3+u*.075,-.07,-.18-r*.085,.055,.03,.06,mat(a[(r+i)%3] if a[(r+i)%3]!=c else '#2c4258',.95),.008)
    [box(g,-.3+u*.075,-.07,-.93,.05,.03,.1,mat('#2c4258' if c!='#2c4258' else '#fff6e6',.95),.008) for u in range(9)]
def lopi():
    stofa('#dfe8e4','#4d6b7c','#b58a5c'); motta(.5,-.6,[(1.9,'#2c4258'),(1.65,'#f6ead2'),(1.5,'#4f8fb0'),(1.05,'#f6ead2'),(.9,'#d4503f')]); rod(None,(-1.15,2.3,2.72),(2.3,2.3,2.72),.025,VID); [peysa(-.55+i*1.1,2.25,2.66,.98,c,i) for i,c in enumerate(('#d4503f','#f6ead2','#2c4258'))]
    hilla(3.45,.95,1.6); hilla(3.45,1.6,1.6); hilla(3.45,2.25,1.6); [hnyk(2.85+i*.4,2.22,z,.18,LT[(i+j*3)%8]) for j,z in enumerate((1.19,1.84,2.49)) for i in range(4)]
    stoll(-.5,.25,'#f6ead2',16); a=madur(-.5,.1,'#4f8fb0','#d4503f',16,.6,None,True); a.scale=(1.8,)*3; [rod(a,(s_*.2,-.16,.16),(-s_*.1,-.24,.34),.009,VID2) for s_ in(-1,1)]; box(a,0,-.2,.06,.2,.05,.16,mat('#d4503f',.95),.02); karfa(.75,-.3,['#f6ead2','#4f8fb0','#d4503f','#2c4258','#f0b23e']); hnyk(.15,-1.0,.15,.15,'#d4503f')
    exec(SRC[SRC.index("def kind("):SRC.index("def greni_net(")],globals()); n0=len(C.objects); kind(0,0,0); b=[o for o in C.objects if o.type=='EMPTY'][-1]; b.location=(1.95,-.45,0); b.scale=(1.9,)*3; b.rotation_euler.z=-2.4; planta(-4.0,1.7,1.0); hang(.4,.2,2.5,'#2c4258')
def disk(x,y,z,r,c,ax='x',t=.07): o=cyl(None,0,0,0,r,t,mat(c,.5),n=32); o.matrix_basis=Matrix.Translation((x,y,z))@Matrix.Rotation(math.pi/2,4,'Y' if ax=='x' else 'X'); o2=cyl(None,0,0,0,r*.3,t+.03,STAL,n=20); o2.matrix_basis=Matrix.Translation((x-.015 if ax=='x' else x,y+.0 if ax=='x' else y+.015,z))@Matrix.Rotation(math.pi/2,4,'Y' if ax=='x' else 'X')
def afl():
    stofa('#f0cdb0','#b5443a','#8d8478'); box(None,.3,-.6,0,4.6,2.6,.05,mat('#2b3440',.9,bump=.3),.02); [box(None,-1.6+i*1.27,-.6,.05,.02,2.6,.004,mat('#46525f',.9),.001) for i in range(4)]
    for s in(-.75,1.35): box(None,s,1.0,.05,.12,.12,2.1,DK); box(None,s,1.0,.05,.16,.9,.1,DK); box(None,s,.82,1.5,.1,.28,.07,mat('#f0b23e',.4))
    box(None,.3,1.0,2.1,2.22,.12,.12,DK); rod(None,(-1.5,.8,1.63),(2.1,.8,1.63),.026,STAL,14); [disk(x,.8,1.63,r,c) for x,r,c in((-1.02,.36,'#d4503f'),(-1.13,.3,'#f0b23e'),(-1.24,.24,'#4f8fb0'),(1.58,.36,'#d4503f'),(1.69,.3,'#f0b23e'),(1.80,.24,'#4f8fb0'))]
    for j,z in enumerate((.5,1.0)):
        box(None,3.35,1.95,z,1.9,.5,.07,DK)
        for i in range(4): x=2.68+i*.45; c=LT[(i+j*4)%8]; rod(None,(x,1.75,z+.19),(x,2.15,z+.19),.03,STAL); [disk(x,1.75+s*.4,z+.19,.12,c,'y',.12) for s in(0,1)]
    [box(None,s,1.95,0,.08,.5,1.2,DK) for s in(2.4,4.3)]
    for i,(c,r) in enumerate((('#d4503f',.15),('#f0b23e',.19),('#1d7a74',.23))): x=-.95+i*.55; ball(None,x,-1.1,.05+r,r,mat(c,.45),3); tube(None,[(x+r*.62*math.cos(t),-1.1,.05+r*1.55+r*.85*math.sin(t)) for t in np.linspace(-.2,3.34,18)],r*.15,mat(c,.45))
    ball(None,-2.6,.6,.5,.5,mat('#4f8fb0',.4),4); [cyl(None,1.9+i*.0,-1.0+i*.3,0,.1,1.0,mat(c,.9)).__setattr__('rotation_euler',(0,1.57,0)) for i,c in enumerate(('#a8568c',))]; a=madur(1.5,-.5,'#f0b23e','#1b2b3a',-10,.05); a.scale=(2.1,)*3; box(None,.35,2.45,2.3,2.0,.05,.5,mat('#1b2b3a',.6)); [box(None,-.35+i*.24,2.41,2.42,.16,.02,.05+.07*(i%4),mat('#f0b23e',.5),.003) for i in range(7)]; hang(-1.6,-.1,2.55,'#b5443a'); hang(2.3,-.1,2.55,'#b5443a')
def kyrrd():
    stofa('#dcebe0','#2a8f88','#d3a26c',gx=-.1,gw=4.0,gh=1.75); motta(0,.95,[(1.1,'#fff3d6'),(.9,'#2a8f88'),(.55,'#f0b23e')],(1,.5))
    for i,c in enumerate(('#d4503f','#f0b23e','#6d5aa8','#4f8fb0')): box(None,-2.4+i*1.6,-.75,0,.85,2.0,.05,mat(c,.9),.02); box(None,-2.4+i*1.6,.1,.05,.45,.25,.14,mat('#fff3d6',.9),.05)
    for x,y,c,h in((-.8,-.5,'#f0e2c8','#d4503f'),(2.4,-.5,'#1d5c5a','#f0b23e'),(0,1.0,'#a8568c','#fff3d6')): a=madur(x,y,c,h,0,.05,None,True); a.scale=(1.95,)*3
    for x,y,h in((-3.5,1.5,.34),(-3.25,1.25,.22),(-3.7,1.15,.16),(3.4,1.35,.3),(3.65,1.1,.2)): cyl(None,x,y,0,.09,h,mat('#fff3d6',.6)); ball(None,x,y,h+.05,.03,LAMPI,2,(1,1,1.9)); lamp((x,y,h+.12),4)
    planta(-4.1,1.9,1.35); planta(4.0,1.9,1.5,'#4da765','#2a8f88'); planta(3.3,2.0,.9,'#8fbf52'); ba=mat('#f0e2c8',.9); rod(None,(-2.6,2.25,3.02),(2.4,2.25,3.02),.025,VID); [tube(None,[(s*2.25+i*.075*s,2.28+.04*(i%2),3.0),(s*2.25+i*.075*s,2.28+.04*(i%2),.1)],.05,ba) for s in(-1,1) for i in range(5)]; hang(-2.9,.6,2.35,'#f0d9a6',25,.36); hang(2.9,.6,2.35,'#f0d9a6',25,.36)
def thor():
    stofa('#27466a','#1b3350','#5d4a44',True,gx=0,gw=3.4,gh=1.85); motta(.1,-.5,[(1.9,'#14263b'),(1.7,'#f0b23e'),(1.62,'#1f3a57'),(.9,'#4f8fb0'),(.8,'#14263b')])
    for a in range(3): t=a*2.094+.5; rod(None,(.15+.62*math.cos(t),.35+.5*math.sin(t),0),(.15,.35,1.1),.04,VID)
    ball(None,.15,.35,1.15,.12,mat('#f0b23e',.25,.8),3); a,b=Vector((-.45,-.35,.78)),Vector((1.0,1.35,1.95)); rod(None,a,b,.17,HV,28); rod(None,a.lerp(b,.72),a.lerp(b,1.02),.21,mat('#d4503f',.35),28); rod(None,a.lerp(b,.0),a.lerp(b,.08),.19,mat('#f0b23e',.25,.8),28); rod(None,a.lerp(b,-.13),a,.08,DK,20); rod(None,a.lerp(b,.25)+Vector((0,0,.22)),a.lerp(b,.5)+Vector((0,0,.22)),.05,DK)
    a=madur(-.75,-.45,'#d4503f','#f0b23e',150,0); a.scale=(2.2,)*3
    bord(2.95,1.5,1.9,.8,.78); 
    for i in range(2): x=2.5+i*.85; box(None,x,1.65,.98,.74,.05,.5,DK,.02); box(None,x,1.615,1.02,.66,.01,.42,mat(('#2ad0a0','#3f8fd0')[i],.3,0,2.4),.002); box(None,x,1.65,.85,.07,.07,.15,DK); [box(None,x-.25+j*.1,1.605,1.06,.05,.01,.06+.05*((j*3+i)%5),mat('#fff3d6',.3,0,3),.002) for j in range(6)]
    ball(None,-2.75,1.45,1.25,.36,mat('#3f8fd0',.35),4); [ball(None,-2.75+.27*math.cos(t)*.95,1.45-.24,1.25+.24*math.sin(t*1.7),.12,mat('#6fae4e',.7),2,(1,.5,.9)) for t in(0,1.4,2.6,4)]; tube(None,[(-2.75+.42*math.cos(t),1.45,1.25+.42*math.sin(t)) for t in np.linspace(-1.2,2.2,24)],.02,mat('#f0b23e',.25,.8)); bord(-2.75,1.45,.85,.8,.78)
    hilla(-3.7,2.2,1.2); baekr(-4.15,2.26,LT+LT[:3]); [ball(None,x,y,z,r,mat(c,.5,0,e),3) for x,y,z,r,c,e in((-1.9,.6,2.65,.17,'#f0b23e',1.2),(-1.3,.9,2.45,.1,'#d4503f',.5),(-.75,.5,2.75,.12,'#4f8fb0',.5),(2.0,.7,2.6,.15,'#f08f74',.5))]; [rod(None,(x,y,z),(x,y,BH),.005,STAL) for x,y,z in((-1.9,.6,2.65),(-1.3,.9,2.45),(-.75,.5,2.75),(2.0,.7,2.6))]; hang(3.0,.9,2.35,'#f0b23e',45); hang(-2.9,.7,2.35,'#f0b23e',45)
def kontor():
    stofa('#dde3cc','#1d5c5a','#a87848'); motta(.6,-.4,[(1.9,'#1d5c5a'),(1.7,'#f0e2c8'),(1.55,'#2f6178')]); bord(.7,.35,2.4,.95,.8,VID2,VID); box(None,1.55,.35,.25,.55,.8,.55,VID); [box(None,1.55,-.06,.3+i*.17,.48,.03,.14,VID2) for i in range(3)]
    box(None,.25,.55,.87,.3,.2,.02,DK); box(None,.25,.58,.87,.06,.05,.2,DK); box(None,.25,.56,1.02,.86,.05,.54,DK,.02); box(None,.25,.528,1.05,.78,.01,.46,mat('#9ad4e0',.3,0,1.3),.002); [box(None,-.02+i*.11,.52,1.1,.07,.01,.08+.06*((i*2)%5),mat(LT[i%4],.4,0,.8),.002) for i in range(6)]
    for i in range(7): box(None,1.2,.25,.87+i*.03,.4,.3,.022,mat('#fff6e6' if i%3 else '#f0b23e',.9),.004,(0,0,R.uniform(-.1,.1)))
    cyl(None,1.75,.55,.87,.12,.03,DK); rod(None,(1.75,.55,.88),(1.6,.55,1.35),.015,DK); rod(None,(1.6,.55,1.35),(1.35,.45,1.5),.015,DK); rev(None,[(.14,0),(.05,.13),(0,.14)],mat('#1d7a74',.4),(1.33,.44,1.4)); lamp((1.33,.44,1.36),10); cyl(None,-.35,.2,.87,.06,.12,mat('#d4503f',.3))
    a=madur(.3,1.15,'#2f6178','#f0b23e',0,.45); a.scale=(2.0,)*3
    for j,z in enumerate((1.05,1.68,2.31)): 
        hilla(2.55,z,3.2,VID); x=1.05
        for i in range(21): c=LT[(i*5+j*3)%8]; box(None,x+i*.147,2.26,z+.055,.13,.27,.42,mat(c,.5),.01); box(None,x+i*.147,2.118,z+.24,.085,.008,.15,mat('#fff6e6',.8),.002); 
    for r,m,y in((.33,DK,2.42),(.285,HV,2.39)): o=cyl(None,0,0,0,r,.05,m,n=40); o.matrix_basis=Matrix.Translation((-.45,y,2.25))@Matrix.Rotation(math.pi/2,4,'X')
    box(None,-.45,2.325,2.25,.03,.015,.2,DK,.003); box(None,-.38,2.325,2.235,.16,.015,.03,DK,.003); planta(-3.9,1.6,1.2); hang(.6,.0,2.55,'#1d5c5a')
def verk():
    stofa('#d5e2e6','#2f6178','#9a8f84'); m=mat('#e6c48c',.9); box(None,1.0,2.45,1.15,3.2,.05,1.5,m)
    for i in range(5): x=-.2+i*.55; rod(None,(x,2.36,1.75),(x,2.36,2.4),.03,mat(LT[i],.4),12); [box(None,x,2.36,2.35,.3,.07,.11,STAL),ball(None,x,2.36,2.42,.1,STAL,3,(1,.5,1)),box(None,x,2.36,2.38,.05,.05,.2,STAL),rod(None,(x-.1,2.36,2.35),(x+.1,2.36,2.5),.03,STAL),ball(None,x,2.36,2.42,.07,mat('#f0b23e',.3),2)][0]
    bord(1.0,1.55,3.3,.95,.85,VID2,mat('#2f6178',.5)); [box(None,-.1+i*.95,1.7,1.1,.85,.05,.55,DK,.02) for i in range(2)]; [box(None,-.1+i*.95,1.668,1.135,.77,.01,.47,mat(c,.3,0,1.6),.002) for i,c in enumerate(('#2a9fd0','#1d7a74'))]; [box(None,-.1+i*.95,1.7,.92,.07,.07,.2,DK) for i in range(2)]; [box(None,-.4+i*.95+u*.1,1.66,1.2+.07*v,.04+.03*((u+v)%3),.01,.03,mat('#fff3d6',.3,0,2.5),.002) for i in range(2) for u in range(6) for v in range(5) if (u*v+i)%3]
    box(None,2.15,1.45,.92,.55,.4,.14,HV); [rod(None,(1.95+i*.13,1.6,1.06),(1.95+i*.13,1.64,1.45),.012,DK) for i in range(4)]; [ball(None,1.95+i*.1,1.24,1.0,.02,mat('#3fe08a',.3,0,9),1) for i in range(5)]
    box(None,3.65,1.75,0,1.0,.9,2.5,DK,.03)
    for i in range(10): box(None,3.65,1.28,.12+i*.235,.86,.04,.2,mat('#2b3d50',.5)); [ball(None,3.32+j*.07,1.25,.22+i*.235,.018,mat(('#3fe08a','#ffb454','#4fb0ff')[(i+j)%3],.3,0,10),1) for j in range(4)]; box(None,3.85,1.255,.19+i*.235,.3,.02,.05,STAL,.004)
    for i,c in enumerate(('#d4503f','#f0b23e','#4f8fb0','#3f9a5a')): tube(None,[(2.3+i*.05,1.3,1.0),(2.5+i*.08,.95,.5),(2.7+i*.1,.8,.06),(3.1,.8+i*.06,.05),(3.3+i*.1,1.2,.5+i*.25)],.02,mat(c,.5))
    a=madur(.3,.55,'#f0b23e','#1b2b3a',170,0); a.scale=(2.2,)*3; g=grp(-1.4,-.35,0,20,1.5); box(g,0,0,0,.7,.36,.3,mat('#d4503f',.4),.03); box(g,0,0,.3,.72,.38,.07,mat('#b5443a',.4),.02); tube(g,[(-.15,0,.37),(-.13,0,.47),(.13,0,.47),(.15,0,.37)],.02,DK); motta(.3,-.5,[(1.6,'#2f6178'),(1.4,'#f0b23e'),(1.32,'#d5e2e6')]); planta(-4.0,1.7,1.1); hang(.2,.5,2.55,'#f0b23e'); hang(1.9,.5,2.55,'#f0b23e')
S.render.engine='CYCLES'; cy=S.cycles; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.025; cy.max_bounces=7; cy.sample_clamp_indirect=5; cy.use_denoising=True; rs=S.render; rs.image_settings.file_format='PNG'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
for n in SKOT:
    hreinsa(); M.clear(); HV=mat('#fffaf0',.55); DK=mat('#1b2b3a',.5); VID=mat('#9a6538',.6,bump=.1); VID2=mat('#d39c62',.55,bump=.1); STAL=mat('#dfe5e6',.3,.6); STEIN=mat('#9aa0a3',.85); PERA=mat('#ffa840',.3,0,7); R.seed(5)
    nt_=n=='thor'; globals()[n](); ljosin(nt_); S.view_settings.exposure=.55 if nt_ else .15
    ca=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',ca); C.objects.link(co); S.camera=co; p,t=Vector((.1,-7.6,2.15)),Vector((.1,1,1.42)); co.location=p; co.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); ca.lens=37; ca.sensor_width=36; ca.dof.use_dof=True; ca.dof.focus_distance=8.2; ca.dof.aperture_fstop=1.1
    rs.resolution_x,rs.resolution_y=round(1800*k),round(860*k); cy.samples=round(44*q); rs.filepath=f'{UT}/inni-{n}.png'; bpy.ops.render.render(write_still=True)
print('BUID')
