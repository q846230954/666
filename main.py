# v3
import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
ST=[[] for _ in range(32)];JP=[[] for _ in range(32)]
for i in range(32):
 r=i//4;f=(i%4)*2+(r&1)
 for dr in (1,-1):
  for df in (1,-1):
   nr,nf=r+dr,f+df
   if 0<=nr<8 and 0<=nf<8:
    j=nr*4+nf//2;ST[i].append((j,dr))
    lr,lf=r+2*dr,f+2*df
    if 0<=lr<8 and 0<=lf<8:JP[i].append((j,lr*4+lf//2))
EM=[0]*32;EK=[0]*32
for i in range(32):
 r=i//4;f=(i%4)*2+(r&1)
 adv=r*r
 EM[i]=100+adv+(6 if r==0 else 0)+(3-abs(f-3.5))*2
 EK[i]=235+(3-abs(r-3.5))*4+(3-abs(f-3.5))*4
N=[0];LIM=25000;TT={}
def ev(b):
 s=0;nm=0;nk=0
 for i,p in enumerate(b):
  if p==1:s+=EM[i];nm+=1
  elif p==2:s+=EK[i];nk+=1
  elif p==3:s-=EM[31-i];nm-=1
  elif p==4:s-=EK[31-i];nk-=1
 if nm+2*nk>0:s+=4
 return s
def _cap(b,i,p,side,path,taken,caps):
 anyc=False
 for mid,land in JP[i]:
  dr=land//4-i//4
  if p==1 and dr<0:continue
  if p==3 and dr>0:continue
  q=b[mid]
  if q==0 or (q in (1,2))==(side==1) or mid in taken or b[land]:continue
  anyc=True
  b[mid]=0;b[i]=0;b[land]=p;taken.append(mid)
  if (p==1 and land//4==7) or (p==3 and land//4==0):caps.append((path+[land],list(taken)))
  else:_cap(b,land,p,side,path+[land],taken,caps)
  taken.pop();b[mid]=q;b[i]=p;b[land]=0
 if not anyc and len(path)>1:caps.append((tuple(path),list(taken)))
def gen(b,side):
 caps=[]
 for i,p in enumerate(b):
  if p==0:continue
  if side==1 and p not in (1,2):continue
  if side==3 and p not in (3,4):continue
  _cap(b,i,p,side,[i],[],caps)
 if caps:return caps
 out=[]
 for i,p in enumerate(b):
  if p==0:continue
  if side==1 and p not in (1,2):continue
  if side==3 and p not in (3,4):continue
  for j,dr in ST[i]:
   if b[j]:continue
   if p==1 and dr<0:continue
   if p==3 and dr>0:continue
   out.append(((i,j),[]))
 return out
def mv(b,path,caps):
 nb=bytearray(b);p=nb[path[0]];nb[path[0]]=0
 for m in caps:nb[m]=0
 q=path[-1]
 if p==1 and q//4==7:p=2
 if p==3 and q//4==0:p=4
 nb[q]=p
 return nb
def sr(b,side,depth,alpha,beta,ply):
 N[0]+=1
 if N[0]>LIM:raise TimeoutError
 key=(bytes(b),side,depth)
 e=TT.get(key)
 if e is not None:
  v,f=e
  if f==0 or (f==1 and v>=beta) or (f==2 and v<=alpha):return v
  if f==1:alpha=max(alpha,v)
  else:beta=min(beta,v)
  if alpha>=beta:return v
 ms=gen(b,side)
 if not ms:return -100000+ply
 if depth<=0:
  if ms[0][1]:
   best=-10**9
   for path,caps in ms:
    v=-sr(mv(b,path,caps),3 if side==1 else 1,0,-beta,-alpha,ply+1)
    if v>best:best=v
    if best>alpha:alpha=best
    if alpha>=beta:break
   TT[key]=(best,0);return best
  v=ev(b) if side==1 else -ev(b)
  TT[key]=(v,0);return v
 ao=alpha
 def ordkey(mc):
  caps=mc[1]
  return -sum(b[m]*10+1 for m in caps)
 ms.sort(key=ordkey)
 best=-10**9
 for path,caps in ms:
  v=-sr(mv(b,path,caps),3 if side==1 else 1,depth-1,-beta,-alpha,ply+1)
  if v>best:best=v
  if best>alpha:alpha=best
  if alpha>=beta:break
 TT[key]=(best,1 if best>=beta else 2 if best<=ao else 0);return best
def _sp(m):return [m[i:i+2] for i in range(0,len(m),2)]
def _sq(s):return (int(s[1])-1)*4+(ord(s[0])-97)//2
def _cp(path):
 c=[]
 for a,b in zip(path,path[1:]):
  if abs(b//4-a//4)==2:
   ar,af=a//4,(a%4)*2+(a//4&1);br,bf=b//4,(b%4)*2+(b//4&1)
   c.append(((ar+br)//2)*4+((af+bf)//2)//2)
 return c
def post(path,body):
 req=urllib.request.Request(U+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(req) as r:return json.load(r)
def root(pos,side,legal):
 b=bytearray(32)
 for i,ch in enumerate(pos.split()[0]):b[i]={'b':1,'B':2,'w':3,'W':4}.get(ch,0)
 best=legal[0];N[0]=0;TT.clear()
 for d in range(1,13):
  try:
   sc=[]
   for m in legal:
    path=tuple(_sq(s) for s in _sp(m))
    v=-sr(mv(b,path,_cp(path)),3 if side==1 else 1,d-1,-10**9,10**9,1)
    sc.append((v,m))
   sc.sort(key=lambda x:-x[0]);best=sc[0][1]
  except TimeoutError:break
 return best
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  m=root(g["position"],1 if g["colour"]=="black" else 3,g["legal_moves"])
  g=post("/move",{"game":g["game"],"move":m})
