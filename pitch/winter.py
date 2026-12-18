from geo import *
sys.path.insert(0,'../assets/deps')
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline
np.random.seed(66)
u,v=350,580
def xy(a,b):return (np.array([a-u,v-b])*S).round(2)
def smooth(points):
 a=np.array(points)
 t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 return np.array([nd.gaussian_filter1d(np.interp(np.linspace(0,t[-1],round(t[-1]/4)+1),t,v),2,mode="nearest") for v in a.T]).T
L=3600;W=7200
def uv(a):return ((a*[1,-1]+L)*.5).round().astype('i')
def stamp(im,a,r,fill=255):
 pts=[tuple(q) for q in uv(np.array(a))]
 d=ImageDraw.Draw(im)
 d.line(pts,fill,width=round(r),joint='curve')
 for x,y in pts[::4]:d.ellipse((x-r*.5,y-r*.5,x+r*.5,y+r*.5),fill)
def mask():return Image.new("L",(L,L))
z=elev()
ax=np.arange(-L,L+1,8)
xx,yy=np.meshgrid(ax,ax[::-1])
Z=nd.map_coordinates(z,[(v+512-yy/S)/2-.5,(u+1792+xx/S)/2-.5],order=3)
def h(x,y):return sample(Z,(x+L)/8,(L-y)/8)
ski,cut,base,road,water=map(lambda _:mask(),range(5))
routes=[];lifts=[]
for row in Path('trails.txt').read_text().splitlines():
 name,l,d,w,g,*pts=row.split()
 path=smooth([xy(*map(float,p.split(','))) for p in pts])
 stamp(ski,path,int(w)/2)
 routes.append(dict(name=name,length=int(l),drop=int(d),width=int(w),grade=int(g),points=path.round(2).tolist()))
for row in Path('lifts.txt').read_text().splitlines():
 name,l,d,t,*pts=row.split()
 line=[xy(*map(float,p.split(','))) for p in pts]
 stamp(cut,line,11)
 lifts.append(dict(name=name,length=int(l),drop=int(d),chair=int(t),points=np.array(line).tolist()))
 for x,y in line:
  weight=np.clip((42-np.hypot(xx-x,yy-y))/24,0,1)
  Z+=weight*(h(x,y)-Z)
  stamp(ski,[[x,y],[x+1,y]],32)
def patch(im,coords):
 ImageDraw.Draw(im).polygon([tuple(uv(xy(x,y))) for x,y in coords],255)
patch(base,[(291,535),(330,500),(373,526),(365,578),(349,603),(323,588),(305,562)])
patch(base,[(140,440),(177,425),(260,451),(287,507),(287,555),(230,499),(158,480)])
patch(base,[(252,421),(306,469),(335,508),(312,516),(248,444)])
patch(water,[(139,416),(185,374),(234,420),(220,428),(175,426)])
patch(water,[(405,473),(426,464),(453,462),(446,475),(418,493)])
patch(water,[(296,524),(316,516),(320,523),(306,532)])
for pts,w in [([(32,240),(132,369),(226,406),(270,448),(305,497),(323,529),(348,538)],19), ([(108,416),(169,435),(224,455),(251,488),(278,502),(313,537),(337,558)],10), ([(174,450),(189,480),(219,489),(262,512),(279,537),(294,544),(323,531)],8)]:
 stamp(road,smooth([xy(*p) for p in pts]),w/2)
def platform(a,b,width,dep,slope=0):
 x,y=xy(a,b);z=h(x,y)
 k=np.clip((1.35-np.maximum(abs(xx-x)/width,abs(yy-y)/dep))/.44,0,1)
 Z[:]+=k*(z+(x-xx)*slope-Z)
for par in [(339,551,130,116),(345,574,100,65),(277,539,60,60),(171,448,103,56),(221,469,90,53),(295,488,76,74),(186,402,266,122),(428,476,97,64)]:platform(*par)
def noise(n):
 a=Image.fromarray(np.random.randn(n,n).astype('f'))
 return np.asarray(a.resize((L,L),Image.Resampling.BICUBIC))
weight=np.clip((1.22-np.maximum(abs(xx)/144,abs(yy-110)/119))/.26,0,1)
Z+=weight*(532.76-Z)
from scipy.spatial import cKDTree
for ri in [10,12,0,1,26,21,2,39,24,25,27,22]:
 r=routes[ri]
 line=np.asarray(r["points"])
 left,bottom=np.maximum(0,((line.min(0)+L-100)/8).astype(int))
 right,top=np.minimum(901,((line.max(0)+L+100)/8).astype(int))
 sl=np.s_[901-top:901-bottom,left:right]
 d,ind=cKDTree(line).query(np.stack([xx[sl],yy[sl]],2))
 profile=nd.gaussian_filter1d(h(*line.T),2.1)
 profile=np.minimum.accumulate(profile)
 f=np.clip((r['width']*.77+9-d)/(.32*r['width']+9),0,1)
 f=f*f*(3-2*f)
 Z[sl]+=nd.gaussian_filter(np.clip(profile[ind]-Z[sl],-7,7)*.70*f,1.06)
def filt(a,r=1.35):
 return np.asarray(a.filter(ImageFilter.GaussianBlur(r)),dtype='f')/255.
snow=np.maximum(filt(ski),filt(base))
clear=np.maximum.reduce([snow,filt(cut),filt(water),filt(road)])
cloud=noise(42)*9+noise(158)*6+noise(520)*7+noise(1230)*12+noise(L)*12
height=np.asarray(Image.fromarray(Z).resize((L,L)),dtype='f')
rim=np.clip((height-820)/430+noise(35)*.1,0,1)
forest=85+cloud+rim*47
Image.fromarray((clear*255).astype('uint8')).resize((1800,1800)).save('assets/clear.png')
img=np.zeros((L,L,3),'uint8')
for i in range(3):
 a=forest+[0,11,19][i]
 a+=(np.array([246,250,253])[i]+cloud*.14-a)*snow
 a+=(np.array([177,199,216])[i]-a)*.68*filt(cut)*(1-snow)
 a+=(np.array([87,101,115])[i]+cloud*.6-a)*filt(road,.65)
 a+=(np.array([154,189,204])[i]+cloud*.45-a)*filt(water)
 img[:,:,i]=np.clip(a,10,255)
Image.fromarray(img).save('assets/winter.jpg',quality=94)
np.save('assets/terrain.npy',Z)
np.save('assets/far.npy',load('d',3487,1497,4,4))
def xyz(p):
 x,y=np.array(p).T
 return np.c_[x,y,h(x,y)].round(2)
for r in routes:
 a=xyz(r['points'])
 r['model']=round(np.linalg.norm(np.diff(a,axis=0),axis=1).sum())
 r['modelDrop']=round(float(a[0,2]-a[-1,2]))
 r['points']=a.tolist()
 print(r['name'],r['model'],r['modelDrop'],int(np.diff(a[:,2]).clip(0).sum()))
Path('assets/map.json').write_text(json.dumps(dict(trails=routes,lifts=lifts),ensure_ascii=False))
a,b=np.random.uniform(-3490,3490,(2,185000))
ii,jj=uv(np.array([a,b]).T).T
k=(nd.maximum_filter(clear,size=5)[jj,ii]<.25)
a,b=a[k],b[k]
z=h(a,b)
rime=np.clip((z-770)/420,.04,.96)
kind=np.where(np.random.rand(len(z))<rime,2,np.random.randint(0,2,len(z)))
trees=np.c_[a,b,z-.55,np.random.uniform(9,19,len(z)),kind,np.random.uniform(0,6.28,len(z))]
rows=[]
for point in [(228,472),(198,452),(179,459),(249,480),(275,471),(270,488),(294,501),(294,525),(320,514),(350,507),(367,547),(205,431),(263,517),(308,559),(245,489),(222,453),(171,437)]:
 x0,y0=xy(*point)
 for i in range(45):
  x,y=np.random.normal([x0,y0],[31,21])
  rows.append([x,y,h(x,y)-.5,np.random.uniform(6,14),np.random.choice([0,0,1,2]),np.random.rand()*6])
rows=np.array(rows)
ii,jj=uv(rows[:,:2]).T
trees=np.vstack([trees,rows[(np.maximum(filt(ski),filt(cut))[jj,ii]<.1)]])
np.save('assets/forest.npy',trees.astype('f'))
print('forest',len(z))
