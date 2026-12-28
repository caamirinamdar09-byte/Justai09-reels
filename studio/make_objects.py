import bpy,math,sys,time,os
from mathutils import Vector,Matrix
D=bpy.data;C=bpy.context;G='/home/claude/as/g/Models/';H='/home/claude/as/t/examples/textures/equirectangular/'
def init(w,h,hdr='monochrome_studio_02_1k',st=.75):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=C.scene;s.render.engine='CYCLES';s.cycles.samples=SP;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=8;s.render.film_transparent=True;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.resolution_x=int(w*SC);s.render.resolution_y=int(h*SC)
    W=D.worlds.new('w');s.world=W;W.use_nodes=True;n=W.node_tree;b=n.nodes.get('Background')
    if not b:
        b=n.nodes.new('ShaderNodeBackground');o=n.nodes.new('ShaderNodeOutputWorld');n.links.new(b.outputs[0],o.inputs[0])
    e=n.nodes.new('ShaderNodeTexEnvironment');e.image=D.images.load(H+hdr+'.hdr');n.links.new(e.outputs[0],b.inputs[0]);b.inputs[1].default_value=st
def L(l,t,sz,e,c=(1,1,1)):
    q=D.lights.new('l','AREA');q.size=sz;q.energy=e;q.color=c;o=D.objects.new('l',q);C.scene.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler()
def load(m,size=2.0):
    p=G+m+'/glTF/'+m+'.gltf'
    if not os.path.exists(p):p=G+m+'/glTF-Binary/'+m+'.glb'
    old=set(D.objects);bpy.ops.import_scene.gltf(filepath=p);new=[o for o in D.objects if o not in old];C.view_layer.update()
    P=[o.matrix_world@Vector(c) for o in new if o.type=='MESH' for c in o.bound_box]
    a=Vector([min(p[i] for p in P) for i in range(3)]);b=Vector([max(p[i] for p in P) for i in range(3)]);k=size/max(b-a);r=D.objects.new('root',None);C.scene.collection.objects.link(r)
    for o in new:
        if o.parent is None:o.parent=r
    r.scale=(k,)*3;r.location=-(a+b)/2*k;v=D.objects.new('piv',None);C.scene.collection.objects.link(v);r.parent=v;return v,(b-a)*k
def cam(l,t,lens=70):
    c=D.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;o=D.objects.new('c',c);C.scene.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler();C.scene.camera=o
def go(n):
    s=C.scene;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath=f'/home/claude/r4/{OUT}/{n}.png';t=time.time();bpy.ops.render.render(write_still=True);print('DONE',n,round(time.time()-t,1),flush=True)
def std():L((-4,-4,5),(0,0,0),2.5,420,(1,.95,.88));L((4,-1,3),(0,0,0),2,200,(.8,.9,1));L((0,4,4),(0,0,0),2,300)
def obj(m,n,rz=0,rx=0,el=.18,w=1400,h=1400,size=2.0):
    init(w,h);p,d=load(m,size);p.rotation_euler=(math.radians(rx),0,math.radians(rz));std();cam((0,-6,6*el),(0,0,0),78);go(n)
def mat(c,r,m=0):
    q=D.materials.new('m');q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return q
def cyl(r,d,l,rot,m,bev=.02,v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=l,rotation=rot,vertices=v);o=C.object;o.data.materials.append(m);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;b.limit_method='ANGLE';return o
def box(l,s,m,bev=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=rot);o=C.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;return o
def sph(r,l,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=r,location=l);o=C.object;o.scale=sc;bpy.ops.object.shade_smooth();o.data.materials.append(m);return o
def tor(R,r,l,rot,m):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=l,rotation=rot,major_segments=96,minor_segments=24);bpy.ops.object.shade_smooth();C.object.data.materials.append(m)
def txt(s,z,l,rot,m,ext=.004):
    c=D.curves.new('t','FONT');c.body=s;c.font=D.fonts.load('/home/claude/r3/pb.ttf',check_existing=True);c.size=z;c.extrude=ext;c.align_x='CENTER';c.align_y='CENTER';o=D.objects.new('t',c);C.scene.collection.objects.link(o);o.location=l;o.rotation_euler=rot;c.materials.append(m);return o
R9=math.pi/2;GO=((.83,.55,.2),.2,1);BK=((.012,.012,.014),.25)
def lathe(pr,m,n=64):
    v=[(r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n),z) for r,z in pr for i in range(n)];f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)]
    q=D.meshes.new('t');q.from_pydata(v,[],f);o=D.objects.new('t',q);C.scene.collection.objects.link(o);q.materials.append(m);s=o.modifiers.new('s','SUBSURF');s.render_levels=2
    for x in q.polygons:x.use_smooth=True
    return o
def clock():
    init(1300,1600);g=mat(*GO);k=mat(*BK);w=mat((.86,.82,.74),.5);bl=mat((.02,.02,.02),.4)
    cyl(1,.55,(0,0,0),(R9,0,0),k,.08);cyl(.93,.06,(0,-.28,0),(R9,0,0),g,.02);cyl(.85,.04,(0,-.31,0),(R9,0,0),w,.005)
    for i in range(12):
        a=i*math.tau/12;txt(str(i or 12),.2,(.66*math.sin(a),-.335,.66*math.cos(a)),(R9,0,0),bl)
    for a,l,t in((-1.05,.42,.05),(1.05,.62,.035)):box((math.sin(a)*l/2,-.35,math.cos(a)*l/2),(t,.015,l),bl,.003,(0,a,0))
    cyl(.06,.05,(0,-.36,0),(R9,0,0),g,.01)
    for s in(-1,1):
        b=sph(.42,(s*.62,0,1.02),g,(1,1,.62));b.rotation_euler=(0,s*.55,0);cyl(.06,.55,(s*.6,0,-1.0),(0,-s*.45,0),g,.02)
    cyl(.03,.5,(0,0,1.15),(0,0,0),g,.005);sph(.09,(0,0,1.42),g);tor(.42,.035,(0,0,1.3),(R9,0,0),g);std();cam((-1.7,-6.6,1.0),(0,0,.2),68);go('clock')
def abacus():
    init(1500,1300);wd=mat((.07,.022,.01),.35);g=mat(*GO);k=mat(*BK)
    for x in(-1.35,1.35):box((x,0,0),(.16,.24,2.2),wd)
    for z in(-1.05,1.05):box((0,0,z),(2.6,.21,.16),wd)
    for r,sp in enumerate((3,6,2,5,4)):
        z=.78-r*.39;cyl(.022,2.6,(0,0,z),(0,R9,0),g,.002)
        for i in range(8):sph(.17,(-1.13+i*.2 if i<sp else 1.13-(7-i)*.2,0,z),g if i==sp-1 else k,(.55,1,1))
    std();cam((1.5,-6.2,1.1),(0,0,0),78);go('abacus')
def trophy():
    init(1200,1500);g=mat(*GO);k=mat(*BK);lathe([(0,0),(.5,0),(.48,.1),(.16,.24),(.1,.7),(.2,.86),(.55,1.1),(.76,1.6),(.82,2.2),(.76,2.2),(.68,1.6),(0,1.05)],g)
    for s in(-1,1):tor(.38,.055,(s*.84,0,1.68),(R9,0,0),g)
    cyl(.62,.5,(0,0,-.25),(0,0,0),k,.04);std();cam((-1,-6.8,2.0),(0,0,.86),66);go('trophy')
def pot():
    init(1100,1000);lathe([(0,-.7),(.5,-.7),(.56,-.6),(.78,.35),(.86,.36),(.88,.6),(.8,.61),(.74,.4),(0,.38)],mat((.45,.13,.05),.6));o=lathe([(.76,.44),(.5,.5),(.25,.47),(0,.52)],mat((.018,.010,.006),.95));t=D.textures.new('n','CLOUDS');t.noise_scale=.06;s=o.modifiers.new('q','SUBSURF');s.render_levels=3;d=o.modifiers.new('d','DISPLACE');d.texture=t;d.strength=.07;std();cam((0,-6,1.7),(0,0,-.03),92);go('pot')
def candle():
    init(900,1500);lathe([(0,-1.2),(.62,-1.2),(.66,-1.12),(.6,-1.06),(.18,-1.0),(.12,-.7),(.3,-.55),(.34,-.45),(0,-.45)],mat(*GO));lathe([(.27,-.5),(.27,.15),(.25,.22),(.1,.17),(0,.16)],mat((.82,.76,.64),.35));cyl(.012,.16,(0,0,.24),(0,.2,0),mat((.01,.01,.01),.9),.001);std();cam((0,-6,.9),(0,0,-.4),82);a=[o for o in C.scene.objects if o.type=='MESH'];a[0].hide_render=True;go('wax');a[0].hide_render=False;a[1].hide_render=a[2].hide_render=True;go('holder')
def plant():
    init(1700,1900);p,d=load('DiffuseTransmissionPlant',2.4);p.rotation_euler=(0,0,math.radians(20));std();cam((0,-6,.72),(.05,0,0),66)
    ms=[o for o in D.objects if o.type=='MESH' and not o.hide_render];print('MESH',[(o.name,len(o.data.vertices),[m.name for m in o.data.materials]) for o in ms],flush=True)
    lf=[o for o in ms if any(k in (o.name+' '.join(m.name for m in o.data.materials if m)).lower() for k in('leaf','leaves','plant','stem','branch'))];pt=[o for o in ms if o not in lf]
    if lf and pt:
        for o in pt:o.visible_camera=False
        go('leaves')
        for o in pt:o.visible_camera=True
        for o in lf:o.hide_render=True
        go('pot')
    else:go('plant')
def crown():
    init(1400,1200);g=mat(*GO);rd=mat((.35,.01,.02),.25);n=96;pr=[]
    v=[];f=[]
    for i in range(n):
        a=i*math.tau/n;h=.32+.75*max(0,math.cos(a*4))**1.6
        for q,z in((1,0),(1.12,h)):
            for e in(0,.05):v.append(((q+e)*math.cos(a),(q+e)*math.sin(a),z))
    for i in range(n):
        j=(i+1)%n;p,q=i*4,j*4;f+=[(p+1,q+1,q+3,p+3),(q,p,p+2,q+2),(p+2,p+3,q+3,q+2),(p,q,q+1,p+1)]
    m=D.meshes.new('c');m.from_pydata(v,[],f);o=D.objects.new('c',m);C.scene.collection.objects.link(o);m.materials.append(g)
    for x in m.polygons:x.use_smooth=True
    for z,rr in((.03,1.05),(.24,1.07)):tor(rr,.055,(0,0,z),(0,0,0),g)
    for i in range(8):
        a=i*math.tau/8
        if i%2==0:sph(.1,(1.17*math.cos(a),1.17*math.sin(a),1.12),g)
        sph(.085,(1.09*math.cos(a),1.09*math.sin(a),.135),rd,(1,1,1))
    std();cam((.9,-6.2,1.9),(0,0,.45),88);go('crown')
def glassm():
    q=D.materials.new('g');q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.02;b.inputs['IOR'].default_value=1.12;b.inputs['Alpha'].default_value=.22;b.inputs['Base Color'].default_value=(.9,.95,1,1);b.inputs['Coat Weight'].default_value=1;return q
def hourglass():
    init(1000,1700);g=mat(*GO);k=mat(*BK);lathe([(0,-1.1),(.62,-1.1),(.66,-.8),(.4,-.3),(.05,-.03),(.05,.03),(.4,.3),(.66,.8),(.62,1.1),(0,1.1)],glassm())
    lathe([(0,-1.07),(.58,-1.07),(.6,-.82),(.3,-.62),(0,-.5)],mat((.95,.55,.14),.8));lathe([(0,-.02),(.04,0),(.32,.27),(.5,.52),(.46,.56),(0,.5)],mat((.95,.55,.14),.8))
    for z in(-1.2,1.2):cyl(.86,.16,(0,0,z),(0,0,0),k,.04);cyl(.8,.05,(0,0,z*.92),(0,0,0),g,.01)
    for i in range(3):
        a=i*math.tau/3+.5;x,y=.74*math.cos(a),.74*math.sin(a);cyl(.045,2.2,(x,y,0),(0,0,0),g,.005)
        for z in(-.6,0,.6):sph(.085,(x,y,z),g,(1,1,.7))
    std();cam((0,-6.6,.9),(0,0,0),78);go('hourglass')
def dumbbell():
    init(1700,1000);k=mat((.02,.02,.022),.35);c=mat((.75,.75,.78),.18,1);g=mat(*GO);cyl(.13,2.0,(0,0,0),(0,R9,0),c,.01)
    for s in(-1,1):
        for x,r,w in((.62,.72,.26),(.92,.6,.24),(1.18,.46,.22)):cyl(r,w,(s*x,0,0),(0,R9,0),k,.06,6);cyl(r*.55,w+.02,(s*x,0,0),(0,R9,0),g if x>1.1 else k,.02)
    std();cam((1.6,-5.8,1.7),(0,0,0),72);go('dumbbell')
def door():
    init(1100,1700);w=mat((.05,.012,.01),.4);g=mat(*GO)
    for x in(-.78,.78):box((x,0,0),(.16,.3,3.0),w)
    box((0,0,1.55),(1.9,.34,.2),w)
    a=math.radians(-62);d=box((-.7+.66*math.cos(a),.66*math.sin(a),-.02),(1.32,.09,2.92),w,.02,(0,0,a))
    for z in(.72,-.72):
        for sd in(-1,1):box((-.7+.66*math.cos(a)-sd*.05*math.sin(a),.66*math.sin(a)+sd*.05*math.cos(a),z),(.9,.04,1.1),mat((.075,.018,.014),.35),.03,(0,0,a))
    sph(.075,(-.7+1.18*math.cos(a)+.1,1.18*math.sin(a)-.06,-.05),g);std();cam((.5,-7.2,.5),(0,0,.02),66);go('door')
def books():
    init(1500,1300);import random;random.seed(3);z=-1.0;pg=mat((.86,.80,.66),.8);g=mat(*GO)
    for j,(c,w,h) in enumerate([((.02,.10,.07),2.3,.36),((.16,.02,.025),2.05,.30),((.015,.03,.10),2.2,.40),((.30,.16,.03),1.8,.28),((.012,.012,.014),1.95,.34)]):
        a=random.uniform(-.22,.22);m=mat(c,.45);R=Matrix.Rotation(a,3,'Z');zc=z+h/2
        box((0,0,zc),(w-.10,1.36,h-.09),pg,.01,(0,0,a))
        for q in(-1,1):box((0,0,zc+q*(h/2-.025)),(w,1.5,.05),m,.015,(0,0,a))
        p=R@Vector((0,-.735,0));box((p.x,p.y,zc),(w,.07,h),m,.03,(0,0,a))
        for x in(-.36,.36):
            p=R@Vector((x*w,-.775,0));box((p.x,p.y,zc),(.045,.012,h*.86),g,.003,(0,0,a))
        z+=h
    std();cam((1.2,-6.4,1.7),(0,0,-.12),80);go('books')
A=dict(books=books,camera=lambda:obj('AntiqueCamera','camera',20),hourglass=hourglass,dumbbell=dumbbell,door=door,clock=clock,abacus=abacus,trophy=trophy,pot=pot,candle=candle,sofa=lambda:obj('GlamVelvetSofa','sofa',18,el=.16,w=1700,h=1100,size=2.7),plant=plant,crown=crown,skull=lambda:obj('ScatteringSkull','skull',0,el=.05),shoe=lambda:obj('MaterialsVariantsShoe','shoe',25,el=.2,w=1700,h=1300,size=2.5))
SC=float(sys.argv[1]);SP=int(sys.argv[2]);OUT=sys.argv[3]
for a in sys.argv[4:]:
    try:A[a]()
    except Exception as e:print('FAIL',a,repr(e)[:200],flush=True)
