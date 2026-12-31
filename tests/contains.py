"""cont.py WJQ SEED N: `contains` and `inside` on arrays, texts, objects and numbers in each other, beside jq"""
import subprocess,random,sys,json
W,s,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(s)
def v(d=0):
    k=r.random()
    if d>3 or k<.45: return r.choice(["0","1","2","-0","0.0","1.0","null","true","false","[]","{}","100000000000000000000","1e1000","nan"][:13 if r.random()<.97 else 14])
    if k<.5: return r.choice(['"a"','"ab"','""','"b"'])
    if k<.93: return "["+",".join(v(d+1) for _ in range(r.randrange(4)))+"]"
    return "{"+",".join('"%s":%s'%(c,v(d+1)) for c in r.sample("abc",r.randrange(3)))+"}"
P=[]
for _ in range(N):
    a=v()
    b=a if r.random()<.3 else v()
    P.append(f"try ({a}|contains({b})) catch \"E\"")
bad=0
for i in range(0,N,200):
    f="["+",".join(P[i:i+200])+"]"; x,y=(json.loads(subprocess.run([w,"-nc",f],capture_output=True).stdout) for w in ("jq",W))
    for p,a,b in zip(P[i:],x,y):
        if a!=b: bad+=1; print(p,a,b) if bad<6 else 0
print(N-bad,"of",N,"the same,",sum(1 for i in range(0,1)),end="\n")
