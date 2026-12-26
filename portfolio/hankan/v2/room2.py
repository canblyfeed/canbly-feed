# 욕실 3D 그림을 그리는 스크립트. 사용: python room.py <old|new|hero> <출력.png> [벽색 이름] [바닥 이름] [가로px] [샘플]
import bpy,bmesh,sys,math
from mathutils import Vector
A=sys.argv[1:];MODE=A[0];OUT=A[1];WALL=A[2] if len(A)>2 else 'white';FLOOR=A[3] if len(A)>3 else 'light';RW=int(A[4]) if len(A)>4 else 480;SP=int(A[5]) if len(A)>5 else 24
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
    c=WALLS[WALL];wx,wy=[tile('w'+p,*c,.075,.2,p,.16,.0035,.4) for p in('xz','yz')];f=FLOORS[FLOOR];fl=tile('f',*f,.6,.6,'xy',.38,.003,.2,noise=.28);ceil=mat('ceil','#fbfaf7',.9)
T=.09
y0=0 if HERO else -1.0
box(-T,W+(0 if HERO else T),D,D+T,-T if HERO else 0,H,wx if not HERO else wx)
box(-T,0,y0,D,-T if HERO else 0,H,wy)
box(0,W,y0,D,-T,0,fl)
if not HERO:
    box(W,W+T,y0,D,0,H,wy);box(-T,W+T,y0,D+T,H,H+T,ceil)
else:
    e=mat('edge','#eafff5',.7);box(-T-.003,W+.012,y0-.012,y0,-T-.003,0,e);box(-T-.004,0,y0-.013,y0,-T-.004,H+.013,e);box(W,W+.012,y0-.012,D+T,-T,0,e);box(W,W+.013,D-.001,D+T,-T-.004,H+.013,e);box(-T-.003,W+.012,D,D+T,H,H+.012,e);box(-T-.003,0,y0-.012,D,H,H+.0119,e)
def toilet(cx,old):
    m=white
    if old:
        loft([(cx,1.38,0,.115,.2,2.6,1.2),(cx,1.38,.05,.11,.19,2.6,1.2),(cx,1.36,.2,.12,.2,2.4,1.2),(cx,1.33,.33,.175,.25,2.2,1.1),(cx,1.32,.385,.185,.265,2.2,1.1),(cx,1.32,.4,.18,.26,2.2,1.1)],m)
        box(cx-.2,cx+.2,1.66,1.87,.38,.76,m,.03);box(cx-.215,cx+.215,1.645,1.88,.76,.8,m,.015);cyl((cx-.14,1.655,.7),(cx-.14,1.63,.7),.012,chrome);cyl((cx-.14,1.635,.7),(cx-.08,1.63,.69),.007,chrome)
        s=mat('seat','#cdbd92',.3)
    else:
        loft([(cx,1.56,.16,.1,.18,2.6,1.5),(cx,1.5,.2,.13,.24,2.5,1.45),(cx,1.44,.3,.175,.3,2.4,1.4),(cx,1.42,.39,.185,.32,2.4,1.4),(cx,1.42,.4,.18,.315,2.4,1.4)],m)
        box(cx-.12,cx+.12,D-.012,D,.98,1.13,mat('fl','#eceeed',.25),.004);cyl((cx-.045,D-.012,1.055),(cx-.045,D-.02,1.055),.035,chrome);cyl((cx+.05,D-.012,1.055),(cx+.05,D-.02,1.055),.025,chrome);s=mat('seat','#fbfbf9',.12,coat=.4)
    yy=1.32 if old else 1.4
    loft([(cx,yy,.405,.188,.27 if old else .3,2.3,1.12),(cx,yy,.43,.19,.272 if old else .302,2.3,1.12),(cx,yy,.442,.18,.262 if old else .29,2.3,1.12)],s)
toilet(1.42,OLD)
if OLD:
    # 욕조
    m=white;o=box(.02,.78,.12,D-.01,0,.56,m,.04,5);i=box(.1,.7,.22,D-.1,.14,.8,None,.12,8);b=o.modifiers.new('x','BOOLEAN');b.object=i;b.solver='EXACT';bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='x');bpy.data.objects.remove(i)
    smooth(o,35)
    # 샤워 커튼
    cur=mat('cur','#b9b59a',.6);n=90;bm=bmesh.new();vs=[]
    for k in range(2):
        r=[]
        for q in range(n):
            y=1.12+.7*q/n;r.append(bm.verts.new((.83+.028*math.sin(q*.62)*(1 if k==0 else .8),y,.2 if k==0 else 1.93)))
        vs.append(r)
    for q in range(n-1):bm.faces.new((vs[0][q],vs[0][q+1],vs[1][q+1],vs[1][q]))
    me=bpy.data.meshes.new('cu');bm.to_mesh(me);oo=bpy.data.objects.new('cu',me);S.collection.objects.link(oo);add(oo,cur);smooth(oo,180);cyl((.83,-.3,1.95),(.83,D,1.95),.012,chrome)
    cyl((.02,1.3,.78),(.09,1.3,.78),.02,chrome);cyl((.02,1.1,.78),(.09,1.1,.78),.02,chrome);cyl((.08,1.05,.78),(.08,1.35,.78),.018,chrome);pipe([(.09,1.2,.78),(.17,1.2,.78),(.19,1.2,.7)],.014,chrome)
    pipe([(.05,1.3,.8),(.05,1.32,1.2),(.05,1.4,1.7)],.008,chrome);cyl((.04,1.4,1.7),(.13,1.33,1.66),.02,chrome,r2=.035)
    # 다리 달린 세면대
    cx=2.1
    loft([(cx,1.68,0,.1,.09,2.4,1.2),(cx,1.68,.1,.075,.07,2.4,1.2),(cx,1.68,.62,.08,.075,2.4,1.2),(cx,1.68,.68,.12,.1,2.4,1.2)],m)
    loft([(cx,1.66,.66,.1,.1,2.6,1.6),(cx,1.63,.74,.23,.19,2.7,1.3),(cx,1.62,.83,.27,.23,3,1.15),(cx,1.62,.85,.265,.225,3,1.15),(cx,1.6,.845,.21,.16,2.4,1),(cx,1.6,.76,.15,.11,2.2,1),(cx,1.6,.74,.05,.04,2,1)],m,cap1=True)
    for dx in(-.08,.08):cyl((cx+dx,1.8,.85),(cx+dx,1.8,.9),.018,chrome);cyl((cx+dx-.025,1.8,.91),(cx+dx+.025,1.8,.91),.01,chrome)
    pipe([(cx,1.8,.85),(cx,1.8,.93),(cx,1.72,.95),(cx,1.66,.92)],.012,chrome)
    # 노란 플라스틱 거울장
    pl=mat('pl','#cbb78c',.45);box(1.78,2.42,D-.13,D,1.2,1.78,pl,.012);box(1.81,2.15,D-.135,D-.128,1.23,1.75,mat('mir','#c3c4b4',.12,1));box(2.17,2.39,D-.14,D-.128,1.23,1.75,mat('pl2','#d7c69d',.4),.005);cyl((2.2,D-.15,1.49),(2.2,D-.135,1.49),.012,chrome)
    # 드러난 배관, 어두운 등, 낡은 수건, 청소 도구
    pp=mat('pp','#a9a084',.6,.2);pipe([(2.55,1.86,0),(2.55,1.86,2.35)],.03,pp);pipe([(cx+.02,1.86,.35),(2.55,1.86,.35)],.014,pp)
    sph((1.35,.95,H-.02),.13,mat('bulb','#ffd58a',.4,emit=5),(1,1,.45))
    tw=mat('tw','#8e7a6a',.95);cyl((W-.05,.75,1.25),(W-.05,1.35,1.25),.01,chrome);box(W-.075,W-.03,.85,1.25,.78,1.26,tw,.015)
    bl=mat('bk','#4f7f86',.45);loft([(1.02,.85,0,.12,.12,2,1),(1.02,.85,.24,.155,.155,2,1),(1.02,.85,.25,.16,.16,2,1),(1.02,.85,.24,.145,.145,2,1),(1.02,.85,.02,.11,.11,2,1)],bl)
    pipe([(1.0,1.82,0),(.98,1.86,1.15)],.012,mat('st','#a33d35',.5))
else:
    # 샤워칸: 유리, 해바라기 샤워기, 벽 선반
    g=mat('glass','#f1fbf8',.0,trans=1,ior=1.12);box(.98,.99,.62 if not HERO else .6,D,.02,2.0,g);cyl((.985,.62,.02),(.985,.62,2.0),.008,chrome);box(.975,.995,.6,D,0,.02,chrome)
    pipe([(.45,D-.03,1.05),(.45,D-.03,2.1)]+arc((.45,D-.09,2.1),.06,0,90,'yz',8)+[(.45,1.5,2.16),(.45,1.48,2.1)],.011,chrome);cyl((.45,1.48,2.085),(.45,1.48,2.1),.13,chrome)
    box(.3,.6,D-.06,D-.01,1.02,1.07,chrome,.015);pipe([(.33,D-.06,1.02),(.3,D-.12,.7),(.24,D-.1,.75),(.24,D-.07,1.3)],.007,chrome);cyl((.24,D-.09,1.28),(.24,D-.14,1.42),.018,chrome);cyl((.24,D-.13,1.4),(.24,D-.17,1.39),.045,chrome)
    sh=mat('sh','#e9e6df',.3);box(.0,.12,1.0,1.5,1.12,1.145,sh,.005)
    for y,h,c in((1.12,.17,'#c98f5a'),(1.22,.13,'#f4f1ea'),(1.33,.2,'#4d6d5f')):cyl((.06,y,1.145),(.06,y,1.145+h),.03,mat('b'+c,c,.3));cyl((.06,y,1.145+h),(.06,y,1.165+h),.012,black)
    box(.3,.6,.95,.965,.001,.004,chrome)
    # 나무 세면장
    wd=mat('wood','#b98a5b',.45);t=wd.node_tree;z=t.nodes.new('ShaderNodeTexNoise');mp=t.nodes.new('ShaderNodeMapping');tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],mp.inputs[0]);mp.inputs['Scale'].default_value=(1.5,10,26);t.links.new(mp.outputs[0],z.inputs['Vector']);z.inputs['Detail'].default_value=6;r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=hx('#9c6e42');r.color_ramp.elements[1].color=hx('#cda071');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7;t.links.new(z.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
    x0,x1=1.74,2.56;box(x0,x1,D-.47,D,.42,.78,wd,.004);box(x0,x1,D-.474,D-.469,.597,.603,mat('gap','#5a3c22',.8));top=mat('top','#f2f0eb',.2);box(x0-.01,x1+.01,D-.49,D,.78,.81,top,.004)
    cx=2.15;loft([(cx,1.62,.81,.13,.1,2.4,1),(cx,1.62,.87,.2,.15,2.5,1),(cx,1.62,.93,.225,.17,2.6,1),(cx,1.62,.935,.218,.163,2.6,1),(cx,1.62,.9,.19,.135,2.5,1),(cx,1.62,.84,.12,.08,2.3,1)],white)
    pipe([(cx,1.84,.81),(cx,1.84,1.02)]+arc((cx,1.79,1.02),.05,0,180,'yz',12)+[(cx,1.74,.99)],.011,chrome);cyl((cx+.1,1.84,.81),(cx+.1,1.84,.87),.014,chrome)
    # 나무 틀 거울장과 위쪽 등
    box(1.74,2.56,D-.14,D,1.2,1.86,wd,.004);box(1.76,2.146,D-.146,D-.139,1.22,1.84,mat('mir','#dfe5e3',.03,1),.002);box(2.154,2.54,D-.146,D-.139,1.22,1.84,mat('mir','#dfe5e3',.03,1),.002)
    box(1.85,2.45,D-.09,D-.03,1.93,1.98,mat('lamp','#ffe7c4',.5,emit=4),.02)
    # 휴지, 칫솔 컵, 슬리퍼, 세탁 바구니
    pap=mat('pap','#f6f3ec',.95);cyl((1.08,D-.03,.72),(1.08,D-.13,.72),.008,chrome);cyl((1.02,D-.09,.72),(1.14,D-.09,.72),.055,pap);box(1.025,1.135,D-.147,D-.144,.58,.72,pap)
    cup=mat('cup','#d9dcd5',.3);loft([(1.95,1.72,.81,.03,.03,2,1),(1.95,1.72,.9,.036,.036,2,1),(1.95,1.72,.895,.031,.031,2,1),(1.95,1.72,.82,.027,.027,2,1)],cup)
    for q,(dx,dy,c) in enumerate(((.028,.012,'#c9402f'),(-.022,.02,'#e7b13c'),(.0,-.028,'#3b7ea1'))):cyl((1.95-dx*.5,1.72-dy*.5,.83),(1.95+dx*1.4,1.72+dy*1.4,1.0),.0045,mat('br%d'%q,c,.4));cyl((1.95+dx*1.25,1.72+dy*1.25,.98),(1.95+dx*1.5,1.72+dy*1.5,1.01),.0085,pap)
    sl=mat('sl','#3c5a7a',.6)
    for x,a in((1.12,.18),(1.25,.05)):
        o=loft([(0,0,.0,.045,.12,2.3,1),(0,0,.022,.048,.125,2.3,1)],sl);o.location=(x,.62,0);o.rotation_euler=(0,0,a);o=loft([(0,.045,.02,.05,.055,2.2,1),(0,.045,.06,.042,.05,2.2,1),(0,.045,.07,.03,.04,2.2,1)],sl);o.location=(x,.62,0);o.rotation_euler=(0,0,a)
    # 화분, 수건, 비누병
    pot=mat('pot','#a8573a',.8);loft([(2.44,1.66,.81,.045,.045,2,1),(2.44,1.66,.9,.06,.06,2,1)],pot);gr=mat('leaf','#3f7d4e',.45)
    import random;random.seed(4)
    for k in range(26):
        a=k*2.4;l=.07+.09*random.random();o=sph((2.44+math.cos(a)*l*.6,1.66+math.sin(a)*l*.6,.93+random.random()*.16),.045,gr,(1,.5,.12));o.rotation_euler=(random.random()*.9,random.random()*1.1-.5,a)
    cyl((1.84,1.68,.81),(1.84,1.68,.93),.03,mat('soap','#b7663f',.15));cyl((1.84,1.68,.93),(1.84,1.68,.97),.008,black);cyl((1.84,1.68,.965),(1.84,1.63,.962),.006,black)
    tw=mat('tw','#e8c25a',.97);cyl((W-.05,.5,1.2),(W-.05,1.2,1.2),.009,chrome)
    n=70
    for y0_,y1_,zb,m2 in((.86,1.16,.66,tw),(.54,.8,.8,mat('tw2','#f1eee6',.97))):
        bm=bmesh.new();vs=[]
        for k in range(12):
            z=1.215-(1.215-zb)*k/11;vs.append([bm.verts.new((W-.066-.008*math.sin(q*.55+y0_*9)*(k/11)**.6-(.0 if k else -.012),y0_+(y1_-y0_)*q/n+.006*math.sin(k*.9),z+.006*math.sin(q*.13)*(k/11))) for q in range(n)])
        for a_,b_ in zip(vs,vs[1:]):
            for q in range(n-1):bm.faces.new((a_[q],a_[q+1],b_[q+1],b_[q]))
        me=bpy.data.meshes.new('tw');bm.to_mesh(me);o=bpy.data.objects.new('tw',me);S.collection.objects.link(o);add(smooth(o,180),m2);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.008
    # 배수구, 발매트
    box(.25,.75,D-.11,D-.05,.0005,.004,chrome);box(1.75,2.45,.78,1.2,.001,.025,mat('rug','#eee9de' if FLOOR=='dark' else '#c9b79c',.98),.012)
    sph((1.3,.85,H-.01),.15,mat('dl','#fff1dc',.5,emit=2.2),(1,1,.35))
# 거울에 비칠 맞은편 벽과 문
if not OLD and not HERO:
    hall=mat('hall','#d9d2c4',.9);box(-3,6,-3.1,-3,-.2,3.2,hall);box(1.55,2.35,-3.0,-2.96,0,2.05,mat('door','#a9794c',.5),.005);cyl((1.63,-2.96,1.0),(1.63,-2.9,1.0),.025,chrome)
def area(loc,rot,sz,e,col,sy=None):
    d=bpy.data.lights.new('a','AREA');d.energy=e;d.color=hx(col)[:3];d.size=sz
    if sy:d.shape='RECTANGLE';d.size_y=sy
    o=bpy.data.objects.new('a',d);o.location=loc;o.rotation_euler=[math.radians(r) for r in rot];o.visible_camera=False;o.visible_glossy=HERO;S.collection.objects.link(o);return o
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background']
if OLD:
    bg.inputs[0].default_value=hx('#d4d0c0');bg.inputs[1].default_value=.32;area((1.35,.95,H-.12),(0,0,0),.35,30,'#ffeccb');area((1.3,-1.6,1.9),(68,0,0),1.6,20,'#fff3de')
elif HERO:
    bg.inputs[0].default_value=hx('#f2fffa');bg.inputs[1].default_value=.75;area((4.2,-2.6,4.6),(42,0,45),1.6,210,'#fff4e4');area((.6,-3,2.6),(62,0,-10),2.5,40,'#ffffff')
else:
    bg.inputs[0].default_value=hx('#dfe8ee');bg.inputs[1].default_value=.38;area((1.3,.85,H-.1),(0,0,0),.4,16,'#ffe9cd');area((2.15,1.7,1.9),(-20,0,0),.5,5,'#ffe2bd',.1);area((-.0+.25,-1.9,1.75),(72,0,-22),.9,62,'#fff7ea',1.2)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co
def look(p,t):co.location=p;co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
r=S.render;r.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.max_bounces=8;S.cycles.device='CPU';S.cycles.adaptive_threshold=.03
if HERO:
    look((6.2,-5.4,4.9),(1.25,.95,1.0));c.type='ORTHO';c.ortho_scale=3.95;r.film_transparent=True;S.cycles.film_transparent_glass=True;r.resolution_x=RW;r.resolution_y=RW
else:
    look((1.5,-2.15,1.32),(1.27,1.9,1.0));c.lens=25;r.resolution_x=RW;r.resolution_y=int(RW/1.5)
    if len(A)>6:look((1.62,.42,1.22),(2.13,1.85,1.0));c.lens=38;c.dof.use_dof=True;c.dof.focus_distance=1.3;c.dof.aperture_fstop=1.6;r.resolution_y=RW
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast' if not OLD else 'AgX - Base Contrast';S.view_settings.exposure=.5 if not OLD else .35
r.image_settings.file_format='PNG';r.filepath=OUT;bpy.ops.render.render(write_still=True)
