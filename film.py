import bpy, math, random, sys, argparse
from mathutils import Vector
ap=argparse.ArgumentParser()
for n,d in (("frames",""),("still",-1),("width",540),("samples",40)): ap.add_argument("--"+n,default=d,type=type(d))
ap.add_argument("--out",default="frames")
A=ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
FPS=15
DUR=[4,4,3,6,5,6,5,6,4,9,4,4]
S=None; M={}
def materials():
 global steel,dark,ink,paper,wood,white
 steel=mat("steel",(.32,.31,.36),.33,1,0,.25,40); dark=mat("dark",(.07,.065,.08),.4,1,0,.3,25)
 ink=mat("ink",(.012,.008,.018),.8); paper=mat("paper",(.82,.79,.72),.75,0,.04,.35,60)
 wood=mat("wood",(.09,.045,.035),.45,0,0,.3,6); white=mat("white",(.8,.77,.7),.6,0,.3)
def mat(name,col,rough=.5,metal=0,emit=0,bump=0,scale=30):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    b=N["Principled BSDF"]; b.inputs["Base Color"].default_value=(*col,1)
    b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if emit: b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=emit
    if bump:
        n=N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=8
        tc=N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"],n.inputs["Vector"])
        bp=N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump; bp.inputs["Distance"].default_value=.05
        L.new(n.outputs["Fac"],bp.inputs["Height"]); L.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
def obj(o,m,bev=0):
    o.data.materials.append(m)
    if bev:
        b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=4
    return o
def cube(loc,size,m,bev=.05,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object
    o.scale=[s/2 for s in size]; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return obj(o,m,bev)
def cyl(loc,r,d,m,rot=(0,0,0),bev=.02,v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v); return obj(bpy.context.object,m,bev)
def ball(loc,sc,m):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,segments=32,ring_count=16); o=bpy.context.object; o.scale=sc; bpy.ops.object.shade_smooth(); return obj(o,m)
def tube(pts,r,m):
    c=bpy.data.curves.new("t","CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=8; c.use_fill_caps=True
    s=c.splines.new("BEZIER"); s.bezier_points.add(len(pts)-1)
    for p,co in zip(s.bezier_points,pts): p.co=co; p.handle_left_type=p.handle_right_type="AUTO"
    o=bpy.data.objects.new("t",c); S.collection.objects.link(o); o.data.materials.append(m)
    for e in (pts[0],pts[-1]): ball(e,(r,r,r),m)
    return o
def plate(pts,y,th,m,bev=0):
    n=len(pts); v=[(x,y,z) for x,z in pts]+[(x,y+th,z) for x,z in pts]
    f=[list(range(n)),list(range(2*n-1,n-1,-1))]+[[i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n)]
    me=bpy.data.meshes.new("p"); me.from_pydata(v,[],f); o=bpy.data.objects.new("p",me); S.collection.objects.link(o); return obj(o,m,bev)
def light(kind,loc,col,e,size,to=(0,0,.8)):
    l=bpy.data.lights.new("l",kind); l.color=col; l.energy=e
    if kind=="AREA": l.size=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new("l",l); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
def build_shredder():
 # shredder body with a real rounded opening
 body=cube((0,-.4,-1),(6.4,5,2),steel,0)
 cut=cube((0,-.75,-.4),(4.4,2.7,2.4),dark,0); 
 b=cut.modifiers.new("r","BEVEL"); b.width=.6; b.segments=10
 bo=body.modifiers.new("h","BOOLEAN"); bo.object=cut; bo.operation="DIFFERENCE"; bo.solver="EXACT"
 bv=body.modifiers.new("e","BEVEL"); bv.width=.12; bv.segments=5; bv.limit_method="ANGLE"
 cut.hide_render=True
 for k,y in enumerate((-1.45,-.15)):
     cyl((0,y,-1.35),.28,4.6,dark,(0,math.pi/2,0))
     for i in range(12):
         x=-2.05+i*.37+k*.18
         cyl((x,y,-1.35),.52,.17,dark,(0,math.pi/2,0))
         for j in range(10):
             a=j*math.tau/10+i*.3+k
             cube((x,y+.55*math.cos(a),-1.35+.55*math.sin(a)),(.17,.2,.16),dark,.02,(a,0,0))
 cube((0,-.75,-2.2),(5,3.2,.2),ink)
 # desk and clutter
 cube((0,3,-2.1),(30,24,.2),wood,0)
 for i in range(9):
     x=-4.8+i*1.2+random.uniform(-.1,.1); h=random.uniform(2.6,3.6)
     col=random.choice([(.02,.05,.22),(.14,.02,.05),(.04,.08,.16)])
     cube((x,6.2,-2+h/2),(.95,1.2,h),mat("bd",col,.55,0,0,.2,20),.08)
     cube((x,5.58,-2+h*.62),(.55,.02,h*.38),paper,.01); cyl((x,5.57,-2+h*.2),.17,.04,dark,(math.pi/2,0,0))
 for i in range(5):
     cube((-2.9+random.uniform(-.15,.15),3.4,-1.85+i*.22),(2.1,1.5,.19),mat("bk",random.choice([(.12,.03,.04),(.03,.06,.15),(.35,.28,.08)]),.6),.04,(0,0,random.uniform(-.15,.15)))
 for i in range(10):
     cube((1.3+random.uniform(-.5,.5),3+random.uniform(-.4,.4),-1.98+i*.012),(1.7,1.3,.008),paper,0,(0,0,random.uniform(-.6,.6)))
 tube([(-.1,2.9,-1.75),(2.3,2.5,-1.75)],.07,mat("pen",(.5,.3,.04),.35))
 def clip(x,y,a):
     p=[(0,0),(1.4,0),(1.55,.17),(1.4,.34),(.15,.34),(.05,.24),(.15,.13),(1.2,.13)]
     tube([(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),-1.9) for u,v in p],.035,steel)
 clip(-4.3,1.7,.2); clip(-3.9,.7,-.35)
 # lamp
 cyl((2.55,1.55,.1),.55,.2,steel,bev=.06)
 tube([(2.55,1.55,.15),(3.05,1.6,1.5),(2.35,1.2,2.55)],.07,steel)
 head=Vector((1.95,.95,2.45)); aim=Vector((-.6,-.7,-1)).normalized()
 bpy.ops.mesh.primitive_cone_add(radius1=.72,radius2=.3,depth=.85,end_fill_type="NOTHING",vertices=64,location=head)
 sh=obj(bpy.context.object,steel); sh.rotation_euler=(-aim).to_track_quat("Z","Y").to_euler()
 sh.modifiers.new("s","SOLIDIFY").thickness=.05
 ball(head-aim*.38,(.3,.3,.3),steel); ball(head+aim*.15,(.22,.22,.22),mat("bulb",(1,.7,.38),.5,0,18))
 
def build_page(mood):
 Y=.62
 def V(x,z,d=0): return (x,Y+d,z)
 outer=[(-.66,1.28),(.6,1.36),(.54,2.82),(-.33,2.76),(-.73,2.33)]
 plate(outer,Y,.07,paper,.008)
 tube([V(x,z,.02) for x,z in outer[:1]]+[V(*outer[1],.02)],.028,ink)
 for a,bb in zip(outer,outer[1:]+outer[:1]): 
     t=bpy.data.curves.new("e","CURVE"); t.dimensions="3D"; t.bevel_depth=.028
     s=t.splines.new("POLY"); s.points.add(1); s.points[0].co=(*V(*a),1); s.points[1].co=(*V(*bb),1)
     o=bpy.data.objects.new("e",t); S.collection.objects.link(o); o.data.materials.append(ink); ball(V(*a),(.028,)*3,ink)
 plate([(-.73,2.33),(-.33,2.76),(-.3,2.36)],Y-.05,.03,paper,.005)
 tube([V(-.73,2.33,-.05),V(-.3,2.36,-.05),V(-.33,2.76,-.05)],.016,ink)
 for d in (-1,1):
     x=d*.21-.03; ball(V(x,2.02,-.02),(.07,.03,.1),ink); ball(V(x-.02,2.055,-.055),(.018,.01,.022),white)
     tube([V(x+d*.15,2.2,-.03),V(x,2.26,-.03),V(x-d*.12,2.31,-.03)],.022,ink)
 if mood=="happy": tube([V(-.23,1.72,-.04),V(-.03,1.58,-.05),V(.17,1.72,-.04)],.032,ink)
 else:
     plate([(-.23+.2*(1-math.cos(a)),1.6+.2*math.sin(a)) for a in [i*math.pi/14 for i in range(15)]],Y-.02,.02,ink)
     ball(V(-.03,1.63,-.03),(.11,.01,.04),mat("tongue",(.45,.12,.12),.5))
 def limb(p,r=.075):
     tube([(x,y+.05,z) for x,y,z in p],r+.028,ink); tube([(x,y-.03,z) for x,y,z in p],r,paper)
 hip=V(0,.3)
 limb([V(-.02,1.27),V(.08,.75),hip])
 for d in (-1,1):
     limb([V(-.01,1.12),V(d*.62,1.02,-.05),V(d*.92,.62,-.1),V(d*.98,.15,-.05)])
     for k in range(4):
         x=d*.98+(k-1.5)*.085
         limb([V(d*.98,.15,-.05),(x,Y-.22,.11),(x+d*.03,Y-.37,-.02)],.03)
 for d,p in ((-1,[hip,(-.3,-.05,.3),(-.42,-.55,-.05),(-.3,-.66,-.55),(-.46,-.76,-.74)]),(1,[hip,(.34,0,.32),(.55,-.45,.02),(.36,-.55,-.45),(.52,-.68,-.62)])):
     limb(p)
 

def C(r,g,b,rough=.6,emit=0,metal=0):
    k=(r,g,b,rough,emit,metal)
    if k not in M: M[k]=mat("c",(r,g,b),rough,metal,emit,.15,25)
    return M[k]
def group(fn,*a):
    before=set(S.collection.objects); fn(*a)
    new=[o for o in S.collection.objects if o not in before]
    e=bpy.data.objects.new("g",None); S.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    return e
def put(e,x,y,z,s=1,rz=0,ry=0):
    e.location=(x,y,z); e.scale=(s,s,s); e.rotation_euler=(0,ry,rz); return e
def page(x,y,z,s=1,mood="sad"):
    g=group(build_page,mood); h=group(lambda:None); g.parent=h; g.location=(0,-.62,.76); return put(h,x,y,z,s)
def build_person(kind,coat):
    skin=C(.72,.38,.24); cm=C(*coat)
    for d in (-1,1):
        tube([(d*.2,0,1),(d*.28,-.05,.55),(d*.22,0,.08)],.09,ink); ball((d*.27,-.1,.08),(.17,.25,.09),ink)
    cyl((0,0,1.45),.48,1.1,cm,bev=.2)
    for d in (-1,1):
        tube([(d*.4,0,1.85),(d*.75,-.1,1.5),(d*.65,-.25,1.05)],.085,cm); ball((d*.65,-.25,.98),(.13,.13,.15),skin)
    if kind=="board": cube((0,0,2.62),(1.05,.85,1.15),skin,.3)
    else: ball((0,0,2.65),(.55,.5,.72),skin)
    for d in (-1,1):
        ball((d*.19,-.49,2.75),(.06,.04,.09),ink)
        slant=.07 if kind in("board","warnock") else 0
        tube([(d*.32,-.5,2.93+slant),(d*.08,-.53,2.93-slant)],.025,ink)
    tube([(-.15,-.51,2.34),(0,-.54,2.34+(-.08 if kind=="tax" else .03)),(.15,-.51,2.34)],.025,ink)
    if kind=="warnock":
        ball((0,-.3,2.2),(.42,.3,.3),C(.45,.43,.48))
        for d in (-1,1):
            bpy.ops.mesh.primitive_torus_add(major_radius=.16,minor_radius=.02,location=(d*.19,-.54,2.75),rotation=(math.pi/2,0,0)); obj(bpy.context.object,ink)
        tube([(-.04,-.55,2.77),(.04,-.55,2.77)],.015,ink)
    if kind=="tax": cube((0,-.35,3.08),(1.2,.7,.08),C(.04,.3,.18),.03,(-.25,0,0))
def person(x,y,z=0,kind="board",coat=(.03,.05,.14),s=1): return put(group(build_person,kind,coat),x,y,z,s)
def text(s,loc,size,m,ex=.02):
    c=bpy.data.curves.new("t","FONT"); c.body=s; c.size=size; c.extrude=ex; c.align_x="CENTER"; c.align_y="CENTER"
    o=bpy.data.objects.new("t",c); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(math.pi/2,0,0); c.materials.append(m); return o
def room(wall,floor):
    cube((0,7,4),(40,.3,20),C(*wall),0); cube((0,0,-.15),(40,30,.3),C(*floor),0)
    for i in range(14):   # scattered detail so no floor or wall is bare
        cube((random.uniform(-5,5),random.uniform(1.5,5),.03+i*.002),(random.uniform(.3,.8),random.uniform(.3,.6),.012),paper,0,(0,0,random.uniform(0,3)))
    for x in (-4,4):
        cube((x,6.4,2),(2.2,.9,4),wood,.08)
        for k in range(12): cube((x-.8+(k%6)*.32,5.9,1.2+(k//6)*1.5),(.24,.2,random.uniform(.8,1.1)),C(random.uniform(.03,.3),.05,random.uniform(.05,.3)),.02)
def look(cam,a,b,t):
    p=Vector(a[0]).lerp(Vector(b[0]),t); g=Vector(a[1]).lerp(Vector(b[1]),t)
    cam.location=p; cam.rotation_euler=(g-p).to_track_quat("-Z","Y").to_euler()
    cam.data.dof.focus_distance=(g-p).length
def lights(key,col=(1,.65,.35),power=600,sky=(.05,.06,.16),fill=(.25,.35,1)):
    w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True
    bg=w.node_tree.nodes["Background"]; bg.inputs[0].default_value=(*sky,1)
    light("POINT",key,col,power,.3); light("AREA",(-6,-3,5),fill,250,3); light("AREA",(2,-7,4),(.8,.7,1),150,4)
    ball(key,(.16,.16,.16),C(*col,.5,12)).visible_shadow=False
cl=lambda v:max(0,min(1,v))
ease=lambda v:cl(v)**2*(3-2*cl(v))
STD=(((0,-12,3.6),(0,0,2)),((0,-10.5,3.3),(0,0,1.9)))

def s1():
    build_shredder()
    g=page(0,.62,-.76); lamp=(1.6,.45,2.5); 
    lights(lamp,power=280,sky=(.035,.05,.16))
    def up(t):
        f=ease((t-.45)/.08); g.location.z=-.76+.25*f+.04*math.sin(t*60)*f
    return (((-.7,-11,7.2),(0,0,.5)),((-.4,-8.6,5.6),(0,.3,1))),up
def s2():
    room((.03,.05,.2),(.09,.05,.1))
    for x in (-1.85,1.85):
        cube((x,1,1.9),(1.8,1.3,1.6),C(.5,.45,.35),.15); cube((x,.33,1.95),(1.4,.05,1.15),C(.1,.55,.6,.3,2),.05); cube((x,1,.9),(.7,.7,.5),C(.35,.3,.25)); cube((x,.5,.55),(2,1.4,.2),C(.5,.45,.35))
    tube([(-1.1,.8,1.4),(0,.5,1),(1.1,.8,1.4)],.035,C(.8,.5,.1,.4,1))
    g=page(0,.5,1,.6); lights((0,-1,5.2))
    def up(t): g.location=(-1.1+2.2*ease(t),.5,1+1.1*math.sin(math.pi*ease(t))); g.rotation_euler.y=.35*math.sin(t*25)
    return STD,up
def s3():
    room((.08,.04,.1),(.09,.045,.035))
    cyl((0,0,.35),2.8,.7,C(.7,.66,.58,.25),bev=.3); cyl((0,0,.69),2.4,.08,C(.45,.1,.03,.15))
    L=[]
    for i in range(30):
        o=text(random.choice("PDFAQRSTXZ"),(0,0,0),.5,C(.9,.65,.25),.07); o.rotation_euler=(0,0,random.uniform(0,6)); L.append((o,random.uniform(1,2.2),random.uniform(0,6)))
    g=page(0,0,.2,.9); lights((-3,-1,4.5))
    def up(t):
        for o,r,a in L: o.location=(r*math.cos(a+t*1.5),r*math.sin(a+t*1.5),.78)
        g.location.z=.2+.12*math.sin(t*9)
    return (((0,-8,9),(0,0,.8)),((0,-6,7.5),(0,0,.9))),up
def s4():
    room((.04,.035,.11),(.12,.07,.1))
    cube((-.7,1.2,1.3),(3.6,2,2.2),C(.25,.23,.32,.35),.35); cube((-.7,.2,.95),(2.6,.1,.35),ink,.05); cube((-.7,1.3,2.55),(3,1.4,.4),C(.14,.12,.2),.1)
    for i in range(3): cube((-1.7+i,1.2,3),(.6,.05,.8),paper,0,(random.uniform(-.3,.3),random.uniform(-.5,.5),0))
    out=cube((-.7,.1,.95),(2,1.4,.02),paper,0); w=person(1.15,-.6,0,"warnock",(.6,.3,.02),.85); lights((-3.2,-1.5,4.5))
    def up(t):
        p=ease((t-.65)/.15); out.location=(-.7,.9-1.3*p,.95-.2*p); w.location.x=1.15-.1*math.sin(t*3)
    return (((0,-12,3.8),(0,.3,1.8)),((-.3,-8.5,3),(-.4,.3,1.6))),up
def s5():
    room((.03,.025,.12),(.14,.06,.08))
    cube((.5,0,.06),(3.6,2.4,.08),paper,.01)
    for i in range(7): cube((.5,-.9+i*.25,.11),(2.8,.05,.01),C(.1,.08,.15),0)
    T=[]
    for x,h in ((-.6,2),(.5,3),(1.6,2)):
        def tower(h=h):
            cyl((0,0,h/2),.42,h,C(.5,.27,.1)); bpy.ops.mesh.primitive_cone_add(radius1=.6,depth=.9,location=(0,0,h+.45)); obj(bpy.context.object,C(.25,.04,.08))
            cube((0,-.42,h*.6),(.2,.05,.4),C(1,.6,.2,.5,3),.02)
        e=group(tower); e.location=(x,.3,.1); T.append(e)
    person(-1.8,-.3,0,"warnock",(.6,.3,.02),.8); lights((2.8,-.5,3.8))
    def up(t):
        for i,e in enumerate(T): e.scale.z=max(.02,ease((t-.15-i*.12)/.35))
    return (((0,-9,3),(0,0,1.4)),((0,-13,4),(0,0,2))),up
def s6():
    room((.05,.03,.14),(.08,.07,.1))
    cube((0,2,2.6),(4.4,.8,4.8),C(.14,.09,.2),.15); cube((0,1.55,3),(3.6,.1,3),C(1,.65,.28,.5,1.2),.05)
    cyl((0,1.35,3.5),.9,.08,C(.45,.65,.75,.15,0,1),(math.pi/2,0,0)); cyl((0,1.28,3.5),.2,.08,C(1,.65,.28,.5,1.2),(math.pi/2,0,0))
    cube((0,1.25,2),(2.6,.15,.65),paper,.05); text("READ: $50",(0,1.16,2),.42,ink)
    a=person(-4,-.8,0,"board",(.05,.15,.3),.75); b=person(-1.8,-.8,0,"board",(.22,.07,.18),.75); lights((3,-1.5,5))
    def up(t):
        for i,p in enumerate((a,b)): p.location.x=-4+i*2.2+4*t; p.location.z=.08*abs(math.sin(t*16+i))
    return (((-1,-12,3.8),(-.5,0,2.3)),((1,-11,3.6),(.5,0,2.3))),up
def s7():
    room((.03,.025,.09),(.07,.04,.08))
    for x in (-2.1,0,2.1): person(x,2.2,0,"board")
    cube((0,0,1.15),(8,3,.3),wood,.08)
    cube((3,0,1.6),(1.4,1.2,.6),steel,.12); cube((3,0,1.93),(1.1,.12,.06),ink,0)
    g=page(-1,-.3,1.3,.55)
    def arm():
        tube([(-2.5,.3,2),(-1.2,.2,1.3),(0,0,0)],.16,C(.6,.3,.02)); ball((0,0,0),(.45,.35,.22),C(.72,.38,.24))
        for k in range(4): tube([(.2,-.24+k*.16,0),(.65,-.26+k*.17,-.12)],.07,C(.72,.38,.24))
    h=group(arm); lights((0,-1.2,5.5))
    def up(t):
        x=-1+2*ease(t/.5); g.location.x=x; s=ease((t-.5)/.06); h.location=(x-.3,-.3,4.6-2.3*s)
    return (((0,-11,5),(0,0,2)),((0,-9,4.4),(0,0,1.8))),up
def s8():
    room((.14,.07,.14),(.18,.08,.05))
    cube((0,3,2.4),(3,.3,4.8),C(1,.62,.2,.5,2.5),0)
    for d in (-1,1): cube((d*1.7,2.8,2.5),(.35,.5,5),wood,.05)
    cube((-2.4,2,2.4),(1.8,.2,4.8),wood,.05,(0,0,.7))
    person(0,1.6,0,"tax",(.25,.12,.05))
    for i in range(14): cube((random.uniform(-.04,.04),.9,1.2+i*.07),(1.1,.8,.06),paper,.005)
    F=[]
    for i in range(49):
        r,k=divmod(i,7)
        def form():
            cube((0,0,0),(.6,.75,.03),paper,.005); o=text("1040",(0,0,.03),.2,ink,.005); o.rotation_euler=(0,0,0)
        e=group(form); F.append((e,(-2.4+k*.8,.2-r*.85,.05)))
    lights((-3,-1,5.5),(1,.55,.15),700)
    def up(t):
        n=1+48*ease((t-.2)/.65)
        for i,(e,p) in enumerate(F): e.location=p; e.scale=(1,1,1) if i<n else (0,0,0)
    return (((0,-10,3),(0,.5,2)),((0,-12,8),(0,-1,1))),up
def s9():
    room((.2,.08,.1),(.18,.08,.05))
    cyl((0,1,4),1.2,.12,C(.45,.65,.75,.15,0,1),(math.pi/2,0,0)); cyl((0,.9,4),.3,.12,ink,(math.pi/2,0,0))
    tube([(0,.9,2.8),(0,.9,2.2)],.025,ink)
    def tag():
        cube((0,0,0),(1.9,.12,1.1),paper,.08); text("$50",(0,-.09,0),.65,ink)
    g=group(tag)
    B=[]
    for d in (-1,1):
        def blade(d=d):
            cube((-.6,0,0),(1.6,.08,.16),steel,.03)
            bpy.ops.mesh.primitive_torus_add(major_radius=.3,minor_radius=.09,location=(.5,0,d*.2),rotation=(math.pi/2,0,0)); obj(bpy.context.object,C(.6,.04,.08,.3))
        e=group(blade); e.location=(1.1,.8,2.5); B.append((e,d))
    p=page(-1.4,-.3,0,.7,"happy"); lights((3,-1,5.2),(1,.55,.15))
    def up(t):
        cut=ease((t-.4)/.08); fall=cl((t-.45)/.4)**2
        g.location=(0,.9,1.65-1.1*fall); g.rotation_euler.y=.4*fall
        for e,d in B: e.rotation_euler.y=d*(.45*(1-cut)+.03)
        p.scale=(.7,.7,.7) if t>.5 else (0,0,0)
    return (((0,-12,3.6),(0,0,2.3)),((0,-8.5,2.8),(0,0,1.7))),up
def s10():
    cube((0,.6,2.5),(5.6,.4,7.4),paper,.15); cube((0,2,2),(30,.3,30),C(.03,.02,.1),0)
    L=[]
    for r,word in enumerate(("HERE","THERE")):
        for i,ch in enumerate(word):
            x=(i-(len(word)-1)/2)*.95; z=4.4-r*1.6
            ball((x,.3,z-.55),(.1,.1,.1),C(.6,.04,.08,.3,1))
            L.append((text(ch,(x,.25,z),1.1,ink,.12),.05+r*.2+i*.035,x,z))
    cube((0,0,.3),(2.6,1,1),wood,.1)
    def lid():
        cube((0,0,.5),(2.6,.2,1),wood,.08)
    l=group(lid); l.location=(0,.5,.8)
    F=[]
    for i,ch in enumerate("Aag&"):
        x=-.84+i*.56; F.append((cube((x,-.2,.9),(.42,.3,.6),steel,.04),text(ch,(x,-.37,1),.36,ink)))
    lights((-2.5,-2.5,6.5),(1,.85,.65),350,(.05,.04,.14))
    def up(t):
        for o,at,x,z in L: p=ease((t-at)/.08); o.location=(x,.25-6*(1-p),z); o.scale=(p,p,p)
        op=ease((t-.65)/.1)
        for a,b in F: a.location.z=.4+.7*op; b.location.z=.45+.75*op
    return (((-.8,-13,3.5),(-.2,0,2.6)),((.8,-12,3.2),(.2,0,2.5))),up
def s11():
    room((.05,.05,.18),(.12,.07,.1))
    def doc():
        for d in (-1,1): tube([(d*.4,0,1.1),(d*.55,0,.6),(d*.4,0,.08)],.1,ink)
        cube((0,0,2.4),(2.2,.3,2.9),C(.55,.68,.85),.1); text("DOC",(0,-.18,3.45),.42,C(.03,.08,.3))
        for d in (-1,1):
            ball((d*.35,-.18,2.9),(.1,.05,.14),ink); tube([(d*.55,-.18,3.1),(d*.18,-.18,3.2)],.035,ink)
        ball((0,-.16,2.4),(.22,.05,.17),ink)
    g=group(doc); L=[]
    for i in range(16):
        o=cube((0,0,0),(random.uniform(.6,1.4),.05,.07),C(.05,.08,.2),0)
        L.append((o,(random.uniform(-.2,.2),-.2,.9+(i%8)*.15),(random.uniform(-3,3),random.uniform(-2.5,0),random.uniform(-1,3))))
    lights((-3,-1,4.8))
    def up(t):
        g.location.z=.25*ease(t/.5)*(t<.55); p=ease((t-.55)/.3)
        for o,a,v in L: o.location=Vector(a)+Vector(v)*p; o.rotation_euler.y=v[0]*p
    return STD,up
def s12():
    room((.3,.55,.75),(.45,.22,.1))
    beige=C(.6,.52,.36)
    cube((.8,1,2.7),(3.4,1.8,2.9),beige,.3); cube((.8,.08,2.8),(2.7,.08,2.1),C(.02,.06,.1,.15),.08); cube((.8,1,1),(1,1,.6),beige,.1); cube((.8,0,.2),(3,1.4,.35),beige,.1)
    face=[text(">:(",(.8,0,2.8),1,C(.2,.9,.4,.5,2))]
    face+= [text("PDF",(.8,0,2.8),1,C(1,.08,.06,.5,2)), cube((.8,.02,3.45),(2,.04,.09),C(1,.08,.06,.5,2),0), cube((.8,.02,2.15),(2,.04,.09),C(1,.08,.06,.5,2),0)]
    p=page(-1.4,-.7,0,.75,"happy")
    def stamp():
        cube((0,0,0),(.7,.6,.3),C(.6,.04,.08),.05); cyl((0,0,.45),.14,.7,wood); ball((0,0,.85),(.24,.24,.2),wood)
    st=group(stamp); lights((-3.5,-1,5),(1,.92,.75),700,(.35,.5,.7),(.7,.8,1))
    def up(t):
        k=ease((t-.5)/.12); back=ease((t-.66)/.1); v=k*(1-back)
        st.location=Vector((-1,-.9,1.7)).lerp(Vector((.8,-.25,2.7)),v)
        for i,o in enumerate(face): s=1 if (i==0)==(t<=.62) else 0; o.scale=(s,s,s)
    return (((0,-12,3.6),(0,0,2.2)),((0,-10,3.3),(.2,0,2.3))),up
SHOTS=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12]

def setup(i):
    global S,M
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; M={}; random.seed(100+i); materials()
    (a,b),up=SHOTS[i]()
    cam=bpy.data.cameras.new("c"); cam.lens=62 if i==0 else 46; co=bpy.data.objects.new("c",cam); S.collection.objects.link(co); S.camera=co
    cam.dof.use_dof=True; cam.dof.aperture_fstop=.35
    S.render.engine="CYCLES"; S.cycles.samples=A.samples; S.cycles.use_denoising=False; S.cycles.sample_clamp_indirect=4
    S.render.resolution_x=A.width; S.render.resolution_y=A.width*16//9; S.render.use_persistent_data=True
    S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"
    def frame(t): up(t); look(co,a,b,ease(t))
    return frame
starts=[sum(DUR[:i])*FPS for i in range(13)]
def render(n,path,cur={}):
    i=max(k for k in range(12) if starts[k]<=n)
    if cur.get("i")!=i: cur["i"]=i; cur["f"]=setup(i)
    cur["f"]((n-starts[i])/(starts[i+1]-starts[i]-1))
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
import os
out=os.path.abspath(A.out); os.makedirs(out,exist_ok=True)
if A.still>=0:
    render(starts[A.still]+int(.75*DUR[A.still]*FPS),f"{out}/still{A.still:02d}.png")
else:
    a,b=map(int,A.frames.split("-"))
    for n in range(a,min(b+1,starts[12])): render(n,f"{out}/{n:04d}.png")
