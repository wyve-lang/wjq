"""gathers.py WJQ SEED N: arrays in arrays, errors and `limit` in the middle of one, and what comes back into one that was begun, beside jq"""
import subprocess,random,sys,concurrent.futures as cf
W,s,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(s)
def g(d=0):
    k=r.random(); a=lambda: g(d+1)
    if d>3 or k<.16: return r.choice([".","1","null","empty",'"a"',".[0]?","range(3)",".[]?","$x","length?","error","(.+1)?","recurse(if type==\"number\" and .<4 then .+1 else empty end)"])
    if k<.36: return f"[{a()}]"
    if k<.44: return f"({a()},{a()})"
    if k<.54: return f"({a()}|{a()})"
    if k<.60: return f"limit({r.randrange(4)};{a()})"
    if k<.66: return f"(try ({a()}) catch .)"
    if k<.72: return f"[foreach ({a()}) as $x ({r.choice(['0','[]','null'])}; {r.choice(['.','[.,$x]','$x',a()])}; {r.choice(['.','[.]',a()])})]"
    if k<.77: return f"reduce ({a()}) as $x ({r.choice(['0','[]'])}; {r.choice(['[.,$x]','.+[$x]','$x',a()])})"
    if k<.81: return f"(({a()}) as $x | {a()})"
    if k<.85: return "{a:%s,b:%s}"%(a(),a())
    if k<.88: return f"first({a()})"
    if k<.91: return f"[{a()}|[{a()}]]"
    if k<.93: return f"(label $f | {a()}, break $f, {a()})"
    if k<.95: return f"({a()} // {a()})"
    if k<.97: return f"[limit(3;repeat({r.choice(['1','[1]','.'])}))]"
    return r.choice([f"([{a()}]|sort)",f"([{a()}]|reverse)",f"([{a()}]|add)",f"(path({r.choice(['.[]?','..','.[0]?'])}))",f"map({a()})?",f"([{a()}]|flatten)",f"(.[0]? |= {a()})",f"(.[]? += 1)?"])
I=["null","3","[1,2,3]",'[[1,[2]],"a",{"k":[1]}]','{"a":[1,2],"b":{"c":3}}'," ".join(["[1,[2]]"]*5)]
cs=[("9 as $x | "+g(),r.choice(I)) for _ in range(N)]
def one(c):
    o=[]
    for w in ("jq",W):
        try: p=subprocess.run([w,"-c",c[0]],input=c[1].encode(),capture_output=True,timeout=10); o.append((p.returncode,p.stdout[:200000]))
        except subprocess.TimeoutExpired: o.append("slow")
    return o
bad=errs=0
with cf.ThreadPoolExecutor(6) as p:
    for c,(x,y) in zip(cs,p.map(one,cs)):
        errs+=x[0]!=0
        if x!=y:
            bad+=1
            if bad<7: print(c,"\n  jq ",str(x)[:220],"\n  wjq",str(y)[:220])
print(N-bad,"of",N,"the same,",errs,"with an error")
