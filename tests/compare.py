"""compare.py [FILE]: runs each filter, one per line, with jq and with ./wjq, and shows where the answers differ"""
import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
f=sys.argv[1] if len(sys.argv)>1 else "tests/filters.txt"
cs=[l.rstrip("\n") for l in open(f) if l.strip()]
def run(b,c):
    try:
        p=subprocess.run([b,"-c",c],input=b"null",capture_output=True,timeout=10)
        return p.returncode,p.stdout,p.stderr[:200]
    except subprocess.TimeoutExpired: return "timeout",b"",b""
def one(c): return c,run("jq",c),run("./wjq",c)
subprocess.run(["./wjq","-n","1"],capture_output=True)      # macOS looks through a new program when it first starts
bad=0
with ThreadPoolExecutor(4) as e:
    for c,a,b in e.map(one,cs):
        if a[1]!=b[1] or (a[0]==0)!=(b[0]==0):
            bad+=1; print("--",c,"\n   jq ",a[0],a[1][:160],a[2][:100],"\n   wjq",b[0],b[1][:160],b[2][:140])
print(len(cs)-bad,"of",len(cs),"the same")
