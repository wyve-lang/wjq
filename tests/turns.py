"""turns.py WJQ SEED N: `last(recurse(f))` and updates that go on from it, against jq"""
import subprocess,sys,random
W,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); R=random.Random(seed)
K=["a","b","c","list","deep","k"]
def key(): return "."+R.choice(K)
def val(d=0):
    return R.choice([lambda:str(R.randint(-3,9)),lambda:key(),lambda:'"x%d"'%R.randint(0,2),lambda:"[.k,.a]",lambda:"{a:.k}",lambda:"(.list|length)",lambda:"[.list[]?]",lambda:"null",lambda:".",lambda:"{(\"n\\(.k)\"):.b}"])()
def step():
    return R.choice([lambda:f"{key()} = {val()}",lambda:f"{key()} |= {R.choice(['.','[.]','tojson','{a:.}','length?','select(.!=null)'])}",lambda:".list += [.k]",lambda:".list |= (if type==\"array\" then .[-3:] else [] end)",
      lambda:"(.k as $c | .b = $c)",lambda:". as $o | .deep = ($o|{a,k})",lambda:"del(.c)",lambda:"{k,a,list,new:.b}",lambda:". + {(\"z\\(.k%3)\"):.k}",lambda:"if .k%2==0 then .a=[.k] else .c=.a end",
      lambda:".list[.k%4]? = .k",lambda:"(try (.a|error) catch .) as $e | .c = $e",lambda:"(.deep.a.a)? = 1",lambda:"[.list[]?|numbers] as $l | .b = ($l|add)"])()
def filt():
    n=R.randint(1,40); body=" | ".join(step() for _ in range(R.randint(0,3)))
    stop=R.choice([f"select(.k < {n})",f"if .k < {n} then . else empty end",f"if .k < {n} then . elif .a==1 then error(\"e\") else empty end"])
    parts=[".k += 1"]+([body] if body else []); parts.insert(R.randint(1,len(parts)),stop)
    if R.random()<.15: parts.append(R.choice(["., .a?","(.,.)|select(.k%2==0)",".[]?|objects"]))
    f=" | ".join(parts); s=f"last(recurse({f}))"
    r=R.random()
    if r<.2: s=f"reduce range(3) as $i (.; {s} | .k = $i)"
    elif r<.35: s=f"[limit(3; repeat({s} | .k=0))]" if False else f"[{s}, {s}]"
    elif r<.45: s=f"def recurse(f): f; {s}"
    elif r<.55: s=f"path({s})"
    elif r<.6: s=f"({s}) |= 1"
    elif r<.7: s=f". as $q | {s} | [., $q]"
    elif r<.8: s=f"until(.k > 60; .k += 7 | .k as $z | .b = $z | {s} | .k = $z)"
    elif r<.85: s=f"last(recurse(if . < {n} then .+1 else empty end))"
    return s
IN=['{"k":0}','{"k":0,"a":1,"b":[1,2],"list":[]}','{"k":-3,"a":"q","b":{"x":[1]},"c":null,"list":[5],"deep":{"a":{"a":2}}}','{"k":1,"a":[[]],"p":1,"q":2,"r":3,"s":4,"t":5,"u":6,"v":7}','3','null']
def run(b,s,i):
    try: p=subprocess.run(["perl","-e","alarm 5; exec @ARGV",b,"-c",s],input=i,capture_output=True,text=True,timeout=8); return p.returncode,p.stdout,p.stderr.replace("wjq:","jq:")
    except Exception as e: return "time"
from concurrent.futures import ThreadPoolExecutor
def one(_c):
    s,i=_c; a,b=run("jq",s,i),run(W,s,i); return s,i,a,b
cases=[(filt(),R.choice(IN)) for _ in range(N)]
bad=good=0
with ThreadPoolExecutor(3) as ex:
    for s,i,a,b in ex.map(one,cases):
        if a==b or (a[0]!=0 and a[:2]==b[:2]): good+=a[0]==0
        else:
            bad+=1
            if bad<=3: print("DIFF",s,"<<",i,"\n  jq ",str(a)[:300],"\n  wjq",str(b)[:300])
print(N-bad,"of",N,"the same;",good,"of them gave results")
