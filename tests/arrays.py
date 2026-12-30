"""arrs.py WJQ SEED N: arrays of numbers and other things, right and broken, read from files, texts and arguments, beside jq"""
import subprocess,random,sys,json,concurrent.futures as cf
W,s,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(s)
def item(d=0): return r.choice([lambda:str(r.randrange(10)),lambda:str(r.randrange(10**r.randrange(1,12))),lambda:"0",lambda:"-3",lambda:"1.5",lambda:"01",lambda:'"x"',lambda:"null",lambda:" 7",lambda:"8 ",lambda:"1e2",lambda:arr(d+1) if d<3 else "4",lambda:'{"a":%s}'%(arr(d+1) if d<3 else "1"),lambda:""])() if r.random()<.25 else str(r.randrange(10**r.randrange(1,10)))
def arr(d=0): return "["+",".join(item(d) for _ in range(r.choice([0,1,2,3,5,9,70,300 if d==0 else 4])))+"]"
def case(_):
    t=arr()
    if r.random()<.12: i=r.randrange(len(t)); t=t[:i]+r.choice(["]","[",",","x",""])+t[i+1:]
    return r.choice([(["-c",r.choice([".",".[0]","length","map(.)","[.[]?]|sort","tojson",".,length"])],t),(["-Rc","fromjson"],t),(["-Rc","try fromjson catch \"no\""],t),(["-cn","--argjson","a",t,"$a"],""),(["-c","-s","."],t+" "+arr())])
cs=[case(0) for _ in range(N)]
def one(c): return [(lambda p:(p.returncode,p.stdout,len(p.stderr.splitlines())>0))(subprocess.run([w,*c[0]],input=c[1].encode(),capture_output=True,timeout=20)) for w in ("jq",W)]
bad=0
with cf.ThreadPoolExecutor(6) as p:
    for c,(a,b) in zip(cs,p.map(one,cs)):
        if a!=b:
            bad+=1
            if bad<5: print(c[0],repr(c[1][:120]),"\n  jq ",a[0],a[1][-90:],"\n  wjq",b[0],b[1][-90:])
print(N-bad,"of",N,"the same")
