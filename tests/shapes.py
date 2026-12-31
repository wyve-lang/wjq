"""shapes.py WJQ SEED N: `{a, b: .c}` over many objects, plain and odd, alone, after `select` and over an array, beside jq"""
import subprocess,random,sys,concurrent.futures as cf
W,s,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(s); c=r.choice
K=["a","b","id","long_key_of_one","k1","k2","é",""]
V=["0","-0","00","7","07","5.0","5.5","1e1","-3","123456789012345","1234567890123456","12345678901234567890",'"x"','""','"é"','"a\\nb"','"a\\u0041"','"\x7f"','"'+"y"*58+'"','"'+"z"*59+'"','"'+"w"*300+'"',"null","true","false","[]","{}",'[1,{"a":2}]','{"b": 3}']
def key(k): return k if k.isascii() and k else '"%s"'%k
def field(k): return "."+k if k.isascii() and k else '.["%s"]'%k
def row(odd): 
    b=lambda: c(["","",""," ","\t"]) if odd else ""
    return "{"+",".join(b()+'"%s"'%c(K)+b()+":"+b()+(c(V) if odd or r.random()<.3 else str(r.randrange(10**r.randrange(1,9))) if r.random()<.6 else '"%s"'%("s"*r.randrange(40)))+b() for _ in range(r.randrange(7)))+"}"
def shape(): return "{"+",".join(c([key(c(K)),key(c(K))+": "+field(c(K)),'"q%d": %s'%(r.randrange(3),field(c(K))),'"a\\u0062": .a' ,"$__loc__" if r.random()<.05 else key(c(K)),key(c(K))+": 1" if r.random()<.1 else key(c(K))]) for _ in range(c([1,2,3,3,5,9,17])))+"}"
cs=[]
for _ in range(N):
    odd=r.random()<.3; rows=[row(odd) for _ in range(c([1,3,40,400]))]; f=shape()
    if r.random()<.5: f=f"select({field(c(K))} {c(['<','>','<=','>=','==','!='])} {c(['5','0','100','5.5'])}) | {f}"
    if r.random()<.3: t="["+c([",",", ",",\n"]).join(rows)+"]"; f=".[] | "+f
    else: t=c(["\n","\n"," ",""]).join(rows)+c(["\n",""])
    if r.random()<.1: i=r.randrange(len(t)); t=t[:i]+c('}{",x')+t[i+1:]
    cs.append((c([["-c"],["-c"],["-c"],["-cr"],["-cj"],["-cS"],["-ca"],[]])+[f],t.encode()))
import re
def one(x): return [(lambda p:(p.returncode,p.stdout,re.sub(rb"<stdin>:\d+",b"",p.stderr.replace(b"wjq: ",b"jq: "))[:90]))(subprocess.run([w,*x[0]],input=x[1],capture_output=True,timeout=30)) for w in ("jq",W)]
bad=errs=0
with cf.ThreadPoolExecutor(5) as p:
    for x,(a,b) in zip(cs,p.map(one,cs)):
        errs+=a[0]!=0
        if a!=b:
            bad+=1
            if bad<5: i=next((i for i,(m,n) in enumerate(zip(a[1],b[1])) if m!=n),min(len(a[1]),len(b[1]))); print(x[0],len(x[1]),a[0],b[0],"\n  jq ",a[1][max(0,i-60):i+60],a[2],"\n  wjq",b[1][max(0,i-60):i+60],b[2])
print(N-bad,"of",N,"the same,",errs,"with an error")
