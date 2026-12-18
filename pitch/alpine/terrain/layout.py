from geo import *
sys.path.insert(0,'../../../assets/deps')
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
def chain(a): return np.r_[0,np.linalg.norm(np.diff(a,axis=0),axis=1).cumsum()]
def init():
 data=json.load(open('../assets/analysis.json'))
 runs=data['trails']
 m=next(r for r in runs if r['name']=='蘑菇道')
 # The marked run has no surveyed line. Connect two existing endpoints in the scene.
 a,b=np.array(runs[28]['points'][9]),np.array(runs[27]['points'][83])
 cp=np.array([a[:2],[-1058,-855],[-973,-873],[-903,-845],[-948,-802],[-999,-774],[-945,-749],b[:2]])
 ct=chain(cp)
 dense=CubicSpline(ct,cp,bc_type='natural')(np.linspace(0,ct[-1],2501))
 s=chain(dense)
 t=np.linspace(0,s[-1],int(s[-1]/2)+1)
 p=np.stack([np.interp(t,s,k) for k in dense.T],1)
 raw=np.load('../../assets/terrain.npy')
 z=sample(raw,450+p[:,0]/8,450-p[:,1]/8)
 f=t/t[-1]
 ref=gaussian_filter1d(z,10)
 ref+=(a[2]-ref[0])*(1-f)+(b[2]-ref[-1])*f
 # Distribute the drop through the straights. Avoid a reversal near the ridge.
 slope=np.clip(-np.gradient(ref,t),.108,.365)
 drop=np.r_[0,np.cumsum(.5*(slope[1:]+slope[:-1])*np.diff(t))]
 h=a[2]+(b[2]-a[2])*drop/drop[-1]
 xyz=np.c_[p,h];arc=chain(xyz)
 start=np.clip(t-50,0,t[-1]-100)
 g=np.interp(start,t,h)-np.interp(start+100,t,h)
 m.update(points=xyz.round(4).tolist(),s=t.round(4).tolist(),arc=arc.round(4).tolist(),model=round(arc[-1]),modelDrop=round(h[0]-h[-1]),pitch=g.round(2).tolist(),peak=int(start[g.argmax()]),peakGrade=round(max(g),2),compare=[],source='Illustrative mogul course, not measured')
 print('Base length, drop, maximum rise, discrepancy to terrain',m['model'],m['modelDrop'],np.diff(h).max(),np.abs(z-h).max())
 Path('assets/analysis.json').write_text(json.dumps(data,ensure_ascii=False))
 for r in runs:
  if r is m:continue
  d=cKDTree(np.array(r['points'])[:,:2]).query(p)[0]
  q=t[d<r['width']/2+21]
  if len(q):print(r['name'],q.min(),q.max(),d.min())
if __name__=='__main__':init()
