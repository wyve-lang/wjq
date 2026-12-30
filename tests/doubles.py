"""doubles.py WJQ SEED: how doubles are written, beside jq"""
import subprocess,random,struct,sys
r=random.Random(int(sys.argv[2])); v=[]
for _ in range(20000):
    k=r.randrange(1,18); m=r.randrange(10**(k-1),10**k); v.append(repr(r.choice([1,1,-1])*float(m)*10.0**r.randrange(-30,30)))
for _ in range(10000):
    x=struct.unpack("d",struct.pack("Q",r.getrandbits(64)))[0]
    if x==x and abs(x)<1e308: v.append(repr(x))
v+=[f"{m}e{e}" for e in range(-25,45) for m in ("1","12","5","12345678901234567","1234567890123","99999999999999999")]
t="\n".join(v).encode(); bad=0
for f in (".*1","[.*1,1]","(.*1|tostring)"):
    a,b=[subprocess.run([w,"-c",f],input=t,capture_output=True).stdout.split(b"\n") for w in ("jq",sys.argv[1])]
    d=[(v[i],x,y) for i,(x,y) in enumerate(zip(a,b)) if x!=y]; bad+=len(d)+(len(a)!=len(b)); print(f,len(a),"lines,",len(d),"differ",d[:4])
sys.exit(bad!=0)
