"""fields.py PROGRAM [seed]: filters that look at some fields only, or give an input on as it is, against the jq that is installed"""
import subprocess,random,json,sys
random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 3); W=sys.argv[1]
keys=["id","a","b","}x","","é","long key with spaces","i","ab","ba","o","\"q"]
def val(d=0):
    r=random.random()
    if d<3 and r<.18: return {random.choice(keys):val(d+1) for _ in range(random.randint(0,5))}
    if d<3 and r<.3: return [val(d+1) for _ in range(random.randint(0,4))]
    return random.choice([None,True,False,0,1,-3,2.5,1e20,123456789012345678,"","x","a\"b","é☆","\\","}",",","\n"])
def text(v):
    if isinstance(v,dict):
        sp=random.choice([""," ","\n","\t "]); items=[(k,x) for k,x in v.items()]
        if items and random.random()<.3: items.append((random.choice(items)[0],val(2)))
        def key(k):
            s=json.dumps(k,ensure_ascii=random.random()<.3)
            return '"\\u%04x'%ord(k[0])+s[2:] if k and k[0].isalpha() and ord(k[0])<128 and random.random()<.1 else s
        return "{"+sp+(","+sp).join(key(k)+sp+":"+sp+text(x) for k,x in items)+sp+"}"
    if isinstance(v,list): return "["+", ".join(text(x) for x in v)+"]"
    return json.dumps(v,ensure_ascii=random.random()<.5)
F=[".id",".a.b",".id,.a",'{id,a}',".a // .b",'.["}x"]','.[""]','."é"',"[.a[]?]","select(.id==1)|.a","if .a then .b else .id end","def f: .id; f,(.a|f?)","def f: .a; .b|f?",".o|.id?","(.a|type),(.b|type)",".a as $x|[$x,.b]",".a==.b","[.id,.a,.b,.o,.i,.ab,.ba,.[\"\"],.é,.zz]",".a|=1",".",'.id=2',"to_entries","[.a,.b]|length","first(.a,.b)","path(.a)","(.a,.b)|tostring","[.id,.id]|add","try .a.b catch .","reduce .a as $x (0;.+1)","[limit(1;.a,.b)]","del(.a)","keys?",".a?,.b?","label $f|.a,break $f","[.[]?|.id?]",".[]|.id?",".[]?.a?"]
RAW=['0','-0','00','01','-01','1.0','1.10','0.1','0.00001','0.0001','1.00001','12.123456','1e3','1E3','1.5e-7','123456789012345','1234567890123456','12345678901234567890','0.1234567890123456','-1.5','.5','1.','""','"\\/"','"\\u0041"','"\\u00e9"','"\\n\\t\\b\\f\\r"','"\x7f"','"é"','"☆"','"\\""','[]','{}','[ ]','[[],{}]','{"a":1,"a":2}','{"a":1,"b":2,"a":3}','{"ab":1,"ba":2,"aa":3,"bb":4}','{"x":{"k":1,"k":2}}','nan','NaN','true','[1,2, 3]','[1.50]','{"":1,"":2}','"'+"x"*300+'"','{'+",".join('"k%d":%d'%(i,i) for i in range(23))+'}','{'+",".join('"k%d":%d'%(i,i) for i in range(30))+'}','{'+",".join('"k%d":%d'%(i%22,i) for i in range(24))+'}']
F+=["select(.id!=5)","select(.id)","select(.a|not)","if .id then . else .a end","., .id","(.id,.)",".b // .","def f(g): select(g==1); f(.id)","select(.id==1,.a==1)",". as $x|.id","first(.)","limit(1;.)","label $f|.,break $f"]
bad=n=0
for f in ["select(.id!=5)",".","select(.id)",".,.id"]:
    for how in (["-c"],["-cS"],["-ca"],[],["-r"],["-cj"],["-c","-e"]):
        v="\n".join(x for r in RAW for x in ('{"id":1,"v":'+r+'}','{"v":'+r+',"id":3}',r))
        for one in ([v] if 0 else ['{"id":1,"v":'+r+'}\n{"id":2}\n'+r+'\n{"id":7,"w":[1,"a"]}' for r in RAW]):
            def run(p):
                r=subprocess.run([p,*how,f],input=one.encode(),capture_output=True); return r.returncode,r.stdout,r.stderr.replace(b"wjq",b"jq")
            j,w=run("jq"),run(W); n+=1
            if j!=w: bad+=1; bad<4 and print("--",f,how,one[:70],j[0],w[0],j[1][-60:],w[1][-60:],j[2][-60:],w[2][-60:])
for f in F:
    v="\n".join(text(val() if random.random()<.2 else {random.choice(keys):val(1) for _ in range(random.randint(0,7))}) for _ in range(120))
    def run(p):
        r=subprocess.run([p,"-c",f],input=v.encode(),capture_output=True); return r.returncode,r.stdout,r.stderr.replace(b"wjq",b"jq")
    j,w=run("jq"),run(W); n+=1
    if j!=w:
        bad+=1; a,b=(j[1],w[1]) if j[1]!=w[1] else (j[2],w[2]); a,b=a.split(b"\n"),b.split(b"\n"); k=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b))); print("--",f,j[0],w[0],a[k:k+1],b[k:k+1])
print(n-bad,"of",n,"the same")
