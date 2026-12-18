from kit import *
import random
from PIL import Image
from geo import *
bark=mat('云杉 · 裂纹树皮','594438',file='bark.jpg',bump=.055)
ice=mat('雾凇 · 迎风霜晶','e7f4ff',rough=.59)
snow=mat('松枝 · 蓬雪','fefeff',rough=.85)
fern=[mat('红松 · 叶阴','0d302b'),mat('鱼鳞云杉 · 蓝绿','1d4942'),mat('针尖 · 青碧','345f50')]
def tree(kind,seed,full=True):
 rng=random.Random(seed)
 f=rng.uniform
 g=Geo()
 def stem(p,q,r,s,m=bark,n=6):
  g.tube(m,p,q,r,s,n)
 def trunk(t):return V((.08*sin(t*8),.12*t*sin(t*11+seed),12*t))
 for i in range(19):
  t=i/19;r=.205*(1-t)**.7+.018
  stem(trunk(t),trunk((i+1)/19),r+(.14 if i==0 else 0),r*.91,bark,14)
 for i in range(11):
  v=unit(i*2.4)
  stem(trunk(.06)+v*.11,v*.46+Z*.08,.13,.107,bark,9)
  stem(v*.46+Z*.08,v*f(.72,1.3)-Z*.06,.107,.014,bark,8)
 if kind==1:
  def branch(p,v,r,lev):
   a=p
   for j in range(3):
    b=a+v*.33+unit(f(0,tau))*v.length*.068+Z*(j-1)*v.length*.04
    stem(a,b,r,r*.76,bark if lev>1 else ice,5)
    stem(a+Z*r*.79,b+Z*r*.7,r*.81+.012,r*.66+.01,ice,5)
    if lev>0:
     ang=atan2(v.y,v.x)+(1 if j%2 else -1)*f(.5,1.46)
     branch(b,(unit(ang)*f(.35,.9)+Z*f(.45,1.12)).normalized()*v.length*f(.37,.68),r*.55,lev-1)
    a=b;r*=.79
  for i in range(28):
   t=.18+.8*i/28
   branch(trunk(t),(unit(i*2.4)*f(.8,1.5)+Z*f(.6,1.38))*((1-t)**.54)*3.15,.078*(1-t)**.6+.01,4 if full else 2)
  return g
 for i in range(101 if full else 65):
  t=.12+.876*i/(101 if full else 65)
  v=unit(i*2.399+f(-.38,.38));u=Z.cross(v)
  l=(1-t)**.72*f(2.12,3.63)*(.79 if t<.21 else 1)
  bend=f(-.32,.06)
  def point(a):return trunk(t)+v*l*a+Z*l*(bend*a+.24*a**4)
  for j in range(4):stem(point(j/4),point((j+1)/4),.048*(1-j/5),.035*(1-j/5),bark,6)
  for j in range(18 if full else 11):
   t0=(j+1)/(19 if full else 12)
   a=point(t0);w=(v*f(.37,.96)+u*((-1)**j)*f(.36,.92)+Z*f(-.48,.24)).normalized()
   size=f(.37,.55)*(1-.66*t0)*l
   b=a+w*size
   stem(a,b,.021,.006,fern[0],5)
   for k in range(9 if full else 4):
    p=a.lerp(b,k/9 if full else k/4)
    side=Z.cross(w).normalized()
    vec=(w*.66+side*f(-.88,.88)+Z*f(-.65,.55))*(size*.39+.063)
    q=p+vec
    m=rng.choice(fern)
    stem(p,q,.049,.009,m,5)
    if full:
     for h0 in range(7):
      e=p.lerp(q,h0/8)
      r=(unit(f(0,tau))*.064+vec*.21+Z*f(-.038,.061))
      g.quad(m,[e-side*.012,e+side*.012,e+r])
    if rng.random()<(.91 if kind==2 else .44):
     off=Z*f(.038,.085)
     stem(p+off*.53,q+off,.059 if kind==2 else .042,.016,rng.choice([ice,snow]),5)
 return g
