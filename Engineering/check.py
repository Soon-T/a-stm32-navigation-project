import json,itertools
from shapely.geometry import box,Point,LineString
from collections import defaultdict
parts,pads,tracks,vias=json.load(open('board.json'))
objs=[]
for r,i,n,x,y,a,b,h in pads:objs.append((n or r+str(i),3 if h else 1,box(x-a/2,y-b/2,x+a/2,y+b/2),r+str(i)))
for n,l,a,b,w in tracks:objs.append((n,l+1,LineString([a,b]).buffer(w/2),'line'))
for n,x,y in vias:objs.append((n,3,Point(x,y).buffer(.3),'via'))
def check():
 groups=list(range(len(objs)));mn=10
 for i,(n,l,a,r) in enumerate(objs):
  assert box(.4,.4,53.6,85.6).contains(a)
  for j,(m,k,b,t) in enumerate(objs[:i]):
   if not l&k:continue
   d=a.distance(b)
   if m!=n:
    mn=min(d,mn)
    assert d>=.15-1e-6,(d,n,m,r,t,a.bounds,b.bounds)
   elif d==0:
    gi,gj=groups[i],groups[j]
    groups[:]=[gi if z==gj else z for z in groups]
 for n in ["GND"]:
  from pour import ground
  g=ground()
  idx=[i for i,o in enumerate(objs) if o[1]==3 and o[0]==n and g.contains(o[2].centroid.buffer(.10))]
  assert idx
  tags={groups[i] for i in idx}
  groups[:]=[min(tags) if z in tags else z for z in groups]
 for n in set(x[0] for x in objs):
  assert len(set(groups[i] for i,o in enumerate(objs) if o[0]==n))==1,n
 for n,x,y in vias:
  for _,_,a,r in objs[:len(pads)]:assert a.distance(Point(x,y))>.4
 print('PASS connectivity/edge/spacing; min gap mm',mn)
if __name__=='__main__':check()
