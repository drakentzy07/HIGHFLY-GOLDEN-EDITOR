from pathlib import Path
import json,math,copy,collections,hashlib
p=Path('site'); old=json.loads((p/'master-plan.json').read_text());m=copy.deepcopy(old)
size={v['id']:v['size'] for v in json.loads((p/'native/highfly/regions-p575/asset-audit.json').read_text())['assets']}
recipes={f.stem:json.loads(f.read_text()) for f in (p/'guild').glob('*.json')}
def rounded(R,c):
 out=[]
 for x,z,a in [(R-c,R-c,0),(-R+c,R-c,90),(-R+c,-R+c,180),(R-c,-R+c,270)]:
  arc=[(x+c*math.cos(math.radians(a+j*15)),z+c*math.sin(math.radians(a+j*15))) for j in range(7)]
  if out:
   u=out[-1];v=arc[0];n=max(1,math.ceil(math.dist(u,v)/6));out.extend([(u[0]+(v[0]-u[0])*i/n,u[1]+(v[1]-u[1])*i/n) for i in range(1,n)])
  out.extend(arc)
 u=out[-1];v=out[0];n=max(1,math.ceil(math.dist(u,v)/6));out.extend([(u[0]+(v[0]-u[0])*i/n,u[1]+(v[1]-u[1])*i/n) for i in range(1,n+1)])
 return [[round(x,5),round(z,5)] for x,z in out]
for i,R in [(0,72),(1,145)]:m['roads'][i]['points']=rounded(R,6);m['roads'][i]['curve']=True
m['roads'][38]['points']=[[0,72],[0,64]];m['roads'][39]['points']=[[-72,16],[-65,16]];m['roads'][40]['points']=[[72,16],[65,16]]
def project(x,z,a,b):
 dx,dz=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz)));return a[0]+t*dx,a[1]+t*dz
for f in m['foros']:
 if f['kind']=='mayor':continue
 x,z=f['x'],f['z'];R=f['r'];n=math.sqrt(.5)
 for sx in [-1,1]:
  for sz in [-1,1]:
   m['roads'].append({'points':[[x+sx*n*(R-1),z+sz*n*(R-1)],[x+sx*n*(R+4),z+sz*n*(R+4)]],'width':2.8,'type':'stone','radial':f['kind']})
roads=[(a,b,r['width']) for r in m['roads'] for a,b in zip(r['points'],r['points'][1:]) if math.dist(a,b)>.001];lots=m['lots'];base=[(l['x'],l['z'],l['hx'],l['hz']) for l in lots]
buckets=collections.defaultdict(set)
def cells(x,z,hx,hz):
 for i in range(math.floor((x-hx)/30),math.floor((x+hx)/30)+1):
  for j in range(math.floor((z-hz)/30),math.floor((z+hz)/30)+1):yield i,j
def put(i,b):
 for k in cells(*b):buckets[k].add(i)
def remove(i,b):
 for k in cells(*b):buckets[k].discard(i)
for i,b in enumerate(base):put(i,b)
boxes=base[:]
def nearby(x,z,hx,hz):
 ids=set()
 for k in cells(x,z,hx,hz):ids.update(buckets[k])
 return ids
def overlap(x,z,hx,hz,i,margin=.25):
 for j in nearby(x,z,hx+1,hz+1):
  if j==i:continue
  u,v,a,b=boxes[j]
  if abs(x-u)<hx+a+margin and abs(z-v)<hz+b+margin:return True
 return False
def clearline(a,b,i):
 d=math.dist(a,b);n=max(1,math.ceil(d/.65))
 for t in range(1,n+1):
  x=a[0]+(b[0]-a[0])*t/n;z=a[1]+(b[1]-a[1])*t/n
  for j in nearby(x,z,.65,.65):
   if j==i:continue
   u,v,hx,hz=boxes[j]
   if abs(x-u)<hx+.55 and abs(z-v)<hz+.55:return False
 return True
rb=collections.defaultdict(list)
for a,b,w in roads:
 n=max(1,math.ceil(math.dist(a,b)/1.5))
 for i in range(n+1):
  x=a[0]+(b[0]-a[0])*i/n;z=a[1]+(b[1]-a[1])*i/n;rb[(math.floor(x/30),math.floor(z/30))].append((x,z,w/2+.3))
def clearbox(x,z,hx,hz):
 for k in cells(x,z,hx+8,hz+8):
  for u,v,w in rb[k]:
   if abs(x-u)<hx+w and abs(z-v)<hz+w:return False
 for f in m['foros']:
  if f['kind']=='mayor':continue
  if math.hypot(max(0,abs(x-f['x'])-hx),max(0,abs(z-f['z'])-hz))<f['r']+.8:return False
 return True
def primary(l):
 q=next((q for q in recipes[l['name']]['pieces'] if '/building-' in q['piece']),None)
 return q if q and q['piece'] in size else None
def localentry(l,q):
 k=q.get('scale',1)*l['scale'];theta=q.get('rot',0);dz=size[q['piece']][2]*k/2
 return (q.get('x',0)*l['scale']+math.sin(theta)*dz,q.get('z',0)*l['scale']+math.cos(theta)*dz,theta)
def transform(x,z,rot,dx,dz):return (x+dx*math.cos(rot)+dz*math.sin(rot),z-dx*math.sin(rot)+dz*math.cos(rot))
access_by={tuple(a['lot']):a for a in old['access'] if a.get('lot')};newaccess=[];fixed=0;retained=0;shifted=0;unresolved=[];signs=0
for i,l in enumerate(lots):
 ox,oz,hx,hz=base[i];orig=access_by.get((ox,oz));q=primary(l);oldrot=l['rot'];best=None
 if q and l['sector']!='gremio' and max(abs(ox),abs(oz))<197:
  dx,dz,qr=localentry(l,q);bx,bz=(hz,hx) if abs(math.sin(oldrot))>.7 else (hx,hz)
  coords=[(ox,oz)]+[(round(ox)+a,round(oz)+b) for a,b in [(0,0),(0,2),(0,-2),(2,0),(-2,0),(2,2),(-2,2),(2,-2),(-2,-2),(0,4),(0,-4),(4,0),(-4,0),(4,4),(-4,4),(4,-4),(-4,-4),(0,6),(0,-6),(6,0),(-6,0)]]
  for x,z in coords:
   if math.dist((x,z),(ox,oz))>7:continue
   near=sorted([(math.hypot(x-u,z-v),u,v,w) for a,b,w in roads for u,v in [project(x,z,a,b)]],key=lambda t:t[0])[:12]
   for d,u,v,w in near:
    if d<.1 or d>45:continue
    theta=math.atan2(u-x,v-z);rot=round((theta-qr)/(math.pi/4))*math.pi/4;rot=math.atan2(math.sin(rot),math.cos(rot)) or 0
    co,si=abs(math.cos(rot)),abs(math.sin(rot));a,b=co*bx+si*bz,si*bx+co*bz
    if overlap(x,z,a,b,i) or not clearbox(x,z,a,b):continue
    e=transform(x,z,rot,dx,dz);fx,fz=math.sin(rot+qr),math.cos(rot+qr);ex,ez=u-e[0],v-e[1];along=ex*fx+ez*fz;cross=abs(ex*fz-ez*fx)
    if along<1 or cross>max(2.8,along*.42):continue
    lead=min(along,max(1.8,min(4,along*.5)));corner=(e[0]+fx*lead,e[1]+fz*lead)
    if not clearline(e,corner,i) or not clearline(corner,(u,v),i):continue
    score=math.dist((x,z),(ox,oz))*2.8+math.hypot(ex,ez)*.25+cross*1.8+abs(math.atan2(math.sin(rot-oldrot),math.cos(rot-oldrot)))*.15
    if best is None or score<best[0]:best=(score,x,z,rot,a,b,e,corner,(u,v))
  if best:
   _,x,z,rot,a,b,e,corner,target=best;remove(i,boxes[i]);boxes[i]=(x,z,a,b);put(i,boxes[i]);l.update(x=x,z=z,rot=rot,hx=a,hz=b,entry=list(e));fixed+=1;shifted+=math.dist((x,z),(ox,oz))>.01
   newaccess.append(dict(points=[list(e),list(corner),list(target)],width=1.8,type='soil',owner=l['name'],lotId=l.get('lotId'),lot=[x,z]))
  else:unresolved.append({'name':l['name'],'x':ox,'z':oz});retained+=1
 if not best:
  if orig:newaccess.append(copy.deepcopy(orig))
  if q:l['entry']=list(transform(ox,oz,oldrot,*localentry(l,q)[:2]))
 if l.get('shop') and q:
  l['idealTitle']=l['shop']['name'];l['signHeight']=max(2.6,min(4.3,size[q['piece']][1]*q.get('scale',1)*l['scale']*.42));signs+=1
m['access']=newaccess
m['audit']={'version':'Arvelia Original Symmetry V1','originalLots':len(old['lots']),'lots':len(lots),'frontageAligned':fixed,'positionsAdjusted':shifted,'innerFrontageUnresolved':retained,'unresolvedSamples':unresolved[:15],'curvedRoads':sum(bool(r.get('curve')) for r in m['roads']),'radialSpokes':sum(bool(r.get('radial')) for r in m['roads']),'physicalSigns':signs,'access':len(newaccess),'entryMethod':'Recipe primary model +Z front center; exact visible door position still requires visual review','originalPreserved':True,'originalSHA256':hashlib.sha256((p/'master-plan.json').read_bytes()).hexdigest()}
assert collections.Counter((x['name'],x['sector']) for x in lots)==collections.Counter((x['name'],x['sector']) for x in old['lots'])
assert len(m['access'])==len(old['access']) and m['shops']==old['shops'] and m['gates']==old['gates'] and m['ports']==old['ports'] and m['ships']==old['ships'] and m['foros']==old['foros']
assert fixed>=25
(p/'arvelia-symmetry.json').write_text(json.dumps(m,ensure_ascii=False,separators=(',',':')))
print('R9_PLAN',json.dumps(m['audit'],ensure_ascii=False))
