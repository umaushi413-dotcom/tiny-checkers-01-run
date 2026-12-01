import json,os,urllib.request,urllib.error
U=os.environ["MAKEFUN_ENV_URL"]
def post(p,b):
 q=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except urllib.error.HTTPError as e:return {"status":"error"}
F="abcdefgh"
ST=[];JM=[]
for s in range(32):
 r,f=s>>2,(s&3)*2+(s>>2&1);st=[];jm=[]
 for dr,df in((1,1),(1,-1),(-1,1),(-1,-1)):
  f1,r1,f2,r2=f+df,r+dr,f+2*df,r+2*dr
  a=r1*4+(f1>>1) if 0<=f1<8 and 0<=r1<8 else -1
  st.append(a)
  jm.append((a,r2*4+(f2>>1)) if a>=0 and 0<=f2<8 and 0<=r2<8 else None)
 ST.append(st);JM.append(jm)
def caps(b,s,p,path,out):
 for d in((0,1,2,3) if p%2==0 else (0,1) if p<3 else (2,3)):
  j=JM[s][d]
  if j:
   m,l=j;q=b[m]
   if q and (q-1)//2!=(p-1)//2 and not b[l]:
    nb=b[:];nb[s]=0;nb[m]=0
    if p%2 and l>>2==(7 if p==1 else 0):
     nb[l]=p+1;out.append((nb,path+(l,)))
    else:
     nb[l]=p;k=len(out);caps(nb,l,p,path+(l,),out)
     if len(out)==k:out.append((nb,path+(l,)))
def gen(b,sd):
 out=[]
 for s in range(32):
  p=b[s]
  if p and (p-1)//2==sd:caps(b,s,p,(s,),out)
 if out:return out,1
 for s in range(32):
  p=b[s]
  if p and (p-1)//2==sd:
   for d in((0,1,2,3) if p%2==0 else (0,1) if sd==0 else (2,3)):
    t=ST[s][d]
    if t>=0 and not b[t]:
     nb=b[:];nb[s]=0
     nb[t]=p+1 if p%2 and t>>2==(7 if p==1 else 0) else p
     out.append((nb,(s,t)))
 return out,0
def ev(b):
 v=0
 for s,p in enumerate(b):
  if p:
   r,f=s>>2,(s&3)*2+(s>>2&1)
   a=r if p<3 else 7-r
   c=3-abs(7-2*f)//2
   x=100+7*a+3*c+(8 if a==0 else 0) if p%2 else 180+4*c
   v+=x if p<3 else -x
 return v
N=0;BUD=8000;TT={};TM=0;HH={}
class Cut(Exception):pass
def s(b,sd,d,a,be,nc,ply):
 global N;N+=1
 if N>BUD:raise Cut
 if nc>=40:return 0
 ms,cap=gen(b,sd)
 if not ms:return -100000+ply
 if d<=0 and not cap:
  v=ev(b);return v if sd==0 else -v
 bm=None
 if d>0:
  h=TT.get(bytes(b)+bytes([sd]))
  if h:
   if h[0]>=d:
    if h[2]==0:return h[1]
    if h[2]==1:a=max(a,h[1])
    else:be=min(be,h[1])
    if a>=be:return h[1]
   bm=h[3]
 if bm:ms.sort(key=lambda m:m[1]!=bm)
 elif cap:ms.sort(key=lambda m:-len(m[1]))
 else:ms.sort(key=lambda m:-HH.get((m[1][0],m[1][-1]),0))
 a0=a;best=-9999999;bb=None
 for nb,path in ms:
  v=-s(nb,1-sd,d-1,-be,-a,0 if cap else nc+1,ply+1)
  if v>best:best=v;bb=path
  if v>a:a=v
  if a>=be:
   if not cap:HH[(path[0],path[-1])]=HH.get((path[0],path[-1]),0)+d*d
   break
 if d>0:TT[bytes(b)+bytes([sd])]=(d,best,1 if best>=be else 2 if best<=a0 else 0,bb)
 return best
def name(path):return "".join(F[(x&3)*2+(x>>2&1)]+str((x>>2)+1) for x in path)
def choose(pos,legal):
 f=pos.split();b=[{".":0,"b":1,"B":2,"w":3,"W":4}[c] for c in f[0]]
 sd=0 if f[1]=="b" else 1;nc=int(f[2])
 ms,cap=gen(b,sd)
 if len(ms)==1:return name(ms[0][1])
 global N,BUD,TM;N=0;TM+=1
 if len(TT)>400000:TT.clear()
 pcs=sum(1 for x in b if x)
 base=10000
 if TM>1100:base=6000
 elif TM>800:base=8000
 BUD=base*(3 if pcs<=8 else 2 if pcs<=12 else 1)
 best=ms[0][1]
 try:
  d=1
  while d<24:
   cb=None;cv=-9999999;a=-9999999;sc={}
   for nb,path in ms:
    v=-s(nb,1-sd,d-1,-9999999,-a,0 if cap else nc+1,1)
    sc[path]=v
    if v>cv:cv=v;cb=path
    if v>a:a=v
   best=cb;ms.sort(key=lambda m:-sc[m[1]]);d+=1
 except Cut:pass
 m=name(best)
 return m if m in legal else legal[0]
while True:
 g=post("/game",{})
 if g["status"]!="your_move":break
 while g["status"]=="your_move":
  n=g["game"];lg=g["legal_moves"]
  g=post("/move",{"game":n,"move":choose(g["position"],lg)})
  if g.get("status")=="error":g=post("/move",{"game":n,"move":lg[0]})
