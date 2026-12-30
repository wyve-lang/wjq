"""keys.py WJQ SEED: objects in which keys come twice, beside jq. The last number of each line is how many differ."""
import subprocess,random,sys
r=random.Random(int(sys.argv[2])); K=["","a","b","ab","ba","aa","k1","k2","abcdefgh","abcdefghi","ibcdefgha","é","long key with blanks","long key with blankt","\\n","\\u0061"]
def o(d=0): return "{"+",".join('"%s":%s'%(r.choice(K),v(d+1)) for _ in range(r.choice([0,1,2,3,5,9])))+"}"
def v(d): return o(d) if d<3 and r.random()<.3 else "["+",".join(v(d+1) for _ in range(r.randrange(3)))+"]" if d<3 and r.random()<.2 else r.choice(["1","1.50","null",'"x"','"\\n"',"-0","1e3"])
t="\n".join(o() for _ in range(6000))
n=0
for f in ("select(.a|not)","select(.b)","."):
    a,b=[subprocess.run([w,"-c",f],input=t.encode(),capture_output=True).stdout.split(b"\n") for w in ("jq",sys.argv[1])]
    print(f,len(a),len(b),sum(x!=y for x,y in zip(a,b)))
