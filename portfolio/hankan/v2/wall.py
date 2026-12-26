# 정면에서 본 타일 벽을 그린다. 사용: python wall.py <green|white|broken|bed> <출력.png> <칸 가로> <칸 세로> <칸당 px> <샘플> [시작칸x 시작칸y]
# 네 가지가 같은 씨앗값과 같은 빛을 써서, 칸 단위로 겹쳐도 반사가 이어진다.
import bpy,bmesh,sys,math,random
from mathutils import Vector
A=sys.argv[1:];K=A[0];OUT=A[1];NX,NY,PX,SP=map(int,A[2:6]);OX,OY=(int(A[6]),int(A[7])) if len(A)>7 else (0,0)
CX,CY=20,8
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def hx(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(n,cols,rough,coat=0,bump=0,scale=3):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];I=b.inputs;I['Roughness'].default_value=rough;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.03
    o=N.new('ShaderNodeObjectInfo');r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].color=hx(cols[0]);e[1].color=hx(cols[-1])
    if len(cols)>2:q=e.new(.55);q.color=hx(cols[1])
    L.new(o.outputs['Random'],r.inputs[0]);tc=N.new('ShaderNodeTexCoord');z=N.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.1;z.inputs['Detail'].default_value=8;L.new(tc.outputs['Object'],z.inputs['Vector'])
    x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=.14;L.new(r.outputs[0],x.inputs[6]);g=N.new('ShaderNodeValToRGB');g.color_ramp.elements[0].position=.3;g.color_ramp.elements[1].position=.7;g.color_ramp.elements[0].color=(.6,.66,.62,1);L.new(z.outputs[0],g.inputs[0]);L.new(g.outputs[0],x.inputs[7]);L.new(x.outputs[2],I['Base Color'])
    if bump:
        w=N.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=scale;w.inputs['Detail'].default_value=3;ge=N.new('ShaderNodeNewGeometry');L.new(ge.outputs['Position'],w.inputs['Vector']);u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.03 if coat else .05;L.new(w.outputs[0],u.inputs['Height']);L.new(u.outputs[0],I['Normal'])
    return m
GREEN=mat('g',['#0c4a3a','#12604a','#1b6f57'],.12,1,.022,.75);WHITE=mat('w',['#e4e6df','#eceee8','#f4f5f0'],.12,1,.022,.75)
BODY=mat('b',['#b98d6b','#c69a78'],.9,0,.4,30);CEM=mat('c',['#8f8d86','#8f8d86'],.95,0,1,9);GROUT=mat('gr',['#c3c6bf','#c3c6bf'],.9,0,.5,40)
def slab(pts,z0,z1,m,bev,body=None):
    bm=bmesh.new();v=[bm.verts.new((x,y,z0)) for x,y in pts];f=bm.faces.new(v);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,0,z1-z0),verts=[e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    top=[e for e in bm.edges if all(abs(w.co.z-z1)<1e-5 for w in e.verts)];bmesh.ops.bevel(bm,geom=top,offset=bev,segments=4,profile=.6,affect='EDGES')
    me=bpy.data.meshes.new('t');bm.to_mesh(me);o=bpy.data.objects.new('t',me);S.collection.objects.link(o);me.materials.append(m)
    if body:
        me.materials.append(body)
        for p in me.polygons:
            if p.normal.z<.05 :p.material_index=1
    for p in me.polygons:p.use_smooth=abs(p.normal.z)<.999
    me.set_sharp_from_angle(angle=math.radians(50));return o
g=.5-.022
sq=[(-g,-g),(g,-g),(g,g),(-g,g)]
random.seed(11);T={}
for j in range(CY):
    for i in range(CX):T[i,j]=(random.gauss(0,.012),random.gauss(0,.012),random.uniform(-.012,.012),random.gauss(0,.004))
for j in range(OY-1,OY+NY+1):
    for i in range(OX-1,OX+NX+1):
        a,b,z,r=T[i%CX,j%CY];hole=K in('broken','bed') and i==OX and j==OY
        if hole:continue
        o=slab(sq,-.08,0,WHITE if K=='white' else GREEN,.035);o.location=(i+.5,-(j+.5),z);o.rotation_euler=(a,b,r)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.03));p=bpy.context.object
p.data.materials.append(GROUT)
if K in('broken','bed'):
    c=(OX+.5,-(OY+.5));p.location.z=-.03
    # 떼어 낸 자리의 시멘트: 흙손 자국이 남은 바탕
    bpy.data.objects.remove(p)
    for (x0,x1,y0,y1) in((-50,c[0]-g,-50,50),(c[0]+g,60,-50,50),(c[0]-g,c[0]+g,c[1]+g,50),(c[0]-g,c[0]+g,-50,c[1]-g)):
        bpy.ops.mesh.primitive_plane_add(size=1,location=((x0+x1)/2,(y0+y1)/2,-.03));q=bpy.context.object;q.scale=(x1-x0,y1-y0,1);q.data.materials.append(GROUT)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160,y_subdivisions=160,size=1.02,location=(c[0],c[1],-.14));q=bpy.context.object;q.data.materials.append(CEM);random.seed(3)
    for v in q.data.vertices:
        t=(v.co.x*.9+v.co.y*.45);v.co.z=.022*max(0,math.sin(t*38+math.sin(v.co.y*5)*.7))*(.6+.4*math.sin(v.co.x*7+v.co.y*3))+random.uniform(-.004,.004)
    for f in q.data.polygons:f.use_smooth=True
    if K=='broken':
        # 금이 간 조각 다섯 개. 오른쪽 아래 조각은 떨어져 나갔다
        P=(.07,.06);R=[(-.12,g),(g,.25),(g,-.13),(.1,-g),(-g,-.2)]
        sh=[[P,R[0],(-.2,g),(-g,g),(-g,-.2)],[P,R[1],(g,g),R[0]],[P,R[2],R[1]],None,[P,(-g,-.2),(-g,-g),R[3]]]
        jag=lambda a,b,s:[(a[0]+(b[0]-a[0])*t+n*(-(b[1]-a[1])),a[1]+(b[1]-a[1])*t+n*(b[0]-a[0])) for t,n in s]
        J=[[(.3,.05),(.62,-.04)],[(.4,-.05),(.7,.03)],[(.35,.06),(.7,-.03)],[(.3,-.06),(.65,.05)],[(.4,.04),(.75,-.05)]]
        for n,(ax,ay,dz,mv) in enumerate([(.012,-.02,0,(-.006,.004)),(-.02,.018,.012,(.006,.006)),(.03,.03,.02,(.012,-.004)),(0,0,0,(0,0)),(-.03,-.012,.006,(-.004,-.01))] ):
            if sh[n] is None:continue
            s=[P]+jag(P,R[n],J[n])+[R[n]]+[q for q in ([(g,g)] if n==1 else [(-g,-g)] if n==4 else [])]
            if n==0:s=[P]+jag(P,R[4],J[4])[:]+[R[4],(-g,g),R[0]]+jag(P,R[0],J[0])[::-1];s=s[::-1]
            elif n==1:s=[P]+jag(P,R[0],J[0])+[R[0],(g,g),R[1]]+jag(P,R[1],J[1])[::-1];s=s[::-1]
            elif n==2:s=[P]+jag(P,R[1],J[1])+[R[1],R[2]]+jag(P,R[2],J[2])[::-1];s=s[::-1]
            elif n==4:s=[P]+jag(P,R[4],J[4])+[R[4],(-g,-g),R[3]]+jag(P,R[3],J[3])[::-1]
            o=slab(s,-.08,0,GREEN,.012,BODY);o.location=(c[0]+mv[0],c[1]+mv[1],dz);o.rotation_euler=(ax,ay,0)
def area(loc,to,sx,sy,e,col,gl=True):
    d=bpy.data.lights.new('a','AREA');d.energy=e;d.color=hx(col)[:3];d.shape='RECTANGLE';d.size=sx;d.size_y=sy;o=bpy.data.objects.new('a',d);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_glossy=gl;S.collection.objects.link(o)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;bg=N['Background'];bg.inputs[1].default_value=.8
# 타일마다 조금씩 다른 방향을 비추도록, 창문 여러 개가 있는 방을 하늘 대신 쓴다
tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,.5);mp.inputs['Scale'].default_value=(5,5,5);z=N.new('ShaderNodeTexNoise');z.inputs['Detail'].default_value=1;r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.40;e[0].color=(.10,.12,.115,1);e[1].position=.72;e[1].color=(.8,.84,.82,1)
L.new(tc.outputs['Generated'],mp.inputs[0]);L.new(mp.outputs[0],z.inputs['Vector']);L.new(z.outputs[0],r.inputs[0]);L.new(r.outputs[0],bg.inputs[0])
area((OX+NX/2-16,OY+16,14),(OX+NX/2,-OY-NY/2,0),6,6,9000,'#fff4e2',False)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.type='ORTHO';c.ortho_scale=max(NX,NY);co.location=(OX+NX/2,-(OY+NY/2),10)
R=S.render;R.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.device='CPU';S.cycles.adaptive_threshold=.03;S.cycles.max_bounces=4;R.resolution_x=NX*PX;R.resolution_y=NY*PX
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.3;R.image_settings.file_format='PNG';R.filepath=OUT;bpy.ops.render.render(write_still=True)
