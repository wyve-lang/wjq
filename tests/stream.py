"""python3 tests/stream.py ./wjq SEED N: `.[] | f` over arrays, whole, broken and long, beside jq"""
import sys,random,json,subprocess,concurrent.futures as cf
W,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(seed)
F=['.id','select(.id>3)|.a','select(.id>3)','{id,a}','[.a,.b]','.a,.b','.id+1','.a|length','select(.a=="x")','.b//"none"','if .id>2 then .a else .b end','.id|tostring','(.a|.b?)','-.id','select(.id>2 and .b)','{(.a):1}','.a.b','[.id,.id]|add','.id as $x|$x+1','.missing','range(.id)','.a[]?','.id,error','1','empty','.','.id/0']
def val(d=0):
    k=r.randrange(9 if d<2 else 6)
    return [None,True,r.randrange(9),"x",'q"é\n',r.random()*5][k] if k<6 else [val(d+1) for _ in range(r.randrange(3))] if k==6 else {r.choice("ab"):val(d+1)} if k==7 else {}
def elem():
    if r.random()<.12: return val()
    o={}
    for k in r.sample(["id","a","b","zz","c"],r.randrange(6)): o[k]=r.randrange(9) if k=="id" and r.random()<.9 else val()
    return o
def case(_):
    n=r.choice([0,1,3,8,8,8,3000 if r.random()<.15 else 5]); L=[elem() for _ in range(n)]
    s=json.dumps(L,ensure_ascii=r.random()<.5,separators=(",",":") if r.random()<.5 else (", ",": "),indent=1 if r.random()<.15 else None)
    if r.random()<.25 and s: i=r.randrange(len(s)); s=s[:i]+r.choice(["","}","]",",",'"',"x"])+s[i+1:]
    s=s+r.choice(["","\n"," 7\n",'\n[{"id":4,"a":"x"}]']); f=".[] | "+r.choice(F); return r.choice([["-c"],["-c"],["-r"],[],["-c","-S"],["-e"],["-j"],["-c","-a"]])+[f],s
cs=[case(i) for i in range(N)]
def one(c):
    a,s=c; g=lambda p:(lambda x:(x.returncode,x.stdout,len(x.stderr.splitlines())))(subprocess.run([p,*a],input=s.encode(),capture_output=True,timeout=20)); return g("jq"),g(W)
bad=0; err=0
with cf.ThreadPoolExecutor(6) as p:
    for c,(j,w) in zip(cs,p.map(one,cs)):
        err+=j[0]!=0
        if j!=w:
            bad+=1
            if bad<7: print(c[0],repr(c[1][:140]),len(c[1]),"\n  jq ",j[0],j[1][-90:],j[2],"\n  wjq",w[0],w[1][-90:],w[2])
print(N-bad,"of",N,"the same,",err,"with an error")
