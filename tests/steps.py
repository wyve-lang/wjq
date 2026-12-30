"""python3 tests/steps.py ./wjq SEED N: arithmetic of some steps over arrays of numbers and other things, beside jq"""
import subprocess,random,sys,concurrent.futures as cf
W,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(seed)
C=["0","1","2","3","-1","0.5","7","1000003","1e300","null","\"a\"","1.0"]
def e(d):
    k=r.randrange(8) if d else r.randrange(2)
    if k==0: return "."
    if k==1: return r.choice(C) if r.random()<.5 else "."
    if k==2: return f"(-{e(d-1)})"
    if k==3: return f"({e(d-1)}|{e(d-1)})"
    return f"({e(d-1)} {r.choice(['+','-','*','/','%','<','<=','==','!=','>','>='])} {e(d-1)})"
def f():
    x=e(r.randrange(1,5))
    return r.choice([f"map({x})",f"[.[]|{x}]",f"def g(h):map(h+1|h);g({x})",f"def g(h):def k(q):[.[]|q|h];k(h);g({x})",f"[range(70)|{x}]",f"3 as $y|map({x}|.+$y)",f"group_by({x})",f"sort_by({x})",f"[.[]|{x}]|reverse,sort",f"min_by({x})",f"unique_by({x})"])
def arr():
    n=r.choice([0,1,5,63,64,65,130]); return "["+",".join(str(r.choice([r.randrange(-50,50),r.randrange(-50,50),r.random()*9 if r.random()<.2 else r.randrange(5)])) if r.random()<.995 else r.choice(["null","\"s\"","1.50","[1]","{}"]) for _ in range(n))+"]"
cs=[(f(),"\n".join(arr() for _ in range(4))) for _ in range(N)]
def one(c):
    g=lambda p:(lambda x:(x.returncode,x.stdout,len(x.stderr.splitlines())))(subprocess.run([p,"-c",c[0]],input=c[1].encode(),capture_output=True)); return g("jq"),g(W)
bad=er=0
with cf.ThreadPoolExecutor(6) as p:
    for c,(j,w) in zip(cs,p.map(one,cs)):
        er+=j[0]!=0
        if j!=w:
            bad+=1
            if bad<6: print(c[0],j[0],w[0],[(x[:100],y[:100]) for x,y in zip(j[1].split(b"\n"),w[1].split(b"\n")) if x!=y][:1],j[2],w[2])
print(N-bad,"of",N,"the same,",er,"with an error")
