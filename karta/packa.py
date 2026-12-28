# real map -> one small packed file with roads, houses, land and trees around Jakriborg (x east, z south, metres)
import pickle,json,math,zlib,struct,sys,collections
import numpy as np
N,W=pickle.load(open('v.pkl','rb')); REL=pickle.load(open('rel.pkl','rb')); C=json.load(open('../stor/src/city.json'))
LO,LA,KX,KY=13.1355997,55.6748996,62767.,111320.
X=lambda i:((N[i][0]-LO)*KX,(LA-N[i][1])*KY); line=lambda r:[X(i) for i in r if i in N]
def rdp(p,e):
    if len(p)<3: return p
    k=[0]*len(p); k[0]=k[-1]=1; st=[(0,len(p)-1)]
    while st:
        a,b=st.pop(); (ax,az),(bx,bz)=p[a],p[b]; dx,dz=bx-ax,bz-az; L=math.hypot(dx,dz); m=0;j=0
        for i in range(a+1,b):
            q=abs((p[i][0]-ax)*dz-(p[i][1]-az)*dx)/L if L>1e-6 else math.hypot(p[i][0]-ax,p[i][1]-az)
            if q>m: m,j=q,i
        if m>e: k[j]=1; st+=[(a,j),(j,b)]
    return [q for q,o in zip(p,k) if o]
def ring(p,e):
    p=p[:-1] if p[0]==p[-1] or math.dist(p[0],p[-1])<.05 else p
    if len(p)<4: return p
    j=max(range(len(p)),key=lambda i:math.dist(p[0],p[i])); q=p+[p[0]]; return rdp(q[:j+1],e)[:-1]+rdp(q[j:],e)[:-1]
area=lambda p:abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1])))/2
def inside(p,x,z):
    c=False
    for (ax,az),(bx,bz) in zip(p,p[-1:]+p[:-1]):
        if (az>z)!=(bz>z) and x<(bx-ax)*(z-az)/(bz-az)+ax: c=not c
    return c
def rings(ws):              # join pieces of an outline
    ps=[line(w) for w in ws]; ps=[p for p in ps if len(p)>1]; out=[]
    while ps:
        p=ps.pop()
        while math.dist(p[0],p[-1])>.05:
            for i,q in enumerate(ps):
                if math.dist(p[-1],q[0])<.05: p+=ps.pop(i)[1:]; break
                if math.dist(p[-1],q[-1])<.05: p+=ps.pop(i)[::-1][1:]; break
            else: break
        out.append(p)
    return out
def rect(p):                # smallest box round an outline
    best=None
    for a,b in zip(p,p[1:]+p[:1]):
        if math.dist(a,b)<1: continue
        t=math.atan2(b[1]-a[1],b[0]-a[0]); c,s=math.cos(t),math.sin(t); u=[q[0]*c+q[1]*s for q in p]; v=[q[1]*c-q[0]*s for q in p]; l,d=max(u)-min(u),max(v)-min(v)
        if best is None or l*d<best[0]: m,n=(max(u)+min(u))/2,(max(v)+min(v))/2; best=(l*d,m*c-n*s,m*s+n*c,l,d,t)
    if not best: return None
    A,x,z,l,d,t=best
    if d>l: l,d,t=d,l,t+math.pi/2
    return A,x,z,l,d,t%math.pi
town=[(b['x'],b['z'],b['p'],b['l']) for b in C['buildings']]; DK=((13.1933-LO)*KX,(LA-55.7040)*KY); LC=((13.0709-LO)*KX,(LA-55.6745)*KY)
def intown(x,z): return math.hypot(x,z)<460 and (inside(C['zone'],x,z) or inside(C['trench'],x,z) or any(math.hypot(x-a,z-b)<8 or math.hypot(x-a,z-b)<l and inside(p,x,z) for a,b,p,l in town))
SM={'garage','garages','shed','carport','roof','greenhouse','service','farm_auxiliary','hut','construction'}
IND={'industrial','retail','commercial','warehouse','supermarket','sports_hall','sports_centre','manufacture','transportation','train_station','parking','barn'}
src=[(line(r),t) for r,t in W.values() if 'building' in t]+[(p,t) for ws,t in REL.values() if 'building' in t for p in rings([W[w][0] for w,ro in ws if ro!='inner' and w in W])]
R_,P_=[],[]; skip=collections.Counter()
for p,t in src:
    k=t['building']
    if len(p)<4 or k in('no','ruins'): continue
    p=ring(p,.35); A=area(p) if len(p)>2 else 0
    if A<16 or k in('roof','carport','greenhouse') and A<4000 or t.get('location')=='underground': skip[k]+=1; continue
    q=rect(p)
    if not q: continue
    bA,x,z,l,d,a=q
    if d<2.2 or intown(x,z): skip['town' if d>=2.2 else 'thin']+=1; continue
    fill=A/bA; near=math.hypot(x-DK[0],z-DK[1]); hv=t.get('building:levels','')
    try: f=int(float(hv.split(';')[0]))
    except: f=0
    if k in('church','cathedral','chapel') or t.get('amenity')=='place_of_worship' and A>150: kind,f=5,3
    elif k in SM and A<120 or A<34: kind,f=4,1
    elif k in IND or A>2600 and near>700: kind=3; f=f or (3 if A>9000 else 2)
    elif near<750 and A>60: kind=1; f=f or(3 if A>130 else 2)
    elif k in('apartments','dormitory','university','office','school','hospital','civic','public','hotel','college') or A>330: kind=2 if d>9 or k!='apartments' else 1; f=f or(3 if k in('apartments','dormitory','office','university','hospital') else 2)
    elif k in('terrace','semidetached_house'): kind=0; f=f or 2
    else: kind=0; f=f or(2 if 60<A<115 else 1)
    f=min(15,max(1,f)); (R_ if fill>.86 and len(p)<9 or A<70 else P_).append((x,z,l,d,a,f,kind,p))
def onroad(q):
    if math.hypot(q[0],q[1])>560: return False
    p=q[7]; return any(inside(p,ax+(bx-ax)*i/40,az+(bz-az)*i/40) or min(math.hypot(ax+(bx-ax)*i/40-u,az+(bz-az)*i/40-v) for u,v in p)<w/2+.8 for ax,az,bx,bz,w in crs for i in range(41) if math.hypot((ax+bx)/2-q[0],(az+bz)/2-q[1])<math.hypot(ax-bx,az-bz)/2+40)
crs=[(a[0],a[1],b[0],b[1],r['w']) for r in C['roads'] for a,b in zip(r['p'],r['p'][1:])]
n0=len(R_)+len(P_); R_=[q for q in R_ if not onroad(q)]; P_=[q for q in P_ if not onroad(q)]; print('på gatan',n0-len(R_)-len(P_))
print('hus',len(R_),'former',len(P_),sum(len(q[7]) for q in P_),dict(skip))
# roads
CL={'motorway':(0,11),'trunk':(1,10),'primary':(2,9),'secondary':(3,8),'tertiary':(4,7),'motorway_link':(5,6),'trunk_link':(5,6),'primary_link':(5,6),'secondary_link':(5,6),'unclassified':(6,5.5),'residential':(6,5.5),'living_street':(7,5),'pedestrian':(8,5),'service':(9,4)}
def seg(p,q): return [[p[i-1],p[i]] for i in range(1,len(p))]
crs=[(a[0],a[1],b[0],b[1],r['w']) for r in C['roads'] for a,b in zip(r['p'],r['p'][1:])]
def dup(x,z):
    if math.hypot(x,z)>520: return False
    if inside(C['zone'],x,z): return True
    for ax,az,bx,bz,w in crs:
        dx,dz=bx-ax,bz-az; t=max(0,min(1,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz or 1)))
        if math.hypot(x-ax-dx*t,z-az-dz*t)<3.2: return True
    return False
RD=[]; names={'':0}; km=collections.Counter()
for r,t in W.values():
    h=t.get('highway')
    if h not in CL or t.get('area')=='yes' or t.get('tunnel')=='yes': continue
    p=line(r)
    if len(p)<2: continue
    L=sum(math.dist(a,b) for a,b in zip(p,p[1:]))
    if h=='service' and (t.get('service') or L<45): continue
    if min(math.hypot(*q) for q in p)<560:       # near town: cut away what is already there
        s=[p[0]]
        for a,b in zip(p,p[1:]):
            n=max(1,int(math.dist(a,b)/3)); s+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(1,n+1)]
        runs=[];cur=[]
        for q in s:
            if dup(*q):
                if cur: cur.append(q); runs.append(cur); cur=[]
                last=q
            else:
                if not cur and q is not s[0]: cur=[last]
                cur.append(q)
        if cur: runs.append(cur)
        runs=[q for q in runs if sum(math.dist(a,b) for a,b in zip(q,q[1:]))>9]
    else: runs=[p]
    n=names.setdefault(t.get('name','') or (t.get('ref','') if h in('motorway','trunk') else ''),len(names)); c,w=CL[h]
    if t.get('oneway')=='yes' and c in(2,3,4): w=min(w,6.5)
    for q in runs: q=rdp(q,.6); RD.append((c,round(w*2),n,q)); km[h]+=sum(math.dist(a,b) for a,b in zip(q,q[1:]))/1000
print('vägar',len(RD),sum(len(q[3]) for q in RD),{k:round(v) for k,v in km.items()},'namn',len(names))
RL=[rdp(line(r),.5) for r,t in W.values() if t.get('railway')=='rail' and t.get('service') not in('yard','siding','spur')]
# land, biggest first
G={('natural','water'):1,('landuse','forest'):2,('natural','wood'):2,('natural','scrub'):3,('landuse','grass'):4,('leisure','park'):4,('leisure','pitch'):4,('leisure','golf_course'):4,('natural','grassland'):4,('landuse','recreation_ground'):4,('landuse','cemetery'):4,('landuse','allotments'):4,('landuse','meadow'):5,('landuse','farmland'):6,('landuse','residential'):7,('landuse','industrial'):8,('landuse','commercial'):8,('landuse','retail'):8,('amenity','parking'):8,('natural','sand'):9,('natural','beach'):9,('natural','wetland'):3,('leisure','swimming_pool'):0}
def kind(t):
    if t.get('parking') in('underground','multi-storey'): return 0
    return next((G[(k,t[k])] for k in('natural','leisure','landuse','amenity') if (k,t.get(k)) in G),0)
LD=[]
for p,t in [(line(r),t) for r,t in W.values() if len(r)>3 and r[0]==r[-1]]+[(p,t) for ws,t in REL.values() if 'building' not in t for p in rings([W[w][0] for w,ro in ws if ro!='inner' and w in W]) if len(p)>3 and math.dist(p[0],p[-1])<1]:
    k=kind(t)
    if not k: continue
    q=ring(p,2.2 if k!=1 else 1.4); A=area(q) if len(q)>2 else 0
    if A<(300 if k in(1,8) else 900): continue
    if k==7: continue
    LD.append((A,k,q))
# sea: the coast from north to south, closed far out to the west
co=rings([r for r,t in W.values() if t.get('natural')=='coastline']); co=max(co,key=len); print('kust',len(co),co[0],co[-1])
if co[0][1]>co[-1][1]: co=co[::-1]
co=[(co[0][0]-900,-9000)]+rdp(co,1.5)+[(co[-1][0]-500,9000)]; sea=co+[(-9400,9000),(-9400,-9000)]; LD.append((1e9,1,sea))
LD.sort(key=lambda q:-q[0]); print('mark',len(LD),sum(len(q[2]) for q in LD),collections.Counter(q[1] for q in LD))
TR=[X(i) for i in N if N[i][2].get('natural')=='tree']
for r,t in W.values():
    if t.get('natural')=='tree_row':
        for a,b in zip(line(r),line(r)[1:]):
            n=max(1,int(math.dist(a,b)/9)); TR+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
rng=np.random.default_rng(5)
for A,k,q in LD:
    if k in(2,3) and A<4e5:
        x0,z0=min(a[0] for a in q),min(a[1] for a in q); x1,z1=max(a[0] for a in q),max(a[1] for a in q)
        for _ in range(int((x1-x0)*(z1-z0)/(170 if k==2 else 420))):
            x,z=rng.uniform(x0,x1),rng.uniform(z0,z1)
            if inside(q,x,z): TR.append((x,z))
TR=[q for q in TR if not(math.hypot(*q)<330) and abs(q[0])<8000 and abs(q[1])<8000]; print('träd',len(TR))
# ---- pack: 16 bit numbers, neighbours next to each other, differences instead of positions
CH=400; ch=lambda x,z:(math.floor(x/CH),math.floor(z/CH))
def delta(v): v=np.round(np.array(v)).astype(np.int64); return np.diff(v,prepend=0)
S=[]; put=lambda v:S.append(np.array(v).astype('<i2'))
R_.sort(key=lambda b:(ch(b[0],b[1]),round(b[1]/40),b[0])); P_.sort(key=lambda b:ch(b[0],b[1])); TR.sort(key=lambda b:(ch(*b),round(b[1]/40),b[0]))
put(delta([b[0]*4 for b in R_])); put(delta([b[1]*4 for b in R_])); put([round(min(3000,b[2]*10)) for b in R_]); put([round(b[3]*10) for b in R_]); put([round(b[4]/math.pi*512)%512 for b in R_]); put([b[5]+16*b[6] for b in R_])
def poly(L,meta,q=4):       # L: list of point lists
    for m in meta: put(m)
    put([len(p) for p in L]); put(delta([a[0]*q for p in L for a in p])); put(delta([a[1]*q for p in L for a in p]))
poly([b[7] for b in P_],[[b[5]+16*b[6] for b in P_]]); RD.sort(key=lambda r:(-r[0],ch(*r[3][0]))); poly([r[3] for r in RD],[[r[0] for r in RD],[r[1] for r in RD],[r[2] for r in RD]]); poly(RL,[]); 
LD=[(A,k,[(max(-8190,min(8190,a)),max(-8190,min(8190,b))) for a,b in q]) for A,k,q in LD]; poly([l[2] for l in LD],[[l[1] for l in LD]],2)
put(delta([t[0]*2 for t in TR])); put(delta([t[1]*2 for t in TR]))
place={n[2]['name']:[round(v) for v in ((n[0]-LO)*KX,(LA-n[1])*KY)] for n in N.values() if n[2].get('place') in('town','city','village')}
def at(name): 
    r=next(r for r,t in W.values() if t.get('name')==name); p=line(r); return rect(p)[1:]
head=json.dumps({'n':[len(s) for s in S],'names':[k for k in names],'place':place,'dom':[round(v,2) for v in at('Lunds domkyrka')],'nova':[round(v,2) for v in at('Nova Lund')]},ensure_ascii=False,separators=(',',':')).encode()
raw=np.concatenate(S).view('u1').reshape(-1,2); body=raw[:,0].tobytes()+raw[:,1].tobytes(); out=zlib.compress(struct.pack('<I',len(head))+head+body,9)
open('../stor/src/land.bin','wb').write(out); print('fil',len(out)//1000,'kB', json.loads(head)['place'],json.loads(head)['dom'],json.loads(head)['nova'])
