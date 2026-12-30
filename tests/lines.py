"""linecmp.py WJQ OLD: lines of errors and input_line_number over several files, beside jq and an earlier wjq"""
import subprocess,random,sys,os,tempfile,json
W,O=sys.argv[1:3]; r=random.Random(5); bad=[0,0]; n=0
F=["input_line_number",".a","(.a|error)?,input_line_number",".a+1","[input_line_number,input_filename]","select(.a>2)|.a","if .a==3 then error(\"x\") else input_line_number end",".","[.,input]|length"]
with tempfile.TemporaryDirectory() as d:
    for k in range(260):
        fs=[]
        for j in range(r.choice([1,1,2,3])):
            big=r.random()<.12; rows=[json.dumps({"a":r.choice([r.randrange(5),"s",None,"x"*r.randrange(300)])},indent=r.choice([None,None,1])) for _ in range(r.randrange(9000) if big else r.randrange(6))]
            t=r.choice(["\n","\n","\n\n"," "]).join(rows)+r.choice(["\n","","\n\n"])
            if r.random()<.25 and t: i=r.randrange(len(t)); t=t[:i]+r.choice("}]x\"")+t[i+1:]
            p=os.path.join(d,f"f{j}"); open(p,"w").write(t); fs.append(p)
        a=["-c",r.choice(F),*fs]; pipe=r.random()<.25
        def run(w):
            if pipe: q=subprocess.run(["bash","-c",'w=$1 f=$2; shift 2; "$w" -c "$f" "$1" <(cat "$1") "$@"',"x",w,a[1],*fs],capture_output=True,timeout=30)
            else: q=subprocess.run([w,*a],capture_output=True,timeout=30)
            import re
            return q.returncode,q.stdout,re.sub(rb"/dev/fd/\d+|wjq|jq",b"",q.stderr)
        x,y,z=run("jq"),run(W),run(O); n+=1
        if y!=z:
            bad[1]+=1
            if bad[1]<4: print("OLD",a[1],pipe,len(fs),y[0],z[0],y[2][-160:],z[2][-160:],y[1][-60:],z[1][-60:])
        if x!=y: bad[0]+=1
print(n,"runs;",bad[1],"differ from the earlier wjq;",bad[0],"from jq")
