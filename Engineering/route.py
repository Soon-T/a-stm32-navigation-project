from design import *
from skimage.graph import MCP_Geometric
N=8
Y,X=np.mgrid[:H*N+1,:W*N+1]/N
tracks=[];vias=[];obs=[]
def block(n,x,y,a,b,l,rad=0):
 sx=slice(max(0,int((x-a/2-1.5)*N)),int((x+a/2+1.5)*N)+1)
 sy=slice(max(0,int((y-b/2-1.5)*N)),int((y+b/2+1.5)*N)+1)
 d=np.hypot(np.maximum(abs(X[sy,sx]-x)-a/2,0),np.maximum(abs(Y[sy,sx]-y)-b/2,0))-rad
 obs.append((n,l,sy,sx,d))
for r,i,n,x,y,a,b,h in pads:block(n,x,y,a,b,2 if h else 0)
ok0=(X>1)&(X<W-1)&(Y>1)&(Y<H-1)&~((abs(X-47)<1.95)&(abs(Y-6)<1.95))&~((abs(X-16)<9.45)&(abs(Y-16)<9.45))
for n,l,sy,sx,d in obs:ok0[sy,sx]&=d>.45
def pos(p):return (0,round(p[4]*N),round(p[3]*N))
def pt(p):return (p[2]/N,p[1]/N)
edges=[]
for n,ps in nets.items():
 if n==G:
  for p in ps:
   if not p[-1]:edges.append((1.3,n,p,None))
  continue
 A=ps[:1];B=ps[1:]
 while B:
  d,a,b=min((math.dist(p[3:5],q[3:5]),p,q) for p in A for q in B)
  edges.append((d,n,a,b));A.append(b);B.remove(b)
# Local VDD_3 bypass loop in addition to the internal planes.
for name,a1,a2 in [(V,('U1',48),('C1',2)),(V,('C1',2),('C19',2)),(G,('C1',1),('C19',1))]:
 edges.append((.25,name,*[next(t for t in pads if t[:2]==key) for key in (a1,a2)]))
offsets=[(0,y,x) for y,x in itertools.product([-1,0,1],repeat=2) if x or y]+[(1,0,0),(-1,0,0)]
bad=(X<.6)|(Y<.6)|(X>W-.6)|(Y>H-.6)|((abs(X-16)<6.46)&(abs(Y-16)<9.45))|((abs(X-47)<.97)&(abs(Y-6)<.97))
for d,n,a,b in sorted(edges,key=lambda z:(.5 if z[1]=="CAP" else .8 if z[1] in ("SDA","SCL") and z[3][0]=="U3" else z[0]) if z[3] else (0 if z[2][:2]==('U3',11) else 1 if z[2][0] in ['U3','U4'] else 4)):
 w=.26 if n==V else .2 if n==G else .32 if n in (P,"V5") else .16
 D=np.full((2,*X.shape),10.)
 for nn,l,sy,sx,dd in obs:
  if nn!=n:
   e=D[:,sy,sx] if l==2 else D[l,sy,sx];np.minimum(e,dd,out=e)
 cost=np.where(D<.165+w/2,-1.,1.)
 cost[:,bad]=-1
 if n not in (G,V,'GPS_TX'):cost[:,(X<31)&(Y<31)]=-1
 cost[1,(X<31)&(Y<31)]=-1
 if n not in (G,V,'CAP','SCL','SDA'): cost[:,(X>42)&(Y<10)]=-1
 ok=ok0&(D.min(axis=0)>.48)
 starts=lambda p:[pos(p)]+([(2,*pos(p)[1:])] if p[-1] else [])
 if b:
  C=np.stack([cost[0],np.where(ok,24.,-1.),cost[1]*1.65])
  ends=starts(b)
 else:
  C=cost[:1]
  _,i,j=pos(a)
  ij=np.argwhere(ok[max(0,i-38):i+39,max(0,j-38):j+39])+[max(0,i-38),max(0,j-38)]
  ends=[(0,y,x) for y,x in ij]+[(0,round(y*N),round(x*N)) for m,x,y in vias if m==n and math.dist((x,y),a[3:5])<4]
 g=MCP_Geometric(C,offsets=offsets)
 dist=g.find_costs(starts(a),ends=ends,find_all_ends=False)[0]
 e=min(ends,key=lambda p:dist[p])
 if not np.isfinite(dist[e]):raise Exception((n,a,b))
 path=g.traceback(e)
 if not b and ok[e[1:]]:path.append((1,*e[1:]))
 for l,group in itertools.groupby(path,key=lambda p:p[0]):
  pp=list(group)
  if l==1:
   assert len(pp)==1
   x,y=pt(pp[0]);vias.append((n,x,y));block(n,x,y,0,0,2,.3)
   ok0 &= (X-x)**2+(Y-y)**2>.85**2
  elif len(pp)>1:
   for p in pp:block(n,*pt(p),0,0,l//2,w/2)
   for _,run in itertools.groupby(zip(pp,pp[1:]),lambda z:tuple(np.subtract(*z))):
    rr=list(run);tracks.append((n,l//2,pt(rr[0][0]),pt(rr[-1][1]),w))
print(len(tracks),len(vias))
json.dump([parts,pads,tracks,vias],open('board.json','w'))

