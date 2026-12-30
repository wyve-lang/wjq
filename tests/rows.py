"""python3 tests/rows.py ./wjq SEED N: filters on a few keys over many lines, some of them odd, broken or long, beside jq"""
import sys,random,json,subprocess,concurrent.futures as cf
W,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(seed); c=r.choice
F=['.id','.a','.','select(.id>3)','select(.id>3)|.a','.a|length','{id,a}','[.id,.a]','.id+1','.a//"none"','.id/.b','.a.b','.a?','empty','.missing','select(.a==null)','.id|tostring','-.id','.[""]','if .id>4 then . else .a end','.a|error','.id as $x|$x','1','null','"x"','""','.a|tojson']
def val(d=0):
    k=r.randrange(13 if d<2 else 10)
    return [None,True,False,0,r.randrange(12),r.randrange(10**11),"x",'q"é\n\u0001',"","l"*r.choice([58,59,60,61,62,63,64,300,5000 if r.random()<.05 else 70])][k] if k<10 else r.random()*9 if k==10 else [val(d+1) for _ in range(r.randrange(3))] if k==11 else {c("ab"):val(d+1)}
def row():
    if r.random()<.03: return c(["7","null",'"s"',"[1]","{}","1.50","[]","-0","true"])
    o={k:(r.randrange(9) if k=="id" else val()) for k in r.sample(["id","a","b","zz","c",""],r.randrange(7))}
    s=json.dumps(o,ensure_ascii=r.random()<.5,separators=(",",":") if r.random()<.7 else (", ",": "),indent=1 if r.random()<.05 else None)
    if r.random()<.02: s='{"a":1,"a":%s}'%c(["2",'"t"',"null"])
    if r.random()<.02: s='{"a":1.50,"id":1E+2}'
    return s
def case():
    n=c([1,3,20,20,20,3000 if r.random()<.2 else 30]); s=c(["\n","\n","\n"," ","\r\n",""," \t\n"]).join(row() for _ in range(n))+c(["","\n","\n\n"])
    if r.random()<.2 and s: i=r.randrange(len(s)); s=s[:i]+c(["","}","]",",",'"',"x"])+s[i+1:]
    return c([["-c"],["-c"],["-c"],["-r"],[],["-c","-S"],["-j"],["-c","-a"],["-e","-c"],["-r","-a"]])+[c(F)],s
cs=[case() for _ in range(N)]
def one(x):
    g=lambda p:(lambda q:(q.returncode,q.stdout,len(q.stderr.splitlines())))(subprocess.run([p,*x[0]],input=x[1].encode(),capture_output=True,timeout=20)); return g("jq"),g(W)
bad=er=0
with cf.ThreadPoolExecutor(6) as p:
    for x,(j,w) in zip(cs,p.map(one,cs)):
        er+=j[0]!=0
        if j!=w:
            bad+=1
            if bad<7: print(x[0],repr(x[1][:100]),len(x[1]),"\n  jq ",j[0],len(j[1]),j[1][-70:],j[2],"\n  wjq",w[0],len(w[1]),w[1][-70:],w[2])
print(N-bad,"of",N,"the same,",er,"with an error")
