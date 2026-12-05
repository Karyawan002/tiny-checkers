import json,os,urllib.request as U
E=os.environ["MAKEFUN_ENV_URL"]
ST=[];PM=[];PK=[];ADV=(0,3,7,13,21,33,52,0)
for i in range(32):
 r,c=i//4,(i%4)*2+(i//4)%2;ctr=6-abs(2*c-7)//2
 ST.append([(d,(r+dr)*4+(c+dc)//2) for d,(dr,dc) in
  enumerate(((1,-1),(1,1),(-1,-1),(-1,1))) if 0<=r+dr<8 and 0<=c+dc<8])
 PM.append(100+ADV[r]+ctr+(7 if r==0 else 0)-(4 if c in(0,7) else 0))
 PK.append(295+2*ctr+(4 if 2<=r<=5 else 0))
MIR=[(7-i//4)*4+i%4 for i in range(32)]
LAND=[[-1]*4 for _ in range(32)];NM=[0]*32;FM=[[0]*32,[0]*32]
for i in range(32):
 for d,t in ST[i]:
  NM[i]|=1<<t;FM[d//2][i]|=1<<t
  for d2,u in ST[t]:
   if d2==d:LAND[i][d]=u
TT={};H={}
class Stop(Exception):pass
def moves(B,W,K,side):
 out=[]
 def jumps(s,b,w,k,path,gain):
  ext=False;king=k>>s&1;occ=b|w;foe=w if side==0 else b
  for d,t in ST[s]:
   if not king and d//2!=side:continue
   if not foe>>t&1:continue
   land=LAND[s][d]
   if land<0 or occ>>land&1:continue
   ext=True;nb,nw,nk=b,w,k&~(1<<s)&~(1<<t)
   if side==0:nb=nb&~(1<<s)|1<<land;nw&=~(1<<t)
   else:nw=nw&~(1<<s)|1<<land;nb&=~(1<<t)
   if king:nk|=1<<land
   val=295 if k>>t&1 else 100
   if not king and land//4==(7 if side==0 else 0):
    out.append((path+(land,),nb,nw,nk,gain+val))
   else:jumps(land,nb,nw,nk,path+(land,),gain+val)
  if not ext and len(path)>1:out.append((path,b,w,k,gain))
 m=(B,W)[side]
 while m:
  s=(m&-m).bit_length()-1;m&=m-1;jumps(s,B,W,K,(s,),0)
 if out:return out,True
 occ=B|W;m=(B,W)[side]
 while m:
  s=(m&-m).bit_length()-1;m&=m-1;king=K>>s&1
  for d,t in ST[s]:
   if not king and d//2!=side:continue
   if occ>>t&1:continue
   nb,nw,nk=B,W,K&~(1<<s)
   if side==0:nb=nb&~(1<<s)|1<<t
   else:nw=nw&~(1<<s)|1<<t
   if king or t//4==(7 if side==0 else 0):nk|=1<<t
   out.append(((s,t),nb,nw,nk,0))
 return out,False
def ev(B,W,K,side):
 s=4;occ=B|W
 for bits,sign,mir,sd in((B,1,0,0),(W,-1,1,1)):
  m=bits
  while m:
   i=(m&-m).bit_length()-1;m&=m-1;king=K>>i&1;j=MIR[i] if mir else i
   s+=sign*((PK[j] if king else PM[j])+2*((NM[i] if king else FM[sd][i])&~occ).bit_count())
 return s if side==0 else -s
def search(B,W,K,side,depth,alpha,beta,ply,nocap):
 global N;N+=1
 if N>BG:raise Stop
 if nocap>=40:return 0
 mv,cap=moves(B,W,K,side)
 if not mv:return -100000+ply
 if depth<=0 and not cap:return ev(B,W,K,side)
 key=(B,W,K,side);ent=TT.get(key);bm=None
 if ent:
  bm=ent[3]
  if ent[0]>=depth and ply:
   _,flag,val,_=ent
   if flag==0:return val
   if flag==1:alpha=max(alpha,val)
   else:beta=min(beta,val)
   if alpha>=beta:return val
 mv.sort(key=lambda x:-(x[4]*8+H.get((side,x[0]),0)+(99999 if x[0]==bm else 0)))
 best=-10**9;bestm=None;a0=alpha
 for n,(path,nb,nw,nk,gain) in enumerate(mv):
  nd=depth-1 if depth>0 else 0
  if depth>=3 and n>=4 and not cap:nd-=1
  v=-search(nb,nw,nk,1-side,nd,-beta,-alpha,ply+1,0 if cap else nocap+1)
  if v>best:best,bestm=v,path
  if v>alpha:alpha=v
  if alpha>=beta:
   H[side,path]=H.get((side,path),0)+depth*depth;break
 flag=0 if a0<best<beta else 1 if best>=beta else 2
 TT[key]=(depth,flag,best,bestm)
 return best
def choose(pos):
 global N,BG
 board,turn,nc=pos.split();B=W=K=0
 for i,ch in enumerate(board):
  if ch in"bB":B|=1<<i
  if ch in"wW":W|=1<<i
  if ch in"BW":K|=1<<i
 side=turn=="w";mv,cap=moves(B,W,K,side)
 if len(mv)>1:
  pc=(B|W).bit_count();BG=4500*(3 if pc<=8 else 2 if pc<=12 else 1)
  od=mv
  for depth in range(2,22):
   N=0;sc=[]
   try:
    alpha=-10**9
    for p,nb,nw,nk,gain in od:
     v=-search(nb,nw,nk,1-side,depth-1,-10**9,-alpha,1,0 if cap else int(nc)+1)
     sc.append((v,p,nb,nw,nk,gain));alpha=max(alpha,v)
   except Stop:break
   sc.sort(key=lambda x:-x[0]);od=[x[1:] for x in sc]
 path=od[0][0] if len(mv)>1 else mv[0][0]
 return "".join("abcdefgh"[(s%4)*2+(s//4)%2]+str(s//4+1) for s in path)
def post(p,b):
 q=U.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 with U.urlopen(q) as r:return json.load(r)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 TT.clear();H.clear()
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"])})
