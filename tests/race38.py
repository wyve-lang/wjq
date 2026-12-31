"""race.py [-r N] [-o names] NAME=PROGRAM…: the 38 filters; CPU time of the median round in ms; `!` a wrong answer. Short ones run many times.
Who runs next to whom made up to 10 % for the same program: the order is another one each round, and the first run of each is not counted"""
import random,sys,json,os,subprocess,hashlib,math,statistics as st,time,resource,signal
R=3; only=set(); P={}; a=sys.argv[1:]; H=os.path.dirname(os.path.abspath(__file__))
while a:
    x=a.pop(0)
    if x=="-r": R=int(a.pop(0))
    elif x=="-o": only=set(a.pop(0).split(","))
    else: k,v=x.split("=",1); P[k]=os.path.abspath(v)
os.chdir(H); many={"empty":512,"zq-tiny":100}; path=lambda x:"../bench/bf.jq" if x.endswith("/bf.jq") else "../bench/fib.bf" if x.endswith("/fib.bf") else "gen/tiny.json" if x.endswith("tiny.json") else x.replace("corpus/","inputs/")
C=[(c["name"],[path(x) for x in c["args"]],c["stdin"].encode(),c["sha256"]) for c in json.load(open("cases.json"))]
def lim(): resource.setrlimit(resource.RLIMIT_CPU,(40,41))
def once(p,args,inp,want):
    q=subprocess.Popen([p,*args],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,preexec_fn=lim)
    try: q.stdin.write(inp); q.stdin.close()
    except BrokenPipeError: pass
    h=hashlib.sha256()
    while b:=q.stdout.read(1<<20): h.update(b)
    _,s,u=os.wait4(q.pid,0); q.returncode=s; return (u.ru_utime+u.ru_stime)*1e3,s==0 and h.hexdigest()==want,u.ru_maxrss/(1e6 if sys.platform=="darwin" else 1e3)
print(f"{'':16}"+"".join(f"{k:>10}" for k in P)+"   memory MB",flush=True); G={k:[] for k in P}; bad={k:0 for k in P}; wins={k:0 for k in P}
for n,args,inp,want in C:
    if only and n not in only: continue
    t={k:[] for k in P}; ok={k:True for k in P}; mem={k:0 for k in P}
    for k in P: _,o,_=once(P[k],args,inp,want); ok[k]&=o
    for r in range(R):
        order=list(P); random.Random(f"{n} {r}").shuffle(order)
        for k in order:
            if t[k] and t[k][-1]>4000: continue
            s=0
            for i in range(many.get(n,1)): x,o,m=once(P[k],args,inp,want); s+=x; ok[k]&=o; mem[k]=max(mem[k],m)
            t[k].append(s)
    m={k:st.median(v) for k,v in t.items()}; wins[min(m,key=lambda k:m[k] if ok[k] else 1e9)]+=1
    for k in P: G[k].append(m[k]); bad[k]+=not ok[k]
    print(f"{n:16}"+"".join(f"{('%.1f'%m[k])+('' if ok[k] else '!'):>10}" for k in P)+"   "+" / ".join(f"{mem[k]:.0f}" for k in P),flush=True)
print(f"{'geomean':16}"+"".join(f"{math.exp(sum(map(math.log,v))/len(v)):>10.1f}" for v in G.values())); print(f"{'wrong':16}"+"".join(f"{v:>10}" for v in bad.values())); print(f"{'fastest':16}"+"".join(f"{v:>10}" for v in wins.values()))
