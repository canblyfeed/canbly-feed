# 움직이는 3D 아이콘. 사용: python icons_anim.py <이름> <장면을 담을 폴더> [장면 수]
import bpy,bmesh,sys,math
from mathutils import Vector
A=['icon']+sys.argv[2:4];MODE='icon';NAME=sys.argv[1];OUT=sys.argv[2];WALL='white';FLOOR='light';RW=240;SP=20;NF=int(sys.argv[3]) if len(sys.argv)>3 else 20
W,D,H=2.6,1.9,2.35
OLD=MODE=='old';HERO=MODE=='hero'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def hx(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(n,col,rough=.4,metal=0,trans=0,emit=0,coat=0,ior=1.45):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=hx(col);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Transmission Weight'].default_value=trans;I['IOR'].default_value=ior;I['Coat Weight'].default_value=coat
    if emit:I['Emission Color'].default_value=hx(col);I['Emission Strength'].default_value=emit
    return m
def tile(n,c1,c2,grout,tw,th,plane,rough=.18,gap=.004,bump=.25,dirt=0,noise=0):
    m=mat(n,c1,rough);t=m.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF']
    g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');c=N.new('ShaderNodeCombineXYZ');L.new(g.outputs['Position'],s.inputs[0])
    a,bb={'xz':('X','Z'),'yz':('Y','Z'),'xy':('X','Y')}[plane];L.new(s.outputs[a],c.inputs[0]);L.new(s.outputs[bb],c.inputs[1])
    k=N.new('ShaderNodeTexBrick');k.offset=0;k.squash=1;L.new(c.outputs[0],k.inputs['Vector']);I=k.inputs
    I['Scale'].default_value=1;I['Brick Width'].default_value=tw;I['Row Height'].default_value=th;I['Mortar Size'].default_value=gap;I['Mortar Smooth'].default_value=.15
    I['Color1'].default_value=hx(c1);I['Color2'].default_value=hx(c2);I['Mortar'].default_value=hx(grout);col=k.outputs['Color']
    def mix(fac,ca,cb,mode='MIX'):
        x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=mode
        if isinstance(fac,float):x.inputs[0].default_value=fac
        else:L.new(fac,x.inputs[0])
        for i,v in((6,ca),(7,cb)):
            if isinstance(v,tuple):x.inputs[i].default_value=v
            else:L.new(v,x.inputs[i])
        return x.outputs[2]
    if noise or dirt:
        z=N.new('ShaderNodeTexNoise');L.new(c.outputs[0],z.inputs['Vector']);z.inputs['Scale'].default_value=2.2 if dirt else 5;z.inputs['Detail'].default_value=9;z.inputs['Roughness'].default_value=.68
        r=N.new('ShaderNodeValToRGB');L.new(z.outputs[0],r.inputs[0]);r.color_ramp.elements[0].position=.42;r.color_ramp.elements[1].position=.74
        q=N.new('ShaderNodeMath');q.operation='MULTIPLY';L.new(r.outputs[0],q.inputs[0]);q.inputs[1].default_value=dirt or noise
        col=mix(q.outputs[0],col,hx('#6b5a35') if dirt else hx('#8f8a80'))
    if dirt:
        # 아래쪽일수록 물때가 진하다
        r=N.new('ShaderNodeMapRange');L.new(s.outputs['Z'],r.inputs[0]);r.inputs[1].default_value=0;r.inputs[2].default_value=.9;r.inputs[3].default_value=.42;r.inputs[4].default_value=0
        z=N.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=7;L.new(c.outputs[0],z.inputs['Vector']);q=N.new('ShaderNodeMath');q.operation='MULTIPLY';L.new(r.outputs[0],q.inputs[0]);L.new(z.outputs[0],q.inputs[1]);col=mix(q.outputs[0],col,hx('#4d4326'))
    L.new(col,b.inputs['Base Color'])
    u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.004;u.invert=True;L.new(k.outputs['Fac'],u.inputs['Height']);
    if not dirt:
        z=N.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=9;L.new(c.outputs[0],z.inputs['Vector']);u2=N.new('ShaderNodeBump');u2.inputs['Strength'].default_value=.12;u2.inputs['Distance'].default_value=.01;L.new(z.outputs[0],u2.inputs['Height']);L.new(u.outputs[0],u2.inputs['Normal']);L.new(u2.outputs[0],b.inputs['Normal'])
    else:L.new(u.outputs[0],b.inputs['Normal'])
    return m
def add(o,m):
    if m:o.data.materials.append(m)
    return o
def smooth(o,ang=40):
    for p in o.data.polygons:p.use_smooth=True
    o.data.set_sharp_from_angle(angle=math.radians(ang));return o
def box(x0,x1,y0,y1,z0,z1,m,bev=0,seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));o=bpy.context.object;o.scale=(x1-x0,y1-y0,z1-z0);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;bpy.ops.object.modifier_apply(modifier='b');smooth(o)
    return add(o,m)
def cyl(p,q,r,m,v=40,r2=None):
    p,q=Vector(p),Vector(q);d=q-p;bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(p+q)/2,rotation=d.to_track_quat('Z','Y').to_euler());return add(smooth(bpy.context.object),m)
def sph(p,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=40,ring_count=20);o=bpy.context.object;o.scale=sc;return add(smooth(o,180),m)
def pipe(pts,r,m,cyc=False):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.use_fill_caps=True;s=c.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=cyc
    for i,p in enumerate(pts):s.points[i].co=(*p,1)
    s.use_smooth=True;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);c.materials.append(m);return o
def arc(c,r,a0,a1,ax,n=14):
    o=[]
    for i in range(n+1):
        t=math.radians(a0+(a1-a0)*i/n);u,v=r*math.cos(t),r*math.sin(t);o.append({'xz':(c[0]+u,c[1],c[2]+v),'yz':(c[0],c[1]+u,c[2]+v),'xy':(c[0]+u,c[1]+v,c[2])}[ax])
    return o
def loft(rings,m,n=64,cap0=True,cap1=True,sub=1):
    # ring: (cx,cy,z,rx,ry,지수,뒤쪽을 납작하게)
    bm=bmesh.new();R=[]
    for cx,cy,z,rx,ry,e,fl in rings:
        r=[]
        for i in range(n):
            t=2*math.pi*i/n;c,s=math.cos(t),math.sin(t);x=math.copysign(abs(c)**(2/e),c)*rx;y=math.copysign(abs(s)**(2/e),s)*ry
            if y>0:y*=fl
            r.append(bm.verts.new((cx+x,cy+y,z)))
        R.append(r)
    for a,b in zip(R,R[1:]):
        for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if cap0:bm.faces.new(R[0][::-1])
    if cap1:bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('l');bm.to_mesh(me);o=bpy.data.objects.new('l',me);S.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    if sub:
        s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    add(o,m);return smooth(o,55)
WALLS={'white':('#f3f1ec','#e6e3dc','#cfccc4'),'green':('#2f7a63','#256552','#b9c7bf'),'blue':('#8fb7cf','#7aa6c2','#e3ebef'),'pink':('#e3b3a6','#d9a194','#f3e4de'),'gray':('#8c9294','#7b8184','#b9bdbd')}
FLOORS={'light':('#d9d5cc','#cfcac0','#b5b0a6'),'dark':('#4c5052','#424648','#2f3233')}
white=mat('porcelain','#f7f7f5' if not OLD else '#e9e0c4',.08,coat=.5);chrome=mat('chrome','#d9dcde',.12,1);black=mat('blk','#1b1c1d',.35,.6)
if OLD:
    wx,wy=[tile('w'+p,'#e2dcc8','#d3cab0','#5b5240',.1,.1,p,.35,.006,.5,dirt=.5) for p in('xz','yz')];fl=tile('f','#8d7355','#775f45','#33291d',.05,.05,'xy',.5,.005,.5,dirt=.6)
    ceil=mat('ceil','#cfc3a2',.9)
else:
    c=WALLS[WALL];wx,wy=[tile('w'+p,*c,.075,.2,p,.12,.003,.35) for p in('xz','yz')];f=FLOORS[FLOOR];fl=tile('f',*f,.6,.6,'xy',.38,.003,.2,noise=.28);ceil=mat('ceil','#fbfaf7',.9)
gt=mat('gt','#12936f',.18,coat=.5);gd=mat('gd','#0b6e53',.25,coat=.4);wd=mat('wd','#cf9a63',.5);st=mat('st','#dfe9e5',.6);dk=mat('dk','#22443a',.4);wa=mat('wa','#5cc4e8',.05,coat=1);cr=mat('cr','#f2b84b',.4,coat=.3)
def shard(pts,z0,z1,m,off=(0,0),rot=0):
    bm=bmesh.new();c,s_=math.cos(rot),math.sin(rot);v=[bm.verts.new((x*c-y*s_+off[0],x*s_+y*c+off[1],z0)) for x,y in pts];f=bm.faces.new(v);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,0,z1-z0),verts=[e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('s');bm.to_mesh(me);o=bpy.data.objects.new('s',me);S.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True);b=o.modifiers.new('b','BEVEL');b.width=.018;b.segments=3;return add(o,m)
def drop(x,y,z,r):return loft([(x,y,z+r*(-math.cos(t)) if t<1.9 else z+r*.32+(t-1.9)*r*1.5,max(.002,r*math.sin(t)) if t<1.9 else max(.002,r*.946*(1-(t-1.9)/1.25)**1.3),)*1+(max(.002,r*math.sin(t)) if t<1.9 else max(.002,r*.946*(1-(t-1.9)/1.25)**1.3),2,1) for t in [k*.15 for k in range(1,22)]],wa)
Z=1.0
if NAME=='tile':
    box(-.56,.56,-.56,.56,-.12,0,st,.03)
    for a,b in((0,0),(0,1),(1,1)):box(-.52+a*.53,-.01+a*.53,-.52+b*.53,-.01+b*.53,0,.1,gt,.025)
    SH=[shard([(.02,-.52),(.3,-.52),(.2,-.3),(.02,-.2)],0,.1,white),shard([(.34,-.52),(.53,-.52),(.53,-.22),(.24,-.29)],0,.1,white,(.05,-.03),.05),shard([(.02,-.15),(.21,-.25),(.53,-.17),(.53,-.01),(.02,-.01)],0,.1,white)]
    NEW=box(.02,.52,-.52,-.01,0,.1,gt,.025);SP0=[o.location.copy() for o in SH]
if NAME=='drain':
    box(-.55,.55,-.55,.55,-.14,0,gt,.04);cyl((0,0,0),(0,0,.05),.4,chrome,64)
    for a in range(-3,4):
        l=math.sqrt(max(.01,.32**2-(a*.09)**2));box(a*.09-.02,a*.09+.02,-l,l,.045,.056,dk,.004)
    DR=drop(0,0,0,.2);PU=cyl((0,0,.057),(0,0,.085),.4,wa,64)
if NAME=='fan':
    box(-.55,.55,-.1,.1,-.55,.55,white,.08);cyl((0,-.1,0),(0,-.13,0),.44,gt,64);cyl((0,-.13,0),(0,-.135,0),.38,dk,64)
    BL=[]
    for k in range(5):
        o=sph((0,0,0),1,gt,(.17,.02,.085));o.data.transform(__import__('mathutils').Matrix.Scale(1,4));o.rotation_euler=(0,k*2*math.pi/5,0);o.location=(math.cos(k*2*math.pi/5)*.19,-.16,-math.sin(k*2*math.pi/5)*.19);BL.append(o)
    sph((0,-.17,0),.075,white)
if NAME=='toilet':
    loft([(0,.1,-.5,.2,.3,2.6,1.2),(0,.1,-.42,.18,.28,2.6,1.2),(0,.05,-.15,.22,.32,2.4,1.2),(0,0,.05,.32,.44,2.2,1.05),(0,0,.12,.33,.45,2.2,1.05),(0,0,.14,.32,.44,2.2,1.05)],white);loft([(0,0,.15,.33,.45,2.3,1.05),(0,0,.2,.335,.455,2.3,1.05),(0,0,.225,.31,.43,2.3,1.05)],gt);box(-.34,.34,.4,.66,.0,.6,white,.05);box(-.36,.36,.38,.68,.6,.67,white,.03);cyl((0,.53,.67),(0,.53,.7),.06,chrome)
if NAME=='tub':
    loft([(0,0,-.3,.55,.26,3,1),(0,0,-.2,.62,.3,3,1),(0,0,.15,.72,.38,3,1),(0,0,.2,.75,.41,3,1),(0,0,.24,.75,.41,3,1),(0,0,.24,.68,.34,3,1),(0,0,.14,.66,.32,3,1),(0,0,.12,.64,.31,3,1)],white);loft([(0,0,.13,.65,.315,3,1),(0,0,.16,.655,.32,3,1)],wa,sub=0)
    for x in(-.45,.45):
        for y in(-.2,.2):cyl((x,y,-.42),(x,y,-.28),.035,chrome,r2=.06)
    pipe([(.5,.42,-.3),(.5,.42,.5)]+arc((.5,.34,.5),.08,0,180,'yz')+[(.5,.26,.44)],.03,chrome)
    import random;random.seed(2)
    BU=[];
    for k in range(16):BU.append(sph((-.5+random.random()*.6,-.18+random.random()*.36,.17+random.random()*.05),.05+random.random()*.05,white))
    B0=[o.location.copy() for o in BU];UP=[sph((x,-.05,.3),q,white) for x,q in((-.35,.06),(-.05,.045),(-.2,.05))]
if NAME=='faucet':
    box(-.45,.45,-.1,.5,-.55,-.45,gt,.03);cyl((0,.25,-.45),(0,.25,-.38),.17,chrome);pipe([(0,.25,-.4),(0,.25,.22)]+arc((0,0,.22),.25,0,180,'yz',20)+[(0,-.25,.1)],.075,chrome);cyl((.05,.25,-.18),(.26,.25,-.18),.05,chrome);cyl((.26,.25,-.18),(.3,.25,.06),.035,chrome);DR=drop(0,-.25,0,.1);PU=cyl((0,-.02,-.449),(0,-.02,-.435),.22,wa,48)
if NAME=='sink':
    box(-.65,.65,-.32,.32,-.55,.15,wd,.02);box(-.7,.7,-.36,.34,.15,.23,st,.015)
    box(-.62,.62,-.325,-.318,-.5,.11,dk);DO=[]
    for a,b,x in((-.62,-.01,-.08),(.01,.62,.08)):DO.append((box(a,b,-.36,-.325,-.5,.11,gt,.015),cyl((x,-.395,-.28),(x,-.395,.0),.018,chrome)))
    box(-.45,.1,-.22,.16,.2,.236,dk,.01);box(-.47,.12,-.24,.18,.225,.24,chrome,.006);pipe([(-.17,.24,.23),(-.17,.24,.55)]+arc((-.17,.14,.55),.1,0,180,'yz')+[(-.17,.04,.5)],.03,chrome);loft([(.42,0,.23,.09,.09,2,1),(.42,0,.34,.12,.12,2,1),(.42,0,.345,.11,.11,2,1)],cr)
if NAME=='shelf':
    box(-.5,.5,-.2,.25,-.62,-.56,wd,.01);box(-.5,.5,-.2,.25,.56,.62,wd,.01);box(-.503,-.44,-.203,.253,-.623,.623,wd,.01);box(.44,.503,-.203,.253,-.623,.623,wd,.01);box(-.46,.46,.2,.25,-.6,.6,gd);box(-.46,.46,-.2,.25,-.03,.03,wd,.01)
    IT=[]
    for k,m in enumerate((white,gt,white)):IT.append((box(-.38,.08,-.15,.15,-.56+k*.13,-.44+k*.13,m,.05),))
    for x,h,m in((-.28,.3,gt),(-.08,.22,cr),(.14,.36,white)):IT.append((cyl((x,0,.03),(x,0,.03+h),.08,m),cyl((x,0,.03+h),(x,0,.09+h),.03,dk)))
    loft([(.27,-.02,-.56,.1,.1,2,1),(.27,-.02,-.36,.13,.13,2,1)],cr)
def area(loc,rot,sz,e,col,sy=None):
    d=bpy.data.lights.new('a','AREA');d.energy=e;d.color=hx(col)[:3];d.size=sz
    if sy:d.shape='RECTANGLE';d.size_y=sy
    o=bpy.data.objects.new('a',d);o.location=loc;o.rotation_euler=[math.radians(r) for r in rot];o.visible_camera=False;o.visible_glossy=HERO;S.collection.objects.link(o);return o
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=hx('#f4faf8');bg.inputs[1].default_value=.8
area((2.5,-2.2,3.4),(38,0,48),1.4,110,'#fff6ea').visible_glossy=True;area((-2.5,-2.5,1.5),(65,0,-45),1.6,30,'#ffffff')
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co
co.location=(3.2,-4.6,3.1);co.rotation_euler=(Vector((0,0,.03))-co.location).to_track_quat('-Z','Y').to_euler();c.type='ORTHO';c.ortho_scale=1.95
r=S.render;r.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.max_bounces=6;r.film_transparent=True;r.resolution_x=r.resolution_y=RW
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.45;r.image_settings.file_format='PNG';r.use_persistent_data=True
ALL=[o for o in S.collection.objects if o.type in('MESH','CURVE')]+[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name not in S.collection.objects]
from mathutils import Matrix
ease=lambda x:(lambda k:k*k*(3-2*k))(max(0,min(1,x)))
out=lambda x:1-(1-max(0,min(1,x)))**3
span=lambda t,a,b:max(0,min(1,(t-a)/(b-a)))
hide=lambda o,h:setattr(o,'hide_render',h)
BASE={o.name:o.matrix_basis.copy() for o in ALL}
def move(o,m):o.matrix_basis=m@BASE[o.name]
def about(p,m):return Matrix.Translation(p)@m@Matrix.Translation([-v for v in p])
def pose(t):
    if NAME=='tile':
        # 금 간 조각이 들썩이다 빠지고 새 타일이 내려와 붙는다
        up=ease(span(t,.2,.45))
        for k,o in enumerate(SH):
            j=math.sin(t*50+k*2)*.012*(t<.2);move(o,Matrix.Translation((.25*up*(k-.6),-.12*up,j+.75*up))@Matrix.Rotation(.5*up*(k-1),4,'Y'));hide(o,up>=.97)
        d=out(span(t,.45,.65));move(NEW,Matrix.Translation((0,0,.9*(1-d))));hide(NEW,t<.45)
    if NAME=='drain':
        f=span(t,0,.35);move(DR,Matrix.Translation((0,0,.62-.55*f*f))@Matrix.Scale(ease(span(t,0,.1))if t<.1 else 1,4));hide(DR,t>.35 or t==0)
        q=out(span(t,.33,.5))*(1-ease(span(t,.6,.97)));move(PU,about((0,0,.07),Matrix.Diagonal((max(.02,q),max(.02,q),1,1))));hide(PU,q<.04)
    if NAME=='fan':
        for o in BL:move(o,Matrix.Rotation(t*2*math.pi*2/5,4,'Y'))
    if NAME=='toilet':
        m=about((0,.1,-.5),Matrix.Rotation(math.sin(t*4*math.pi)*.085*math.sin(math.pi*t),4,(.35,1,0)))
        for o in ALL:move(o,m)
    if NAME=='tub':
        for k,o in enumerate(BU):move(o,Matrix.Translation((0,0,.018*math.sin(2*math.pi*(t+k*.37)))))
        for k,o in enumerate(UP):
            u=(t+k/3)%1;c=BASE[o.name].translation;move(o,Matrix.Translation((.04*math.sin(u*9),0,.42*u))@about(c,Matrix.Scale(max(.03,min(1,u*6)*(1 if u<.85 else (1-u)/.15)),4)))
    if NAME=='faucet':
        g=ease(span(t,0,.4));f=span(t,.4,.66);move(DR,Matrix.Translation((0,0,-.02-.36*f*f))@about((0,-.25,.1),Matrix.Scale(max(.05,g),4)));hide(DR,t>.66 or g<.05)
        q=out(span(t,.64,.8))*(1-ease(span(t,.82,1)));move(PU,about((0,-.02,-.44),Matrix.Diagonal((max(.02,q),max(.02,q),1,1))));hide(PU,q<.04)
    if NAME=='sink':
        a=(1-math.cos(2*math.pi*t))/2
        for k,(d,h) in enumerate(DO):
            x=-.62 if k==0 else .62;m=about((x,-.325,0),Matrix.Rotation((-1 if k==0 else 1)*a*(.95 if k==0 else .22),4,'Z'))
            if k==0:m=m@about((x,-.34,.11),Matrix.Rotation(.09,4,'Y'))
            move(d,m);move(h,m)
    if NAME=='shelf':
        for k,g_ in enumerate(IT):
            u=out(span(t,.05+k*.09,.2+k*.09))*(1-ease(span(t,.93,1)));o0=g_[0];b=BASE[o0.name].translation
            for o in g_:move(o,Matrix.Translation((0,-.45*(1-u),0))@about(b,Matrix.Scale(max(.02,u),4)));hide(o,u<.04)
import os
os.makedirs(OUT,exist_ok=True)
for f in range(NF):
    pose(f/NF);bpy.context.view_layer.update();r.filepath=f'{OUT}/{f:02d}.png';bpy.ops.render.render(write_still=True)
