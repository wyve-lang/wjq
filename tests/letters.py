"""letters.py WJQ SEED N: bytes that are no letters, in files, pipes and arguments, short and over the edge of a piece, beside jq.
Where a letter is cut short by `\n` at the end of a string, jq 1.8 drops the newline too; wjq keeps it."""
import subprocess,random,sys,os,tempfile,concurrent.futures as cf
W,s,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(s)
B=[b"\xff",b"\xc0\x80",b"\xe3",b"\xe3\x81",b"\xed\xa0\x80",b"\xf5\x80\x80\x80",b"\xf0\x9d\x84",b"\x80",b"\xc3",b"\xf4\x90\x80\x80",b"\xe0\x80\x80"]; G=["é".encode(),"日本".encode(),"𝄞".encode(),b"a",b"xyz",b"\\u3042",b"\\n",b" "]
def word(): return b"".join(r.choice(B if r.random()<.3 else G) for _ in range(r.randrange(7)))
def val(d=0):
    k=r.randrange(6 if d<2 else 3)
    return b'"'+word()+b'"' if k<3 else str(r.randrange(99)).encode() if k==3 else b"["+b",".join(val(d+1) for _ in range(r.randrange(4)))+b"]" if k==4 else b"{"+b",".join(b'"'+(b"a" if r.random()<.5 else word())+b'":'+val(d+1) for _ in range(r.randrange(4)))+b"}"
F=[".",".a?","keys?","length?","[..|strings]","tojson","[.[]?]","(.a?|explode)?","select(.a? != 1)","ascii_downcase?","input_line_number","try error catch ."]
with tempfile.TemporaryDirectory() as d:
    def case(k):
        t=(b"\n" if r.random()<.8 else b" ").join(val() for _ in range(r.randrange(1,8)))
        if r.random()<.2: t=b'"'+b"p"*(65536*r.choice([1,1,4])-r.randrange(9)-3)+b'"\n'+t if r.random()<.5 else b'{"a":"'+b"p"*(262144-r.randrange(12)-6)+word()+b'"}\n'+t
        if r.random()<.1: t+=r.choice(B)
        fs=[]
        for j,x in enumerate([t]+([val()+b"\n"+val()] if r.random()<.25 else [])): p=os.path.join(d,f"{k}_{j}"); open(p,"wb").write(x); fs.append(p)
        a=[r.choice(["-c","-r","-cS","-ca","-R","-Rs","-c","-c"])]+[r.choice(F)]
        return (a+fs,b"") if r.random()<.6 else (a,t) if r.random()<.7 else (["-cn","--arg","x",word(),"$x,($x|length)"],b"")
    cs=[case(k) for k in range(N)]
    def one(c): return [(lambda p:(p.returncode,p.stdout))(subprocess.run([w,*c[0]],input=c[1],capture_output=True,timeout=30)) for w in ("jq",W)]
    bad=0
    with cf.ThreadPoolExecutor(6) as p:
        for c,(x,y) in zip(cs,p.map(one,cs)):
            if x!=y:
                bad+=1
                if bad<6: print([z if isinstance(z,str) else z for z in c[0]][:3],len(c[0]),(open(c[0][2],"rb").read() if c[1]==b"" and len(c[0])>2 and str(c[0][2]).startswith("/") else c[1])[-90:],"\n  jq ",x[0],x[1][-90:],"\n  wjq",y[0],y[1][-90:])
print(N-bad,"of",N,"the same")
