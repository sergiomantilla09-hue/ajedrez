import bpy,math,sys,json,random
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
A=dict(a.split('=') for a in sys.argv[1:])
W=int(A.get('w',390));spp=int(A.get('s',16));luz=A.get('luz','tarde');ancho=A.get('ancho')=='1';solo=A.get('solo');out=A['out']
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
L=lambda h:tuple(((int(h[i:i+2],16)/255)**2.2) for i in(1,3,5))+(1,)
def mat(n,c,r=.3,coat=.0,grain=0,c2=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=L(c);b.inputs['Roughness'].default_value=r
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.12
    if grain:
        tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,9,1.1) if grain==1 else (1.2,9,9);no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.6;no.inputs['Detail'].default_value=7;no.inputs['Distortion'].default_value=1.1
        cr=t.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.34;cr.color_ramp.elements[1].position=.66;cr.color_ramp.elements[0].color=L(c2 or c);cr.color_ramp.elements[1].color=L(c)
        t.links.new(tc.outputs['Object'],mp.inputs['Vector']);t.links.new(mp.outputs[0],no.inputs['Vector']);t.links.new(no.outputs[0],cr.inputs[0]);t.links.new(cr.outputs[0],b.inputs['Base Color'])
    return m
def lathe(pr,mt,loc,name='p',seg=56):
    # curva suave por los puntos; un punto repetido marca una arista
    P=[];
    for i in range(len(pr)-1):
        a=pr[max(0,i-1)];b=pr[i];c=pr[i+1];d=pr[min(len(pr)-1,i+2)]
        if b==c:continue
        if a==b and i>0:a=b
        for k in range(7):
            t=k/7;P.append(tuple(.5*((2*q)+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,d)))
    P.append(pr[-1]);v=[];f=[]
    for r,z in P:
        for s in range(seg):
            g=2*math.pi*s/seg;v.append((max(0.0005,r)*math.cos(g),max(0.0005,r)*math.sin(g),z))
    for i in range(len(P)-1):
        for s in range(seg):f.append((i*seg+s,i*seg+(s+1)%seg,(i+1)*seg+(s+1)%seg,(i+1)*seg+s))
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);o.location=loc;m.materials.append(mt);m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));return o
def box(s,loc,mt,bev=.02,rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=(0,0,rot));o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4
    if mt:o.data.materials.append(mt)
    return o
d=lambda *p:[p,p]
BA=lambda k=1:[(0,0)]+d(.39*k,0)+[(.405*k,.05),(.395*k,.11)]+d(.35*k,.135)+[(.355*k,.17),(.33*k,.215)]+d(.29*k,.235)+[(.235*k,.31),(.19*k,.42)]
def rey(x,y,m):
    lathe(BA()+[(.15,.66),(.137,.9)]+d(.165,1.0)+[(.235,1.03),(.235,1.055)]+d(.17,1.08)+[(.195,1.105)]+d(.15,1.13)+[(.185,1.28),(.25,1.47)]+d(.262,1.5)+[(.2,1.565),(.09,1.6),(.05,1.64),(0,1.66)],m,(x,y,0))
    box((.062,.06,.3),(x,y,1.77),m,.018);box((.2,.06,.062),(x,y,1.79),m,.018)
def dama(x,y,m):
    lathe(BA(.97)+[(.145,.62),(.13,.84)]+d(.16,.93)+[(.225,.955),(.225,.98)]+d(.16,1.0)+[(.185,1.025)]+d(.14,1.05)+[(.165,1.2),(.24,1.38)]+d(.262,1.43)+d(.215,1.42)+[(.15,1.45),(.06,1.5)]+[(.075,1.55),(.05,1.6),(0,1.615)],m,(x,y,0))
    for k in range(9):
        g=k*2*math.pi/9;bpy.ops.mesh.primitive_uv_sphere_add(radius=.036,location=(x+.24*math.cos(g),y+.24*math.sin(g),1.44),segments=16,ring_count=8);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth()
def alfil(x,y,m):lathe(BA(.9)+[(.125,.55),(.112,.72)]+d(.14,.8)+[(.2,.82),(.2,.842)]+d(.14,.862)+[(.155,.885)]+d(.115,.905)+[(.168,.99),(.172,1.07),(.125,1.19)]+d(.045,1.27)+[(.062,1.305),(.045,1.35),(0,1.362)],m,(x,y,0))
def peon(x,y,m):lathe(BA(.8)+[(.115,.43),(.095,.53)]+d(.115,.585)+[(.178,.6),(.178,.622)]+d(.1,.645)+[(.165,.7),(.182,.775),(.165,.85),(.1,.915),(0,.94)],m,(x,y,0))
def torre(x,y,m):
    o=lathe(BA(.95)+[(.19,.5),(.172,.66)]+d(.185,.74)+[(.255,.77)]+d(.262,.8)+d(.262,1.0)+d(.185,1.0)+d(.185,.86)+[(0,.86)],m,(x,y,0))
    for k in range(3):
        c=box((.1,.8,.13),(x,y,1.0),None,.001,k*math.pi/3+.3);c.hide_render=True;q=o.modifiers.new('c','BOOLEAN');q.object=c;q.operation='DIFFERENCE';q.solver='EXACT'
def caballo(x,y,m,rot,det):
    lathe(BA(.95)[:-2]+[(.25,.27)]+d(.2,.3)+[(0,.31)],m,(x,y,0))
    # silueta de la app, con volumen
    S=[(31,74),(33,66),(39,58),(46,50),(38,53),(32,56),(27,56),(23,52.5),(24,48),(27,42),(31.5,34.5),(38.5,27),(46,23.3),(47.5,18),(50,12.5),(53,17.5),(57,22),(64,27),(69.5,36),(72.5,50),(72,62),(70,74)]
    cu=bpy.data.curves.new('n','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(S)-1)
    for b,(a,c) in zip(sp.bezier_points,S):b.co=((a-50)*.0158,(74-c)*.0158,0);b.handle_left_type=b.handle_right_type='AUTO'
    sp.use_cyclic_u=True;cu.extrude=.055;cu.bevel_depth=.095;cu.bevel_resolution=7;cu.offset=-.085;cu.resolution_u=10
    o=bpy.data.objects.new('n',cu);q=o.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=.014;q.use_smooth_shade=True;q=o.modifiers.new('s','SMOOTH');q.factor=.6;q.iterations=14;sc.collection.objects.link(o);cu.materials.append(m);o.matrix_world=Matrix.Translation((x,y,.33))@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')
    M=o.matrix_world
    for z in(.15,-.15):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.024,location=M@Vector(((43-50)*.0158,(74-33)*.0158,z)));e=bpy.context.object;e.data.materials.append(det);bpy.ops.object.shade_smooth()
T={'tarde':dict(cl='#e6dfc4',os='#66804c',mar='#4a2c19',mar2='#2c180c',ne='#2b1a12',ne2='#120a06',bl='#e0b67c',bl2='#b98247',w1='#1c2a1c',w2='#0c140e',k=('#ffbf80',1700),f=('#9db8ff',420),exp=.35,pared='#2f463f',g=('#ffdcb0',470),mesa='#1a120c'),
   'noche':dict(cl='#b4b9cc',os='#424c72',mar='#1b1d33',mar2='#0e1020',ne='#171a30',ne2='#090a16',bl='#dfe4f6',bl2='#a9b2d6',w1='#121735',w2='#060818',k=('#d3ddff',1300),f=('#b9b4e8',380),exp=.15,pared='#343a5c',g=('#a9b4f2',330),mesa='#0b0d1c'),
   'dia':dict(cl='#efe8d2',os='#5f8a45',mar='#b98653',mar2='#96683a',ne='#3b2418',ne2='#1f120b',bl='#f0d5a4',bl2='#d3a667',w1='#a9bcc6',w2='#bfc6c4',k=('#ffedd2',1300),f=('#dfeaff',650),exp=.12,pared='#a9c3cf',g=('#fff4e0',520),mesa='#cdb89a')}[luz]
NE=mat('ne',T['ne'],.24,.7,1,T['ne2']);BL=mat('bl',T['bl'],.28,.6,1,T['bl2']);CL=mat('cl',T['cl'],.22,.5);OS=mat('os',T['os'],.22,.5);MA=mat('ma',T['mar'],.3,.5,2,T['mar2']);OJ=mat('oj','#0a0705',.1)
# cámara: la misma para el tablero y para el caballo suelto
ce=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',ce);sc.collection.objects.link(co);sc.camera=co
pos=Vector((3.1,-4.4,4.05));mira=Vector((3.75,5.2,.95));co.location=pos;co.rotation_euler=(mira-pos).to_track_quat('-Z','Y').to_euler();ce.sensor_fit='HORIZONTAL'
if ancho:ce.angle=math.radians(74);ce.shift_x=.15;ce.shift_y=-.105
else:ce.angle=math.radians(float(A.get('fov',30)));ce.shift_y=-.52+30/390
H=round(W*9/16) if ancho else round(W*904/390)
sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.engine='CYCLES';sc.cycles.samples=spp;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=T['exp']
def luzA(c,p,loc,mir,s):
    l=bpy.data.lights.new('l','AREA');l.color=L(c)[:3];l.energy=p;l.size=s;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(mir)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
luzA(*T['k'],(10.5,9.5,5.2),(3.5,4.5,.3),2.2);luzA(*T['f'],(-5,1,6),(3.5,4,0),6);luzA('#ffffff',60 if luz!='dia' else 260,(3.5,-6,8),(3.5,4,0),5)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree;bg=next(x for x in n.nodes if x.type=='BACKGROUND');tc=n.nodes.new('ShaderNodeTexCoord');sp=n.nodes.new('ShaderNodeSeparateXYZ');cr=n.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=L(T['w1']);cr.color_ramp.elements[1].color=L(T['w2']);cr.color_ramp.elements[0].position=.0;cr.color_ramp.elements[1].position=.45;n.links.new(tc.outputs['Generated'],sp.inputs[0]);n.links.new(sp.outputs[2],cr.inputs[0]);n.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.9
CAM=json.load(open('camino.json')) if __import__('os').path.exists('camino.json') else []
if solo=='caballo':
    sc.render.film_transparent=True;x,y=3,3;BL=mat('bl2',T['bl'],.3,.55);luzA('#fff0dc',{'tarde':330,'noche':190,'dia':150}[luz],(-1.5,-3.5,5),(3,3,.8),2.5);caballo(x,y,BL,float(A.get('rot',-.55)),OJ)
    c=Vector((x,y,.68));p=c+(pos-Vector((3.5,3.5,0))).normalized()*9;co.location=p;co.rotation_euler=(c-p).to_track_quat('-Z','Y').to_euler();ce.angle=math.radians(10.5);ce.shift_y=0;ce.shift_x=0;sc.render.resolution_x=sc.render.resolution_y=W
else:
    for i in range(8):
        for j in range(8):box((.994,.994,.1),(i,j,-.05),CL if (i+j)%2 else OS,.008)
    for a,b,c,e in((3.5,-.86,9.44,.72),(3.5,7.86,9.44,.72)):box((a and c,e,.2),(a,b,-.06),MA,.05)
    for a in(-.86,7.86):box((.72,8,.2),(a,3.5,-.06),MA,.05)
    bpy.ops.mesh.primitive_plane_add(size=120,location=(3.5,15,7),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(mat('pa',T['pared'],.9));luzA(T['g'][0],T['g'][1],(4.6,11.5,1.2),(4.6,15,2.6),2.5)
    bpy.ops.mesh.primitive_plane_add(size=120,location=(3.5,3.5,-.17));bpy.context.object.data.materials.append(mat('me',T['mesa'],.55))
    luzA(T['k'][0],500,(-3.5,11,4),(3.5,7,1),2);rey(4,7,NE);dama(3,7,NE);alfil(5,7,NE);alfil(2,7,NE);torre(7,7,NE);torre(0,7,NE);caballo(1,7,NE,-2.2,OJ)
    for x,y in((0,6),(1,6),(7,6),(6,7)):peon(x,y,NE)
    ce.dof.use_dof=True;ce.dof.focus_distance=(Vector((4,6.3,.5))-pos).length;ce.dof.aperture_fstop=.9 if ancho else 1.1
bpy.context.view_layer.update()
if A.get('puntos'):
    f=lambda x,y,z=0:[round(v,2) for v in (lambda q:((q.x)*(1760 if ancho else 390),(1-q.y)*(990 if ancho else 904)))(w2c(sc,co,Vector((x,y,z))))]
    json.dump({f'{i},{j}':[f(i,j)]+[f(i+a*.47,j+b*.47) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]+[f(i,j,1)] for i in range(8) for j in range(8)},open(A['puntos'],'w'))
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA' if solo else 'RGB';sc.render.filepath=out;bpy.ops.render.render(write_still=True)
