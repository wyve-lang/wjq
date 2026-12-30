"""asks.py WJQ SEED N: `.k` and `select(.k < 5) | …` over many objects, short and long, plain and odd, whole and broken, beside jq"""
import subprocess,random,sys,concurrent.futures as cf
W,s,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(s)
K=["a","b","id","","long_key_of_one","é","k1","k2"]
NUM=["0","-0","00","7","07","5","5.0","5.5","1e1","-3","123456789","1234567890","123456789012345","1234567890123456","12345678901234567890","0.1","1E400","4","6"]
S=['"x"','""','"é"','"a\\nb"','"a\\u0041"','"\x7f"','"'+"y"*58+'"','"'+"z"*59+'"','"'+"w"*200+'"','"5"','"\\\\"']
def v(d=0):
    k=r.random()
    if k<.55: return r.choice(NUM) if r.random()<.5 else str(r.randrange(10))
    if k<.75: return r.choice(S)
    if k<.85 or d>2: return r.choice(["null","true","false"])
    return "["+",".join(v(d+1) for _ in range(r.randrange(4)))+"]" if k<.92 else o(d+1)
def o(d=0):
    b=lambda: r.choice(["","","","",""," ","\t"]) if odd else ""
    return "{"+b()+",".join(b()+'"%s"'%r.choice(K)+b()+":"+b()+v(d)+b() for _ in range(r.randrange(6) if r.random()<.97 else 200))+"}"
cs=[]
for _ in range(N):
    odd=r.random()<.4; k=lambda: r.choice(['.a','.b','.id','.["é"]','.k1','.[""]'])
    t=r.choice(["\n","\n","\n"," ","","\n\n","\r\n"]).join(o() if r.random()<.97 else v() for _ in range(r.choice([1,5,40,300])))
    arr=r.random()<.35
    if arr: t=r.choice(["\n",""," "]).join(r.choice(["["," [ ","[\n"])+r.choice([",",",",", "," , ","\n,","\t,\r\n"]).join(o() if r.random()<.98 else v() for _ in range(r.choice([0,1,5,40,300])))+r.choice(["]"," ]","\n]"]) for _ in range(r.choice([1,1,3])))
    if r.random()<.3: t+=r.choice(["\n","  ","\n5","\n5\n","\n[1] \n",'\n"x"\n\n'])
    if r.random()<.2: i=r.randrange(len(t)); t=t[:i]+r.choice(["}","{",'"',",","x",""])+t[i+1:]
    p="%s %s %s"%(k(),r.choice(["<",">","<=",">=","==","!="]),r.choice(["5","4","0","-0","5.5","-3","1e1","123456789","12345678901234567890",'"x"',"null","nan"]))
    if r.random()<.15: p="5 < "+k()
    g=r.choice([k(),k(),".","{a,b}","[.a,.id]","empty","1",".a+1?","select(.b)",".a,.b"])
    f=r.choice([k(),f"select({p}) | {g}",f"select({p}) | {g}",f"select({p})",f"if {p} then {g} else empty end",f"select({p}|not)|{g}"])
    if arr: f=r.choice([".[] | ",".[] | ",".[]? | "])+(f if "," not in f else "("+f+")")
    cs.append(([r.choice(["-c","-c","-c","-r","-cr","-cj","-cS","-ca","-ce",".","--tab"])]+[f],t.encode()))
    if cs[-1][0][0]==".": cs[-1][0].pop(0)
def one(c): return [(lambda p:(p.returncode,p.stdout,p.stderr.replace(b"wjq: ",b"jq: ")[:90]))(subprocess.run([w,*c[0]],input=c[1],capture_output=True,timeout=30)) for w in ("jq",W)]
bad=errs=0
with cf.ThreadPoolExecutor(6) as p:
    for c,(x,y) in zip(cs,p.map(one,cs)):
        errs+=x[0]!=0
        if x!=y:
            bad+=1
            if bad<7: i=next((i for i,(a,b) in enumerate(zip(x[1],y[1])) if a!=b),min(len(x[1]),len(y[1]))); print(c[0],len(c[1]),x[0],y[0],"\n  jq ",x[1][max(0,i-60):i+60],x[2],"\n  wjq",y[1][max(0,i-60):i+60],y[2])
print(N-bad,"of",N,"the same,",errs,"with an error")
