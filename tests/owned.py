"""owned.py PROGRAM [seed [how many]]: filters that change objects over and over while older states are still held, made at random, against the jq that is installed"""
import subprocess,random,sys,os
from concurrent.futures import ThreadPoolExecutor
W=sys.argv[1]; R=random.Random(int(sys.argv[2]) if len(sys.argv)>2 else 1); N=int(sys.argv[3]) if len(sys.argv)>3 else 700
K=["a","b","c","n","o"]; k=lambda:R.choice(K)
def num(d,vs):
    r=R.random()
    if r<.35: return str(R.randint(0,9))
    if r<.7: return f"(.{k()}|numbers // 1)"
    if vs and r<.8: return f"({R.choice(vs)}|.n? // 2)"
    return f"({num(d,vs)}{R.choice('+-*')}{num(d,vs)})"
def val(d,vs):
    r=R.random()
    if r<.4: return num(d,vs)
    if r<.55: return f"[.{k()},{num(d,vs)}]"
    if r<.7: return "{"+f"{k()}:.{k()},{k()}:{num(d,vs)}"+"}"
    if vs and r<.85: return R.choice(vs)
    if r<.92: return "."+k()
    return R.choice([".","[.]","{o:.}","null"])
def upd(d,vs):
    r=R.random()
    if r<.45: return f".{k()} = {val(d,vs)}"
    if r<.65: return f".n += {num(d,vs)}"
    if r<.75: return f".{k()} |= {R.choice(['.','[.]','(numbers//0)+1','{a:.}','(objects//{})|.a=1|.b=2'])}"
    if r<.82: return f".{k()}.{k()}? = {num(d,vs)}"
    if r<.87: return f".{k()} //= {num(d,vs)}"
    if r<.92: return f"del(.{k()})"
    if r<.96: return f".{k()} += null"
    return ". + {"+f"{k()}:{num(d,vs)}"+"}"
def f(d,vs,fs):
    if d<=0: return upd(d,vs) if R.random()<.8 else R.choice([".",*[x for x in fs]])
    r=R.random(); g=lambda v=vs:f(d-1,v,fs)
    if r<.36: return f"({g()} | {g()})"
    if r<.50:
        v=f"$v{len(vs)}"; return f"({R.choice(['.','.'+k(),'(.a,.b)','{o:.}','[.]','.n',upd(d,vs)])} as {v} | {g(vs+[v])} | .o = {R.choice([v,'0',v+'|.n?'])})" if R.random()<.7 else f"(. as {v} | {g(vs+[v])} | [., {v}] | {{a:.[0],b:.[1],n:1}})"
    if r<.60: return f"(if {R.choice(['.a','.n==1','(.a,.b)','(.n|numbers//0) > 2'])} then {g()} else {g()} end)"
    if r<.70: return f"(reduce {R.choice(['range(3)','.[]?','(.a,.b)','[1,2][]'])} as $x ({R.choice(['.','{n:0}','{}',upd(d,vs)])}; {g(vs+['$x'])}))"
    if r<.75: return f"(({g()}), ({g()}))"
    if r<.79: return f"({g()} // {g()})"
    if r<.83: return f"(try {g()} catch {{n:2}})"
    if r<.87: return f"([limit(2; {g()}, {g()})] | {{a:.[0],b:.[1],n:3}})"
    if r<.91: return f"({{n:0,o:.}} | until(.n >= 3; {g()} | .n = ((.n|numbers//0)|floor) + 1 | if .n > 9 then .n = 9 else . end | .c = 1))" if d<3 else g()
    if r<.95: return f"(last(foreach range(3) as $x (.; {g()}; [., $x])) | {{a:.[0],n:1}})"
    return f"([.,.] | map({g()}) | {{a:.[0],b:.[1],n:1}})"
def prog():
    fs=[]; out=""
    if R.random()<.5: out+=f"def g(h): {f(1,[],['h'])}; "; fs+=[f"g({f(0,[],[])})" for _ in range(2)]
    if R.random()<.3: out+=f"def r0: {f(1,[],fs)}; "; fs+=["r0"]
    return out+"(objects//{n:0}) | . as $first | "+f(R.randint(1,4),[],fs)+" | [., $first]"
I='{"a":1,"b":{"a":2,"n":5},"n":1}\n{"a":null,"b":[1],"c":3,"n":4,"o":{"n":7,"a":1}}\n{}\n'+'{"a":1,"b":2,"c":3,"n":1,"o":1,"p":1,"q":1,"r":1,"s":1,"t":1}\n'
def one(p):
    out=[]
    for x in ("jq",W):
        try: q=subprocess.run([x,"-c",p],input=I.encode(),capture_output=True,timeout=10,preexec_fn=lambda:__import__("resource").setrlimit(__import__("resource").RLIMIT_CPU,(5,5))); out.append((q.returncode,q.stdout,len(q.stderr)>0))
        except subprocess.TimeoutExpired: out.append(("slow",b"",False))
    return p,out
P=[prog() for _ in range(N)]
with ThreadPoolExecutor(6) as e: res=list(e.map(one,P))
stopped=lambda x: x[0]=="slow" or x[0]<0      # it goes on without end, or needs too much memory
bad=[(p,o) for p,o in res if o[0]!=o[1] and not (stopped(o[0]) and stopped(o[1]))]; ran=sum(o[0][0]==0 for _,o in res)
for p,(j,w) in sorted(bad,key=lambda x:len(x[0]))[:int(os.environ.get("SHOW","4"))]:
    a,b=j[1].split(b"\n"),w[1].split(b"\n"); i=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),0); print("--",p,"\n  jq ",j[0],a[i][:200],"\n  wjq",w[0],b[i][:200])
print(len(res)-len(bad),"of",len(res),"the same,",ran,"without an error")
