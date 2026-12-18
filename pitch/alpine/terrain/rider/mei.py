"""Blender 4.5 • original all-mountain snowboarder. Metres, nose +X, toes -Y."""
import bpy, math, os, sys
from mathutils import Vector as V, Matrix as M, Quaternion
from math import sin,cos,pi,sqrt,exp,radians as rad
from pathlib import Path
from collections import defaultdict
os.chdir(Path(__file__).resolve().parent)
bpy.ops.wm.read_factory_settings(use_empty=True)
C=bpy.context
scene=C.scene
scene.render.fps=24
scene.unit_settings.system='METRIC'
C.preferences.filepaths.save_version=0
def R(axis,degrees): return M.Rotation(rad(degrees),3,axis)
def tr(v):return M.Translation(V(v))
def around(point,rot):return tr(point)@rot.to_4x4()@tr(-V(point))
def sat(t):return min(1,max(0,t))
def ramp(t):
    t=sat(t)
    return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def linear(h):
    return tuple(((int(h[k:k+2],16)/255+.055)/1.055)**2.4 for k in (0,2,4))+(1,)
def fabric(name,h,rough=.62,metal=0,cloth=False):
    m=bpy.data.materials.new(name)
    m.diffuse_color=linear(h);m.use_nodes=True
    tree=m.node_tree;p=tree.nodes.get("Principled BSDF")
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if cloth:
        p.inputs['Sheen Weight'].default_value=.13
        noise=tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=340
        noise.inputs['Detail'].default_value=2
        noise.location=(-600,-180)
        bump=tree.nodes.new('ShaderNodeBump');bump.location=(-320,-180)
        bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.00085
        tree.links.new(noise.outputs[0],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],p.inputs['Normal'])
    return m
snow=fabric('Shell • ivory','f5f2ff',.55,0,True)
lilac=fabric('Shell • iris','ac91ed',.48,0,True)
violet=fabric('Shell • amethyst','673ac1',.47,0,True)
plum=fabric('3L • midnight grape','302348',.52,0,True)
slate=fabric('Ripstop • raisin','48365f',.62,0,True)
dark=fabric('Rubber • charcoal','171424')
trim=fabric('Webbing • graphite','36324b',.46)
gold=fabric('Aluminium • champagne','ffbd5c',.27,.48)
steel=fabric('Steel edge','94acc2',.27,.68)
hair=fabric('Hair • ink','161123',.29)
locks=fabric('Hair • glints','332443',.36)
skin=fabric('Face • peach','f6b49c',.49)
lip=fabric('Lip tint','b94158',.39)
helmet=fabric('ABS • pearl','f3eeff',.28,.16)
# Aggregate detail by garment and shader, never a draw call per stitch.
parts=defaultdict(lambda:[[],[],[],[]])
transform=M.Identity(4)
def assign(part,weight):
    global mesh,bind,transform
    mesh=parts[part];bind=weight;transform=M.Identity(4)
def loft(rows,mat,cap=True):
    verts,faces,colors,weights=mesh
    n=len(rows[0]);base=len(verts)
    def face(f,m):faces.append(f);colors.append(m)
    for j,row in enumerate(rows):
        for i,p in enumerate(row):
            p=transform@V(p)
            verts.append(p)
            weights.append(bind(p) if callable(bind) else bind)
            if j:
                a=base+(j-1)*n+i;b=a+1 if i+1<n else a-n+1
                face((a,b,b+n,a+n),mat(j-1,i) if callable(mat) else mat)
    if cap:
        top=base+n*(len(rows)-1)
        face(tuple(reversed(range(base,base+n))),mat(0,0) if callable(mat) else mat)
        face(tuple(range(top,top+n)),mat(len(rows)-2,0) if callable(mat) else mat)
def phi(n):return [2*pi*i/n for i in range(n)]
def power(x,k):return math.copysign(abs(x)**k,x)
# z, radius-x, radius-y, centre-x, centre-y. Folds run obliquely across panels.
def profile(rows,mat,n=32,k=1,wr=0,shape=None,cap=True):
    out=[]
    for j,row in enumerate(rows):
        z,w,d,x,y=(*row,*([0]*(5-len(row))))
        ring=[]
        for a in phi(n):
            f=1+wr*(.45*sin(5*a+z*19)+.31*sin(9*a+z*8)+.17*sin(16*a-z*20)+.38*sin(70*z+3*sin(2*a)))
            p=V((x+w*power(cos(a),k)*f,y+d*power(sin(a),k)*f,z))
            ring.append(shape(j,a,p) if shape else p)
        out.append(ring)
    loft(out,mat,cap)
def oval(c,r,m,n=16,l=10,rot=None,k=1):
    rows=[]
    for j in range(l+1):
        t=pi*(j/l-.5)*.997
        rows.append([V(c)+(rot or M.Identity(3))@V((r[0]*power(cos(t)*cos(a),k),r[1]*power(cos(t)*sin(a),k),r[2]*power(sin(t),k))) for a in phi(n)])
    loft(rows,m)
def pipe(path,r,mat,n=7,flat=1):
    out=[];x=None
    for i,c in enumerate(path):
        v=(V(path[min(i+1,len(path)-1)])-V(path[max(0,i-1)])).normalized()
        if x is None:x=v.orthogonal().normalized()
        b=v.cross(x).normalized();x=b.cross(v).normalized()
        t=r[i] if isinstance(r,list) else r
        out.append([V(c)+t*(cos(a)*x+sin(a)*b*flat) for a in phi(n)])
    loft(out,mat)
def ring(z,w,d,y,r,m,x=0,k=1):
    pipe([(x+w*power(cos(a),k),y+d*power(sin(a),k),z) for a in phi(40)+[2*pi]],r,m)
def badge(x,y,z,s,mat,sign=1):
    for i in [-1,1]:
        pipe([(x+s*i*.92,y,z-s*.28),(x+s*.28*i,y+sign*.002,z+s*.52),(x-s*.32*i,y,z-s*.28)],s*.085,mat)
    oval((x,y,z+s*.74),(s*.12,.002,s*.12),gold,10,6)
def blend(a,b,t):
    t=ramp(t)
    return {a:1-t,b:t}
board='Deck'
def rocker(x):return .007*max(0,1-abs(x/.5)**2)+.057*(max(0,abs(x)-.545)/.215)**2.25
def sidecut(x):
    a=abs(x)
    return (.121+.024*(min(a,.62)/.62)**2)*sqrt(max(.0002,1-max(0,(a-.62)/.14)**2.5))
assign('01 • Twin 152 / carbon',board)
# Perimeter extrusion along X with a real sidecut, raised ends, base and steel rails.
base=fabric('Base • indigo','35126f',.28)
orchid=fabric('Base • magenta','cb5ad7',.3)
def deckcolor(j,i):
    a=abs((j+.5)/120*2-1)
    if 7<=i<=9 or i>16:return steel if i in (7,17) else gold
    return (gold if j in (14,17,102,105) else
            (orchid if a>.87 else violet if a>.65 else base) if i<=6 else
            (violet if a>.92 or i in (10,16) else lilac if a>.57 else snow))
def section(x):
    w=sidecut(x);b=rocker(x)
    return [(x,w*q,b+t) for q,t in [*[(i/3.5-1,0) for i in range(8)],(1,.003),(1,.011),*[(1-i/3.5,.014) for i in range(8)],(-1,.011),(-1,.003)]]
loft([section(.76*(j/60-1)) for j in range(121)],deckcolor)
for s in (-1,1):
    for n in range(3):
        x=(.52+n*.041)*s
        pipe([(x-.047*s,-.097,rocker(x-.047*s)+.015),(x,0,rocker(x)+.016),(x-.047*s,.097,rocker(x-.047*s)+.015)],.004,gold if n==0 else snow)
    for u in [-1,1]:
        for w in [.18,.36]:
            oval((s*w,u*.021,rocker(w)+.014),(.005,.005,.002),steel,10,4)
ankles={};hips={};knees={};shoulders={};elbows={}
for s in [-1,1]:
    side='L' if s>0 else 'R'
    A=V((.255*s,.032,.126));ankles[s]=A
    assign('02 • BOA / straps / highbacks',board)
    transform=tr((s*.255,.032,0))@R('Z',s*15).to_4x4()
    for z,rx,ry,m in [(.03,.073,.149,trim),(.043,.066,.143,steel),(.057,.068,.141,dark),(.068,.065,.135,plum)]:
        oval((0,-.039,z),(rx,ry,.012),m,28,6,k=.43)
    profile([(.064,.064,.137,0,-.039),(.09,.066,.132,0,-.038),(.114,.06,.116,0,-.026),(.15,.061,.087,0,-.006),(.207,.059,.075),(.266,.062,.07)],dark,28,.71)
    # Layered toe and heel cups, highback and articulated ladders
    oval((0,.083,.16),(.073,.019,.136),violet,22,12,R('X',8),.64)
    oval((0,.098,.182),(.057,.012,.101),trim,18,10,R('X',8),.68)
    for u in [-1,1]:
        pipe([(u*.061,.09,.143),(u*.072,.035,.073),(u*.071,-.101,.047)],.011,lilac)
        oval((u*.074,.009,.089),(.006,.014,.014),gold)
    for y,z in [(-.114,.12),(-.042,.164)]:
        pipe([(.071*cos(a*pi/16),y-.025*sin(a*pi/16),z-.061+.069*sin(a*pi/16)) for a in range(17)],.019,snow,10)
        oval((s*.064,y-.011,z-.024),(.019,.023,.022),gold,k=.5)
        for j in range(4):
            pipe([(s*.08,y-.022,z-.039+j*.009),(s*.08,y+.002,z-.036+j*.009)],.002,trim)
    oval((0,-.078,.206),(.022,.01,.022),steel)
    H=V((.105*s,.032,.925));K=V((.212*s,-.076,.526))
    hips[s]=H;knees[s]=K
    def legs(p):
        if p.z<.3:return blend(board,'shin.'+side,(p.z-.14)/.15)
        if p.z<.73:return blend('shin.'+side,'quad.'+side,(p.z-.432)/.2)
        return blend('quad.'+side,'Pelvis',(p.z-.777)/.153)
    assign('03 • Cargo shell',legs)
    def crease(j,a,p):
        p.z+=.011*sin(2*a+1.4*j)+.007*cos(a+j*.38)
        return p
    sizes=[(.186,.092),(.204,.095),(.219,.087),(.244,.097),(.26,.096),(.281,.079),(.302,.09),(.33,.086),(.40,.087),(.452,.089),(.47,.09),(.484,.083),(.51,.095),(.55,.098),(.568,.092),(.581,.103),(.62,.098),(.68,.108),(.75,.109),(.783,.114),(.819,.11),(.873,.117),(.93,.108),(.968,.094)]
    rows=[]
    for z,r in sizes:
        x,y,_=A.lerp(K,sat((z-A.z)/.4)) if z<K.z else K.lerp(H,(z-K.z)/.399)
        r*=1-.17*ramp((z-.75)/.12)
        rows.append((z,r,r*1.09,x,y))
    profile(rows,lambda j,i:trim if j<1 else slate if (j in (2,3,4) or 11<=j<=14 and i>=20) else plum,40,.86,.067,crease)
    pipe([(x+s*w,y+.014,z) for z,w,d,x,y in rows[2:-1]],.0034,slate)
    # Gusseted thigh pockets, water-resistant zip, reflective tape.
    transform=tr((s*.269,-.039,.707))@R('Y',-s*14).to_4x4()
    oval((0,0,0),(.03,.085,.093),slate,24,14,k=.37)
    oval((s*.011,0,.059),(.024,.088,.027),plum,24,8,k=.36)
    pipe([(s*.035,-.071,.045),(s*.035,.064,.045)],.003,dark)
    pipe([(s*.035,-.056,-.055),(s*.035,.008,-.055)],.004,lilac)
    pipe([(s*.037,.048,.045),(s*.04,.042,.018)],.003,gold)
assign('03 • Cargo shell','Pelvis')
oval((0,.033,.9),(.187,.112,.119),plum,32,14,k=.78)
def body(p):return blend('Pelvis','Spine',(p.z-.96)/.28)
assign('04 • Glacier anorak',body)
# A dropped hem, diagonal colour breaks and articulated shoulders.
shell=[(.827,.209,.145),(.84,.212,.146),(.85,.211,.143),(.865,.225,.148),(.886,.232,.16),(.916,.224,.162),(.947,.225,.154),(.968,.216,.145),(.987,.223,.153),(1.02,.211,.144),(1.042,.198,.136),(1.08,.2,.139),(1.13,.195,.132),(1.169,.205,.145),(1.18,.206,.144),(1.223,.216,.155),(1.268,.218,.16),(1.28,.218,.158),(1.309,.219,.153),(1.317,.224,.151),(1.357,.225,.142),(1.391,.215,.127),(1.416,.172,.113),(1.437,.112,.095)]
def yoke(j,a,p):
    p.z+=.008*cos(4*a+j*1.7)+(.046*abs(cos(a))-.012 if 12<=j<=20 else -.03*sin(a) if j<7 else 0)
    return p
def panels(j,i):
    if j<2:return plum
    if j<13:return violet
    if j<14:return gold
    if j<18:return lilac
    return snow
profile([(z,w,d,0,.024) for z,w,d in shell],panels,56,.9,.045,yoke)
# Upper body details
pipe([(0,.019-d,z-.009) for z,w,d in shell[10:]]+[(0,-.111,1.477)],.008,plum)
pipe([(0,.012-d,z-.008) for z,w,d in shell[10:]]+[(0,-.119,1.48)],.0026,gold)
oval((0,-.124,1.432),(.009,.006,.022),gold,12,6,k=.53)
oval((0,-.123,1.027),(.173,.029,.075),violet,32,12,k=.38)
pipe([(-.144,-.151,1.056),(0,-.154,1.054),(.144,-.151,1.056)],.0048,plum)
for s in [-1,1]:
    pipe([(s*.127,-.156,1.056),(s*.119,-.159,1.025)],.004,gold)
    pipe([(s*.115,-.147,1.012),(s*.144,-.139,.968)],.004,lilac)
badge(.102,-.125,1.293,.03,snow,-1)
badge(0,.181,1.078,.075,snow)
for x in [-.067,.067]:pipe([(x,.18,1.015),(x*.46,.18,1.015)],.0025,gold)
assign('05 • Hood / snood','Spine')
oval((0,.127,1.345),(.17,.084,.109),snow,38,18,k=.79)
pipe([(.177*cos(a),.128+.102*sin(a),1.40-.08*sin(a)) for a in phi(48)+[2*pi]],.016,lilac,12)
profile([(1.39,.129,.119),(1.414,.14,.134),(1.439,.13,.12),(1.459,.134,.124),(1.47,.131,.118)],snow,40,.9,.06)
profile([(1.397,.083,.086),(1.49,.091,.089),(1.522,.087,.084)],plum)
# Finish both drawcords before the arm loop switches to wrist-local coordinates.
for s in [-1,1]:
    pipe([(s*.072,-.102,1.438),(s*.079,-.124,1.355),(s*.081,-.14,1.334)],.003,plum)
    oval((s*.081,-.14,1.333),(.005,.006,.011),gold)
for s in [-1,1]:
    side='L' if s>0 else 'R'
    S=V((s*.198,.005,1.345));E=V((s*.339,-.004,1.105));W=V((s*.43,-.069,.873))
    shoulders[s]=S;elbows[s]=E
    up='arm.'+side;low='wrist.'+side
    def sleeve(p):
        return blend(low,up,(p.z-1.03)/.16) if p.z<1.29 else blend(up,'Spine',(.239-abs(p.x))/.107)
    assign('06 • Articulated sleeves',sleeve)
    rows=[]
    for z,w in [(.846,.067),(.863,.066),(.896,.069),(.91,.085),(.93,.091),(.953,.08),(.972,.086),(1.024,.091),(1.04,.088),(1.076,.098),(1.10,.092),(1.131,.095),(1.145,.087),(1.17,.091),(1.225,.091),(1.235,.091),(1.29,.099),(1.338,.106),(1.369,.097),(1.393,.076),(1.409,.043),(1.412,.014)]:
        x,y,_=W.lerp(E,(z-W.z)/.232) if z<E.z else E.lerp(S,min(1.11,(z-E.z)/.24))
        rows.append((z,w,w*1.01,x,y))
    profile(rows,lambda j,i:plum if j<=1 else snow if j<7 or j>=15 else gold if j==14 else violet if j<11 else lilac,28,.94,.069,crease)
    transform=tr((s*.349,-.03,1.061))@R('Y',-s*22).to_4x4()
    if s>0:
        oval((.095,0,.101),(.014,.058,.076),plum,20,12,k=.35)
        pipe([(.11,-.032,.05),(.11,-.032,.15)],.0035,gold)
        oval((.113,-.032,.143),(.006,.007,.016),gold)
    assign('07 • Mittens',low)
    transform=tr(W)@R('Y',-s*19).to_4x4()@R('X',-15).to_4x4()
    oval((0,0,-.076),(.044,.058,.092),dark,24,14,k=.73)
    oval((s*.023,0,-.082),(.026,.055,.066),plum,20,12,k=.72)
    oval((-s*.018,-.052,-.063),(.026,.028,.056),dark,16,10,R('X',-26))
    ring(-.02,.052,.062,0,.009,trim)
    oval((s*.053,-.01,-.019),(.008,.021,.012),gold,k=.59)
    pipe([(s*.05,-.035,-.09),(s*.05,.029,-.09)],.003,lilac)

assign('08 • Mei / face','Head')
profile([(1.477,.017,.026,0,-.047),(1.484,.034,.046,0,-.036),(1.499,.052,.066,0,-.021),(1.52,.067,.083,0,-.009),(1.54,.075,.091,0,-.003),(1.565,.081,.095),(1.59,.085,.097),(1.624,.084,.099),(1.666,.062,.081),(1.692,.032,.041)],skin,56,.92)
oval((0,-.094,1.553),(.012,.015,.027),skin,24,14,R('X',-15))
oval((0,-.102,1.541),(.013,.009,.008),skin)
for s in [-1,1]:
    # eyelash, iris, brow, lips and side tendrils
    rot=R('Z',s*22)
    oval((s*.033,-.09,1.57),(.019,.006,.008),snow,20,12,rot)
    oval((s*.032,-.095,1.57),(.007,.003,.008),plum,16,10,rot)
    oval((s*.031,-.098,1.574),(.002,.001,.002),helmet,10,6)
    pipe([(s*.015,-.097,1.57),(s*.03,-.098,1.578),(s*.046,-.091,1.577),(s*.055,-.084,1.574)],[.001,.002,.002,.0006],dark)
    pipe([(s*.015,-.099,1.591),(s*.038,-.093,1.597),(s*.054,-.08,1.594)],[.002,.003,.001],locks)
    pipe([(0,-.094,1.517),(.007*s,-.094,1.519),(.021*s,-.088,1.517)],[.002,.003,.0007],lip)
    pipe([(0,-.094,1.513),(.009*s,-.092,1.513),(.021*s,-.088,1.517)],[.003,.003,.0005],lip)
    pipe([(.078*s,-.049,1.597),(.074*s,-.059,1.55),(.068*s,-.06,1.512),(.071*s,-.055,1.477)],[.012,.008,.004,.0004],hair)
oval((0,.038,1.591),(.095,.086,.101),hair,34,18)
assign('09 • Vent helmet','Head')
profile([(1.551,.105,.124,0,.012),(1.573,.113,.134,0,.014),(1.624,.117,.136,0,.008),(1.656,.116,.133),(1.692,.107,.123),(1.72,.086,.102),(1.738,.061,.076),(1.748,.032,.043),(1.751,.009,.012)],helmet,48,.94,shape=lambda j,a,p:p+V((0,0,max(0,-sin(a))*.089*max(0,1-j/2))))
oval((0,-.111,1.639),(.084,.047,.011),helmet,30,8)
for s in [-1,1]:
    oval((s*.09,.002,1.549),(.023,.063,.061),dark,24,14,k=.74)
    oval((s*.11,.009,1.55),(.008,.036,.041),trim)
    pipe([(s*.098,.012,1.544),(s*.072,-.021,1.496),(s*.04,-.048,1.478),(0,-.05,1.476)],.008,trim)
    for i in range(2):
        oval((s*(.038+.033*i),-.013,1.743-.0115*i),(.006,.036,.005),trim,20,8,R('Y',s*(15+i*13))@R('Z',s*16),.61)
    for j in range(3):
        oval((s*.048,.107,1.689-j*.013),(.023,.009,.004),trim,16,8,R('Z',-s*27))
assign('10 • Aurora goggles','Head')
mirror=[fabric('Ice lens '+str(i),h,.15,.44) for i,h in enumerate(['371839','974455','ff9661','ffdb9c','bc84db','7c5ebd','3a2c69','221b4e'])]
def lens(border):
    rows=[]
    for n in range(19):
        row=[];v=n/18
        for i in range(57):
            u=(i/28-1)
            a=1.19*u*(1-.055*abs(2*v-1)**5)
            x=(.116+border)*sin(a)
            y=-(.151-border*.9)*cos(a)-.007*(1-(2*v-1)**2)
            cut=.027*exp(-abs(u/.17)**2.4)
            z=lerp(1.545+cut-border,1.634+border,v)-.011*u*u
            row.append((x,y,z))
        rows.append(row+[(x,y+.008,z) for x,y,z in row[::-1]])
    return rows
loft(lens(.007),dark)
loft(lens(0),lambda j,i:mirror[min(7,max(0,int(j*.455+.85*cos(i*.144))))] if i<56 else violet)
profile([(1.558,.119,.141,0,.012),(1.566,.12,.142,0,.012),(1.606,.121,.143,0,.012),(1.612,.119,.141,0,.012)],lambda j,i:gold if j==0 else plum,52,shape=lambda j,a,p:V((p.x,max(-.043,p.y),p.z)),cap=False)
oval((0,.154,1.587),(.025,.006,.036),trim,k=.45)
for s in [-1,1]:
    oval((s*.112,-.036,1.589),(.014,.033,.025),violet,k=.51)
    oval((s*.125,-.038,1.589),(.003,.012,.012),gold,12,6)
    side='L' if s>0 else 'R'
    def braid(p):return blend('Head','Braid.'+side,(1.562-p.z)/.084)
    assign('11 • Twin braids',braid)
    def strand(t):
        return V((s*(.073+.086*sin(3*t)),.064+.193*(1-exp(-6*t)),1.545-.434*t))
    for j in range(3):
        pp=[];rr=[]
        for i in range(65):
            t=i/64;a=t*43+j*2*pi/3
            pp.append(strand(t)+V((.011*cos(a),.008*sin(2*a),.006*sin(a)))*(1-.45*t))
            rr.append(.014-.008*t)
        pipe(pp,rr,locks if j==1 else hair,8)
    oval(strand(.97),(.017,.016,.016),gold)
    pipe([strand(.99),strand(1.055),strand(1.13)],[.011,.015,.001],hair,12)

arm=bpy.data.armatures.new('Alpine skeleton')
rig=bpy.data.objects.new('Mei • Alpine',arm)
scene.collection.objects.link(rig)
rig.select_set(True);C.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,start,end,parent=None):
    b=arm.edit_bones.new(name);b.head=start;b.tail=end
    if parent:b.parent=arm.edit_bones[parent]
P=V((0,.032,.925));N=V((0,0,1.451))
bone(board,(0,0,0),(.34,0,0))
bone('Pelvis',P,P+V((0,0,.126)),board)
bone('Spine',P,N,'Pelvis')
bone('Head',N,(0,0,1.694),'Spine')
for s,d in [(1,'.L'),(-1,'.R')]:
    bone('quad'+d,hips[s],knees[s],'Pelvis')
    bone('shin'+d,knees[s],ankles[s],'quad'+d)
    bone('arm'+d,shoulders[s],elbows[s],'Spine')
    bone('wrist'+d,elbows[s],(.431*s,-.069,.873),'arm'+d)
    bone('Braid'+d,(s*.074,.064,1.55),(s*.12,.262,1.125),'Head')
bpy.ops.object.mode_set(mode='OBJECT')
arm.display_type='STICK'
for name,(verts,faces,colors,weights) in parts.items():
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    me.update()
    ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob)
    palette=list(dict.fromkeys(colors))
    for a in palette:me.materials.append(a)
    me.polygons.foreach_set('material_index',[palette.index(c) for c in colors])
    me.polygons.foreach_set('use_smooth',[len(f)==4 for f in faces])
    groups={}
    for i,w in enumerate(weights):
        for boneID,weight in (w if isinstance(w,dict) else {w:1}).items():
            if weight<=0:continue
            if boneID not in groups:groups[boneID]=ob.vertex_groups.new(name=boneID)
            groups[boneID].add([i],weight,'REPLACE')
    ob.modifiers.new('Deform','ARMATURE').object=rig
    ob.parent=rig
    ob.select_set(True)
print('Mesh',len(parts),sum(len(v[0]) for v in parts.values()),flush=True)

def swing(start,end,a,b):
    return tr(a)@(end-start).rotation_difference(b-a).to_matrix().to_4x4()@tr(-start)
def action_frame(style,t):
    phase=t*2*pi
    q=sin(phase);drive=cos(phase)
    edge,skid,press,spin,air,tuck,coil,reach,tip=0,0,0,0,0,0,0,0,0
    bend=.105
    if style=='Carve':
        edge=48*q;bend=.09+.105*q*q;reach=q*q
    elif style=='Edge':
        edge=21*q;bend=.068+.035*q*q
    elif style=='Short':
        edge=17*q;skid=-32*q;bend=.11+.067*q*q;coil=-skid*.72
    elif style=='Butter':
        press=sin(phase)**3
        spin=180*ramp((t-.151)/.204)+180*ramp((t-.643)/.203)
        tip=press*13
        bend=.137+.08*abs(press)
        coil=27*sin(phase*2);reach=.8*abs(q)
    elif style in ['Ollie','Spin360']:
        def bump(x,w):return max(0,1-((t-x)/w)**2)**2
        kick=bump(.294,.1)
        u=sat((t-.30)/.364)
        air=4*u*(1-u)*(.455 if style=='Spin360' else .332)
        tuck=bump(.49,.17)
        press=-kick*.81;tip=press*13+5*bump(.616,.1)
        bend=.097+.16*bump(.211,.118)+.135*tuck+.148*bump(.691,.094)
        reach=1.0*tuck+.35*kick
        if style=='Spin360':
            spin=360*ramp((t-.283)/.391)
            coil=-25*bump(.204,.132)+39*bump(.329,.109)-22*bump(.61,.084)
    # Place a supporting running edge on the reference plane. Spin about the pressed end.
    pitch=R('Y',tip)
    roll=R('X',edge)
    plan=R('Z',skid+spin)
    orient=plan@roll@pitch
    pivot=V((.46*press,0,0))
    shift=pivot-plan@pivot
    height=max(-(orient@V((x,s*sidecut(x),rocker(x)))).z for x in [-.7,-.65,-.59,-.52,-.4,0,.4,.52,.59,.65,.7] for s in (-1,1))
    root=tr(shift+V((0,0,air+height)))@orient.to_4x4()
    # Solve the legs in board space before applying board roll.
    heel=max(0,-edge)/48;toe=max(0,edge)/48
    target=P+V((.245*press+.023,.034+.067*heel+.03*tuck-.064*toe,-bend-.036*heel))
    hipRot=R('Z',9+coil*.29)@R('X',-edge*.19)@R('Y',-tip*.66)
    pelvis=tr(target)@hipRot.to_4x4()@tr(-P)
    trunk=R('X',11+35*bend+7*heel-edge*.55)@R('Y',-tip*.95+3-5*press)@R('Z',21+coil+4*toe)
    torso=tr(target)@trunk.to_4x4()@tr(-P)
    look=R('X',-edge*.82+5)@R('Y',-tip+4)@R('Z',69+coil*.85)
    head=tr(torso@N)@look.to_4x4()@tr(-N)
    bones={board:root,'Pelvis':root@pelvis,'Spine':root@torso,'Head':root@head}
    for s,d in [(1,'.L'),(-1,'.R')]:
        A,H,K=ankles[s],hips[s],knees[s]
        h=pelvis@H
        v=A-h;l=v.length;v.normalize()
        m=(l*l+(H-K).length_squared-(K-A).length_squared)/(2*l)
        pole=V((.38*s+.14,-1,0))
        k=h+m*v+sqrt(max(.00001,(H-K).length_squared-m*m))*(pole-v*pole.dot(v)).normalized()
        bones['quad'+d]=root@swing(H,K,h,k)
        bones['shin'+d]=root@swing(K,A,k,A)
        S,E=shoulders[s],elbows[s]
        e=torso@S
        # Relax elbows; open the downhill arm in a loaded turn.
        lift=reach*(.76 if s>0 else 1.1)
        spread=R('Z',coil+12)@R('X',-edge*.35)
        upper=spread@V((s*(.52+lift),-.31-.18*s-.23*heel,-.92+.52*lift+.12*s*drive))
        fore=spread@V((s*(.3+.86*lift),-.64-.35*heel,-.78+.47*lift-.07*s*drive))
        elbow=e+upper.normalized()*(E-S).length
        bones['arm'+d]=root@swing(S,E,e,elbow)
        bones['wrist'+d]=root@swing(E,V((.43*s,-.069,.873)),elbow,elbow+fore)
        attach=V((s*.074,.064,1.55))
        trail=R('Z',44+coil*.43+6*drive)@R('X',24+edge*.05+tuck*12)
        bones['Braid'+d]=root@tr(head@attach)@trail.to_4x4()@tr(-attach)
    return bones
rig.animation_data_create()
clips={'Carve':96,'Edge':112,'Short':42,'Butter':92,'Ollie':49,'Spin360':53}
for style,n in clips.items():
    act=bpy.data.actions.new(style)
    act.use_fake_user=True;rig.animation_data.action=act
    last={}
    for frame in range(n+1):
        world=action_frame(style,frame/n)
        for b in rig.pose.bones:
            mat=world[b.name]
            if b.parent:mat=world[b.parent.name].inverted()@mat
            basis=b.bone.matrix_local
            b.matrix_basis=basis.inverted()@mat@basis
            q=b.rotation_quaternion.copy()
            if b.name in last and q.dot(last[b.name])<0:q.negate()
            b.rotation_quaternion=q
            last[b.name]=q
            for prop in ('rotation_quaternion','location'):
                b.keyframe_insert(data_path=prop,frame=frame+1,group=b.name)
    print(style,act.frame_range[:],flush=True)
scene.frame_end=96
rig.animation_data.action=bpy.data.actions['Carve']
scene.frame_set(1)
rig['Stance']='Regular, +X nose, -Y toes. Mirror Y for goofy.'
rig['Actions']=' / '.join(clips)
bpy.ops.export_scene.gltf(filepath=os.path.abspath('Mei.glb'),export_format='GLB',export_animation_mode='ACTIONS',export_force_sampling=True,export_extras=True,export_optimize_animation_size=True,export_texcoords=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Mei.blend'),compress=True)
