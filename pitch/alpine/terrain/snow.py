import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

def ramp(x):
    u=np.clip(x,0,1)
    return u*u*(3-2*u)

def kind(r):
    if r['name']=='蘑菇道':return 'mogul'
    if r['name'] in {'H11','H12','D4','D5昆仑大道','林海雪原'}:return 'powder'
    if r['name'] in {'D15逍遥大道','D13闪电道','H18南楼大道','H16慕雪道','星光大道','初级练习区'}:return 'easy'
    return 'groom'

def bumps(s,x,half):
    # Uneven fall-line pitch, staggered rows and longer uphill ramps.
    rng=np.random.default_rng(371)
    out=np.zeros_like(x)
    count=0
    centres=[]
    pos=42.;row=0
    while pos<s[-1]-61:
        row+=1
        pos+=rng.uniform(3.36,4.18)
        i,j=np.searchsorted(s,[pos-6,pos+6])
        S=s[i:j,None]-pos
        X=x[i:j]
        k=np.searchsorted(s,pos)
        size=half[k]
        for lane in range(-5,6):
            mid=(lane+.5*(row%2))*3.48+.26*np.sin(pos*.175)+rng.uniform(-.27,.27)
            if abs(mid)>size-3.3:continue
            shift=rng.uniform(-.29,.29)
            A=rng.uniform(.60,.94)*(.82+.16*np.sin(.044*pos))
            along=S-shift+.14*(X-mid)*np.sin(row*.58+lane)
            across=X-mid+.17*np.tanh(along*1.3)
            a=along/np.where(along>0,rng.uniform(.78,1.04),rng.uniform(1.17,1.49))
            b=across/rng.uniform(.92,1.21)
            mound=np.exp(-.5*(a*a+b*b))
            scoop=np.exp(-.5*((along-1.46)**2/.47+(across-.34)**2/.86))
            out[i:j]+=A*(1.27*mound-.31*scoop)
            count+=1
            centres.append((pos+shift,mid))
    fade=ramp((s-39)/14)*ramp((s[-1]-s-53)/18)
    field=ramp((half[:,None]-np.abs(x)-1.8)/2.25)*fade[:,None]
    return field*(out-.115),count,centres

def grid(r,j):
    from layout import CubicSpline, PchipInterpolator, gaussian_filter1d
    typ=kind(r)
    mode={'mogul':(.205,.22),'powder':(.9,1.1),'groom':(1.93,2.25),'easy':(1.77,1.95)}
    ds,du=mode[typ]
    a=np.array(r['points'])
    t=np.r_[0,np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1).cumsum()]
    keep=np.r_[True,np.diff(t)>.005]
    t=t[keep];a=a[keep]
    s=np.linspace(0,t[-1],math.ceil(t[-1]/ds)+1)
    p=CubicSpline(t,a[:,:2],bc_type="natural")(s)
    profile=PchipInterpolator(t,a[:,2])(s)+.078+j*.0009
    tangent=np.gradient(p,axis=0)
    yaw=np.unwrap(np.arctan2(tangent[:,1],tangent[:,0]))
    d=np.c_[-np.sin(yaw),np.cos(yaw)]
    # Narrow tight bends in advance to keep the inside edge from folding.
    maxwidth=.49*r['width']
    curvature=np.abs(np.gradient(yaw,s))
    half=np.minimum(maxwidth,.76/np.maximum(.0001,curvature))
    # Test each offset rail against both tangent frames, including tight switchbacks.
    dp=np.diff(p,axis=0)
    for idx,edge in [(slice(1,None),d[:-1]),(slice(None,-1),d[1:])]:
        speed=np.abs(dp[:,0]*edge[:,1]-dp[:,1]*edge[:,0])
        half[idx]=np.minimum(half[idx],.82*speed/np.maximum(np.abs(np.sin(np.diff(yaw))),1.e-6))
    for k in range(1,len(half)):half[k]=min(half[k],half[k-1]+ds*.47)
    for k in range(len(half)-2,-1,-1):half[k]=min(half[k],half[k+1]+ds*.47)
    half=np.minimum(half,gaussian_filter1d(half,max(1,4/ds)))
    u=np.linspace(-1,1,2*math.ceil(maxwidth/du)+1)
    x=half[:,None]*u
    T=s[:,None]
    seed=j*2.4
    phase=seed+.31*T+.82*np.sin(x*.64+T*.18)
    grain=.48*np.sin(phase+x*1.27)+.28*np.sin(.83*T-.49*x+seed)+.24*np.sin(x*.67+T*.24)
    fall=.55*np.sin(.24*T+seed)+.33*np.sin(T*.59+seed*.4)+.12*np.cos(.36*T-.87*x)
    relief=(grain*.46+fall*.54)*dict(mogul=.05,powder=.235,groom=.079,easy=.042)[typ]
    if typ=='powder':
        relief+=.072*np.sin(1.22*x+T*.43)*np.cos(T*.92-x*.24)
    if typ=='mogul':
        m,count,centres=bumps(s,x,half)
        relief+=m
        r['moguls']=count
        r['mogulCentres']=np.round(centres,2).tolist()
    edge=np.abs(u)[None,:]
    relief*=1-ramp((edge-.82)/.18)
    relief+=ramp((edge-.74)/.26)*(.108+.052*np.sin(T*.47+seed)+.025*np.cos(T*1.03))
    relief*=ramp(T/12)*ramp((s[-1]-T)/12)
    xy=p[:,None,:]+d[:,None,:]*x[:,:,None]
    xyz=np.dstack((xy,profile[:,None]+relief))
    return xyz,s,u,relief,half

def textures():
    rng=np.random.default_rng(8205)
    for typ in ['groom','mogul','powder']:
        n=1024
        y,x=np.indices((n,n))
        grain=rng.normal(0,3,(n,n))
        for m,k in [(32,3),(130,1.9),(440,1.4)]:
            grain+=np.array(Image.fromarray(rng.standard_normal((m,m)).astype('f')).resize((n,n),Image.Resampling.BICUBIC))*k
        if typ=='groom':
            grain+=5.8*np.cos(x*math.tau/8)+2*np.cos(x*math.tau/4)
        for i in range(5 if typ=='groom' else 11):
            r=rng.uniform(0,n)
            phase=rng.uniform(0,math.tau)
            trace=(x-r-46*np.sin(y*math.tau/n+phase)+n/2)%n-n/2
            grain+=4*np.exp(-((trace-3.6)/1.7)**2)-9*np.exp(-(trace/2.3)**2)
        rgb=np.clip(np.array([225,235,244])+grain[:,:,None],0,255)
        Image.fromarray(rgb.astype('uint8')).save('assets/'+typ+'.jpg',quality=96)
