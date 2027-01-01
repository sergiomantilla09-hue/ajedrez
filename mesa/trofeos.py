# logo, trofeos y copas: usa las piezas de construir.py. python3 trofeos.py que=N3|copa4|logo|caballo out=...
import os
aqui=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(aqui,'..','inicio','construir.py'),encoding='utf8').read()
import sys
que=next(a[4:] for a in sys.argv if a.startswith('que='));W0=next((a for a in sys.argv if a.startswith('w=')),'w=256')
exec(src[:src.index("T={'tarde'")])
def caballo2(x,y,m,rot,det):
    lathe(BA(.95)[:-2]+[(.25,.27)]+d(.2,.3)+[(0,.31)],m,(x,y,0))
    S=[(31,74),(33,66),(39,58),(46,50),(38,53),(32,56),(27,56),(23,52.5),(24,48),(27,42),(31.5,34.5),(38.5,27),(46,23.3),(47.5,18),(50,12.5),(53,17.5),(57,22),(64,27),(69.5,36),(72.5,50),(72,62),(70,74)]
    cu=bpy.data.curves.new('n','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(S)-1)
    for b,(a,c) in zip(sp.bezier_points,S):b.co=((a-50)*.0158,(74-c)*.0158,0);b.handle_left_type=b.handle_right_type='AUTO'
    sp.use_cyclic_u=True;cu.extrude=.055;cu.bevel_depth=.095;cu.bevel_resolution=7;cu.offset=-.085;cu.resolution_u=10
    o=bpy.data.objects.new('n',cu);sc.collection.objects.link(o);M=Matrix.Translation((x,y,.33))@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(math.pi/2,4,'X');o.matrix_world=M
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o=bpy.context.object;o.data.materials.clear();o.data.materials.append(m)
    q=o.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=.011;q.use_smooth_shade=True;q=o.modifiers.new('s','SMOOTH');q.factor=.6;q.iterations=16
    P=lambda a,c,z=0:M@Vector(((a-50)*.0158,(74-c)*.0158,z))
    def corta(c):
        c.hide_render=True;c.hide_viewport=True;q=o.modifiers.new('c','BOOLEAN');q.object=c;q.operation='DIFFERENCE';q.solver='EXACT'
    def surco(a,c,g,l,r,z=0,alto=1):
        bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=alto,vertices=20);k=bpy.context.object;k.scale=(l/r/2,1,1);k.matrix_world=Matrix.Translation(P(a,c,z))@(M.to_3x3().to_4x4())@Matrix.Rotation(g,4,'Z')@Matrix.Diagonal((l/r/2,1,1,1));return k
    # crin: surcos que nacen en el lomo; boca y nariz
    for a,c,g in((59.5,24.5,-.9),(65.5,30,-.65),(69.5,37.5,-.4),(71.8,45.5,-.2),(72.5,53.5,0),(72,61,.1)):corta(surco(a,c,g+.25,.2,.0095))
    corta(surco(26.5,53.2,.28,.15,.007))
    for z in(.15,-.15):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.016,location=P(26.3,48.6,z*.93),segments=20,ring_count=12);corta(bpy.context.object)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.027,location=P(43,33,z*.985));e=bpy.context.object;e.data.materials.append(det);bpy.ops.object.shade_smooth()
def metal(n,c,r=.17):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=L(c);b.inputs['Metallic'].default_value=1;b.inputs['Roughness'].default_value=r;return m
def luzA(c,p,loc,mir,s,s2=None):
    l=bpy.data.lights.new('l','AREA');l.color=L(c)[:3];l.energy=p;l.size=s
    if s2:l.shape='RECTANGLE';l.size_y=s2
    o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(mir)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def mundo(a,b,f):
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree;bg=next(x for x in n.nodes if x.type=='BACKGROUND');tc=n.nodes.new('ShaderNodeTexCoord');sp=n.nodes.new('ShaderNodeSeparateXYZ');cr=n.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=L(a);cr.color_ramp.elements[1].color=L(b);cr.color_ramp.elements[0].position=.0;cr.color_ramp.elements[1].position=.75;n.links.new(tc.outputs['Generated'],sp.inputs[0]);n.links.new(sp.outputs[2],cr.inputs[0]);n.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=f
ce=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',ce);sc.collection.objects.link(co);sc.camera=co
def cam(p,m,g):co.location=Vector(p);co.rotation_euler=(Vector(m)-Vector(p)).to_track_quat('-Z','Y').to_euler();ce.angle=math.radians(g)
sc.render.engine='CYCLES';sc.cycles.samples=spp;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.render.resolution_x=W;sc.render.resolution_y=W;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
OJ=mat('oj','#0a0705',.1)
if que=='logo':
    sc.render.film_transparent=False;BL=mat('bl','#eec588',.26,.6);caballo2(0,0,BL,-.42,OJ)
    for i in range(-5,7):
        for j in range(-3,9):box((.994,.994,.1),(i*1.0,j*1.0,-.05),mat(f'c{i}{j}','#3f5a33' if (i+j)%2 else '#22331d',.25,.5),.008)
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,9,5),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(mat('p','#2c4635',.9))
    luzA('#ffdcb0',150,(.2,6.5,1.6),(.2,9,1.8),1.5);luzA('#fff0dc',150,(-2.6,-3,3.6),(0,0,.8),2);luzA('#ffb060',230,(3.2,2.2,2.6),(0,0,.8),1.2);mundo('#141d14','#0a100b',.6)
    cam((.0,-5.4,1.75),(-.02,0,.735),15.2);ce.dof.use_dof=True;ce.dof.focus_distance=5.5;ce.dof.aperture_fstop=.9
elif que.startswith('caballo'):
    luz=que[7:];src2=src[src.index("T={'tarde'"):src.index('[luz]')+5];exec(src2);sc.render.film_transparent=True;BL=mat('bl2',T['bl'],.3,.55);caballo2(3,3,BL,-.55,OJ)
    pos=Vector((3.1,-4.4,4.05));c=Vector((3,3,.68));cam(c+(pos-Vector((3.5,3.5,0))).normalized()*9,c,10.5);sc.view_settings.exposure=T['exp']
    luzA(*T['k'],(10.5,9.5,5.2),(3.5,4.5,.3),2.2);luzA(*T['f'],(-5,1,6),(3.5,4,0),6);luzA('#ffffff',60 if luz!='dia' else 260,(3.5,-6,8),(3.5,4,0),5);luzA('#fff0dc',{'tarde':330,'noche':190,'dia':150}[luz],(-1.5,-3.5,5),(3,3,.8),2.5);mundo(T['w1'],T['w2'],.9)
else:
    k=int(que[-1]);p=que[:-1];sc.render.film_transparent=True
    m=[mat('x0','#3a4038',.35,.3),metal('x1','#c2703a',.22),metal('x2','#dfe3e6',.15),metal('x3','#f2b233',.16),metal('x4','#bfe9fb',.1)][k];ma=mat('ma','#2a1710' if k else '#23271f',.22,.8)
    if p=='copa':
        lathe([(0,.62)]+d(.1,.62)+[(.085,.7),(.1,.8)]+d(.17,.84)+[(.17,.87)]+d(.1,.9)+[(.3,1.02),(.47,1.25),(.53,1.55),(.55,1.85)]+d(.6,1.9)+d(.6,1.95)+d(.545,1.95)+[(.5,1.6),(.42,1.28),(.25,1.08),(0,1.02)],m,(0,0,0),seg=72)
        for s in(1,-1):
            cu=bpy.data.curves.new('h','CURVE');cu.dimensions='3D';sp=cu.splines.new('BEZIER');PP=[(.53,1.78),(.86,1.74),(.84,1.4),(.56,1.2),(.4,1.2)];sp.bezier_points.add(len(PP)-1)
            for b,(a,c) in zip(sp.bezier_points,PP):b.co=(a*s,0,c);b.handle_left_type=b.handle_right_type='AUTO'
            cu.bevel_depth=.045;cu.bevel_resolution=6;cu.resolution_u=24;o=bpy.data.objects.new('h',cu);sc.collection.objects.link(o);cu.materials.append(m)
        lathe([(0,0)]+d(.5,0)+d(.5,.2)+d(.4,.24)+d(.4,.5)+d(.3,.56)+[(0,.56)],ma,(0,0,0),seg=72);lathe(d(.3,.555)+d(.24,.62)+[(0,.625)],m,(0,0,0));box((.46,.03,.17),(0,-.4,.37),m if k else ma,.012)
        cam((0,-9,2.9),(0,0,1.0),14)
    else:
        an=set(bpy.data.objects);{'K':rey,'Q':dama,'R':torre,'B':alfil,'P':peon}[p](0,0,m) if p!='N' else caballo2(0,0,m,-.5,OJ if k else ma)
        e={'K':.94,'Q':1.08,'R':1.42,'B':1.24,'P':1.62,'N':1.28}[p];bpy.context.view_layer.update()
        for o in set(bpy.data.objects)-an:o.matrix_world=Matrix.Translation((0,0,.34))@Matrix.Scale(e,4)@o.matrix_world
        f=.42*e*{'P':.8,'B':.9}.get(p,1)+.1;lathe([(0,0)]+d(f+.07,0)+d(f+.07,.13)+d(f,.16)+d(f,.3)+d(f-.04,.335)+[(0,.335)],ma,(0,0,0),seg=72);lathe(d(f+.005,.2)+d(f+.012,.2)+d(f+.012,.245)+d(f+.005,.245),m,(0,0,0),seg=72)
        cam((0,-9,2.9),(0,0,1.02),15)
    luzA('#ffffff',360,(-3.6,-4,4.2),(0,0,1),1.2,3.4);luzA('#ffd9a0',420,(4,-1.2,3),(0,0,1),.8,3.4);luzA('#ffffff',160,(0,-5.5,.4),(0,0,1),4,.5);luzA('#cfe0ff',300,(-2,4.5,4),(0,0,1.2),2);luzA('#fff6ea',240 if k else 90,(-1.2,-8,2.2),(0,0,1),3,3);mundo('#77736a','#e2e0d8' if k else '#8d9086',1.0)
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.filepath=out;bpy.ops.render.render(write_still=True)
