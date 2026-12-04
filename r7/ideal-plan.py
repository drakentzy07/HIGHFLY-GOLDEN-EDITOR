from pathlib import Path
import json,math,copy
p=Path('site')
old=json.loads((p/'master-plan.json').read_text())
a={v['id']:v['size'] for v in json.loads((p/'native/highfly/regions-p575/asset-audit.json').read_text())['assets'] if 'size' in v}
recipes={f.stem:json.loads(f.read_text()) for f in (p/'guild').glob('*.json')}
m=copy.deepcopy(old)
m.update(lots=[],roads=[],access=[],markets=[],shops=[],foros=[],audit={},stats={},omitted=[])
def road(points,width=7,kind='stone',curve=False):
 m['roads'].append(dict(points=points,width=width,type=kind,curve=curve))
def rounded(r,c):
 pts=[]
 for cx,cz,ang in [(r-c,r-c,0),(-r+c,r-c,90),(-r+c,-r+c,180),(r-c,-r+c,270)]:
  for j in range(9):
   t=math.radians(ang+j*90/8);pts.append([round(cx+c*math.cos(t),6),round(cz+c*math.sin(t),6)])
 pts.append(pts[0][:])
 return pts
# The existing 420 m defended town remains on the same terrain and shoreline.
road(rounded(76,20),9,curve=True);road(rounded(151,23),7,curve=True)
for pts in [[[0,-76],[0,-250]],[[0,64],[0,250]],[[-65,16],[-76,16],[-110,0],[-250,0]],[[65,16],[76,16],[110,0],[250,0]]]:road(pts,12)
for sx in [-1,1]:
 for sz in [-1,1]:
  road([[sx*76,sz*44],[sx*110,sz*44],[sx*151,sz*44]],5)
  road([[sx*44,sz*76],[sx*44,sz*110],[sx*44,sz*151]],5)
# Real curved cross-corner connectors from the plazas to diagonal streets.
for sx in [-1,1]:
 for sz in [-1,1]:
  road([[sx*76,sz*57],[sx*89,sz*74],[sx*106,sz*89],[sx*125,sz*101]],4.5,curve=True)
def add(name,x,z,scale,front,sector,title=None,shop=None,anchor=None,lotid=None):
 assert name in recipes,name
 q=next((q for q in recipes[name]['pieces'] if 'building-' in q['piece']),None)
 if q:
  size=a.get(q['piece'],[8,8,8]); k=q.get('scale',1)*scale
  # Front +Z of the primary KayKit building, transformed with its recipe pivot.
  dx=q.get('x',0)*scale;dz=q.get('z',0)*scale+size[2]*k/2
  hx=size[0]*k/2+abs(dx)+3;hz=size[2]*k/2+abs(q.get('z',0)*scale)+3
 else:
  dx,dz=0,3.3*scale;hx=hz=4.4*scale
 rot=math.atan2(front[0],front[1]);co,si=math.cos(rot),math.sin(rot)
 e=[x+dx*co+dz*si,z-dx*si+dz*co]
 l=dict(name=name,x=x,z=z,scale=scale,rot=rot,hx=abs(co)*hx+abs(si)*hz,hz=abs(si)*hx+abs(co)*hz,sector=sector,lotId=lotid or f'ideal-{len(m["lots"])+1}',idealTitle=title or '',entry=e,front=list(front))
 if title:l['role']=title
 if shop:
  l['shop']=dict(id=l['lotId'],role=shop,name=title,priceMultiplier=1,affinity=0);m['shops'].append(l['shop'])
 m['lots'].append(l)
 if anchor:
  m['access'].append(dict(points=[e,list(anchor)],width=1.8 if sector=='viviendas' else 3,type='soil' if sector not in ['gremio','religion','civico'] else 'stone',lotId=l['lotId'],lot=[x,z],owner=name))
 return l
add('castle',0,-40,6,(0,1),'gremio','Gremio Fénix',lotid='gremio')
add('chapel',112,-112,4.5,(0,1),'religion','Templo de la Llama',anchor=(112,-76),lotid='templo')
add('smithy',-108,-24,4.0,(1,0),'forja','Herrería de Khan','Herrería',(-76,-24))
add('barracks',109,24,4.0,(-1,0),'civico','Ayuntamiento de Arvelia',anchor=(76,24))
add('tavern',-108,24,3.8,(1,0),'comercio','Taberna del Cuervo','Taberna',(-76,24))
add('townhouse-shop',-108,63,3.5,(0,-1),'comercio','Posada del Alba','Posada',(-108,44))
# Four district squares, each with a fountain, radial white paving and grouped thematic stalls.
for sx,sz,kind,title in [(-1,-1,'forja','Mercado del Yunque'),(1,-1,'arcano','Mercado de los Arcanos'),(-1,1,'artesanos','Mercado del Roble'),(1,1,'comercio','Mercado Mayor del Alba')]:
 x,z=sx*125,sz*125
 # keep cathedral's large reserved site distinct from arcane fountain
 if kind=='arcano':x,z=125,-54
 if kind=='forja':x,z=-125,-112
 if kind=='artesanos':x,z=-125,112
 if kind=='comercio':x,z=125,112
 m['foros'].append(dict(x=x,z=z,r=9,kind=kind))
 m['markets'].append(dict(x=x,z=z,r=9,kind=kind,name=title,region=kind,products=[]))
 for k in [-1,1]:
  add('market-stalls',x+k*15,z,2.2,(-k,0),kind,anchor=(x+k*9,z))
 for dx,dz in [(1,1),(-1,1),(1,-1),(-1,-1)]:
  road([[x+dx*6.5,z+dz*6.5],[x+dx*12,z+dz*12]],3.2)
# Place shops along road-facing parcels, with a short straight door approach.
for name,x,z,front,title,role,sector,anchor in [
 ('smithy',-109,-64,(0,1),'Armería Escudo Carmesí','Armería','forja',(-109,-44)),
 ('smithy-yard',-55,-108,(0,1),'Fundición de Doran','Fundición','forja',(-55,-76)),
 ('townhouse-shop',-23,-112,(0,1),'Carpintería Roble Antiguo','Carpintería','artesanos',(-23,-76)),
 ('townhouse-shop',25,-112,(0,1),'Alquimia Elixir Lunar','Alquimia','arcano',(25,-76)),
 ('townhouse-shop',56,-108,(0,1),'Encantamientos de Luthiel','Encantamiento','arcano',(56,-76)),
 ('townhouse-shop',-55,108,(0,-1),'Joyería Estrella del Alba','Joyería','artesanos',(-55,76)),
 ('townhouse-shop',-23,110,(0,-1),'Sastrería Hilo de Seda','Sastrería','artesanos',(-23,76)),
 ('townhouse-shop',23,110,(0,-1),'Panadería Trigo Dorado','Panadería','comercio',(23,76)),
 ('townhouse-shop',56,108,(0,-1),'Cocina de Mira','Cocina','comercio',(56,76)),
 ('market',110,64,(0,-1),'Almacén del Viajero','Tienda general','comercio',(110,44)),
 ('townhouse-shop',-66,126,(0,1),'Peletería Colmillo Gris','Peletería','artesanos',(-66,151))]:
  add(name,x,z,3.0,front,sector,title,role,anchor)
# Symmetric residential belt with every front facing the nearest white ring.
for sign in [-1,1]:
 for t in [-112,-82,-52,-22,22,52,82,112]:
  for axis in [0,1]:
   x,z=(t,sign*177) if axis==0 else (sign*177,t)
   front=(0,-sign) if axis==0 else (-sign,0)
   anchor=(t,sign*151) if axis==0 else (sign*151,t)
   add(['house','house-porch','cottage'][abs(t)//30%3],x,z,2.7,front,'viviendas',anchor=anchor)
# Reuse existing native satellite sites and their validated terrain placements, at lower density.
outer={'granjas':12,'ganaderia':6,'aserraderos':12,'mineria':12,'puerto':10}
for sector,count in outer.items():
 candidates=[l for l in old['lots'] if l['sector']==sector and max(abs(l['x']),abs(l['z']))>=238]
 candidates.sort(key=lambda l: (0 if l['name'] in ['windmill','mine','lumber','lighthouse','farmstead','warehouse','field','dock-boats'] else 1,abs(l['x'])+abs(l['z'])))
 for l in candidates[:count]:
  v=copy.deepcopy(l);v['lotId']='exterior-'+str(len(m['lots'])+1);m['lots'].append(v)
  access=next((r for r in old['access'] if r.get('lot')==[l['x'],l['z']]),None)
  if access:m['access'].append(copy.deepcopy(access))
for r in old['roads']:
 if all(max(abs(x),abs(z))>=238 for x,z in r['points']):m['roads'].append(copy.deepcopy(r))
m['ships']=old['ships'][::3];m['ports']=old['ports'][::2]
m['foros'].append(dict(x=0,z=18,r=34,kind='mayor'))
m['audit']={'version':'Arvelia Ideal V1','lots':len(m['lots']),'access':len(m['access']),'gates':4,'curvedRoads':sum(bool(r.get('curve')) for r in m['roads']),'entryMethod':'primary KayKit recipe +Z and model audit bounds; visual door audit pending','cathedral':'reserved temple parcel; exact GLB local import','originalPreserved':True}
assert len(m['lots'])<150
assert len(m['gates'])==4 and m['audit']['curvedRoads']>=6
(p/'arvelia-ideal.json').write_text(json.dumps(m,ensure_ascii=False,separators=(',',':')))
print('IDEAL_PLAN',json.dumps(m['audit']))
