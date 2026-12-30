"""suite.py PROGRAM [-v]: jq's own tests, those of jq 1.8.2, which it fetches with curl the first time"""
import subprocess,sys,json,re,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
prog=sys.argv[1]; v="-v" in sys.argv; D=Path(__file__).resolve().parent/"upstream"
D.mkdir(exist_ok=True)
for f in "jq man onig optional base64 uri".split():
    if not (D/f"{f}.test").exists(): subprocess.run(["curl","-fsSL","-o",str(D/f"{f}.test"),f"https://raw.githubusercontent.com/jqlang/jq/jq-1.8.2/tests/{f}.test"],check=True)
MODULES="a.jq b/b.jq c/c.jq c/d.jq cycle_a.jq cycle_b.jq cycle_self.jq data.json lib/jq/e/e.jq lib/jq/f.jq shadow1.jq shadow2.jq syntaxerror/syntaxerror.jq test_bind_order.jq test_bind_order0.jq test_bind_order1.jq test_bind_order2.jq".split()
for f in MODULES:
    to=D/"modules"/f; to.parent.mkdir(parents=True,exist_ok=True)
    if not to.exists(): subprocess.run(["curl","-fsSL","-o",str(to),f"https://raw.githubusercontent.com/jqlang/jq/jq-1.8.2/tests/modules/{f}"],check=True)
def cases(f):
    out=[]; lines=f.read_text(encoding="utf-8",errors="surrogateescape").split("\n"); i=0
    while i<len(lines):
        l=lines[i]
        if not l.strip() or l.lstrip().startswith("#"): i+=1; continue
        if l.startswith("%%FAIL"):
            p=lines[i+1]; j=i+2
            while j<len(lines) and lines[j].strip(): j+=1
            out.append((f.stem,i+1,"fail",p,"null",lines[i+2:j])); i=j; continue
        j=i+2
        while j<len(lines) and lines[j].strip() : j+=1
        out.append((f.stem,i+1,"run",l,lines[i+1],[x for x in lines[i+2:j] if not x.lstrip().startswith("#")])); i=j
    return out
def norm(s):
    def fix(x):
        if isinstance(x,float): return ("n",repr(x)) if x!=x or x in(float("inf"),float("-inf")) else ("n",x)
        if isinstance(x,bool) or x is None: return ("b",x)
        if isinstance(x,int): return ("n",float(x)) if abs(x)<10**308 else ("n",1.7976931348623157e308)
        if isinstance(x,list): return [fix(y) for y in x]
        if isinstance(x,dict): return {k:fix(y) for k,y in x.items()}
        return x
    try: return fix(json.loads(s,strict=False))
    except Exception: return ("?",s)
def one(c):
    f,n,kind,p,inp,want=c
    try: r=subprocess.run([prog,"-c","-L",str(D/"modules"),"--",p],input=inp.encode("utf-8","surrogateescape"),capture_output=True,timeout=20)
    except subprocess.TimeoutExpired: return c,"timeout","",""
    got=[x for x in r.stdout.decode("utf-8","replace").split("\n") if x]
    if kind=="fail": ok=r.returncode==3
    else: ok=[norm(x) for x in got]==[norm(x) for x in want]
    return c,"ok" if ok else "wrong",got,r.stderr.decode("utf-8","replace")[:160]
cs=[c for f in sorted(D.glob("*.test")) for c in cases(f)]
subprocess.run([prog,"-n","1"],capture_output=True)
with ThreadPoolExecutor(6) as e: rs=list(e.map(one,cs))
t=collections.Counter((r[0][0],r[1]) for r in rs); print(dict(t)); print(sum(r[1]=="ok" for r in rs),"of",len(rs))
miss=collections.Counter()
for r in rs:
    if r[1]!="ok":
        m=re.search(r"syntax error: (.*?)(?: at byte|$)",r[3]); 
        if m: miss[m[1]]+=1
        if v: print(f"-- {r[0][0]}:{r[0][1]} {r[0][3][:200]}\n   in {r[0][4][:100]}\n   want {str(r[0][5])[:200]}\n   got  {str(r[2])[:200]} {r[3][:120]}")
print(miss.most_common(70))
