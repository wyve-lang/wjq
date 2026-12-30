"""pieces.py PROGRAM: compared with the jq that is installed on input that is odd, broken, large, or split where a piece ends"""
import tempfile, subprocess,random,json,sys,os
W=sys.argv[1]; J=subprocess.run(["which","jq"],capture_output=True,text=True).stdout.strip(); T=tempfile.TemporaryDirectory(); D=T.name+"/"
random.seed(7)
def run(p,a,i=None):
    r=subprocess.run([p,*a],input=i,capture_output=True,timeout=30); return r.returncode,r.stdout,r.stderr.replace(b"wjq",b"jq").replace(b"jq: ",b"")
row=lambda i:json.dumps({"id":i,"n":"é☆"*(i%7),"o":{"id":-i,"x":[1,{"id":3}]},"t":"a\"\\\n"*(i%3),"id2":i*.5},ensure_ascii=i%2==0)
big="\n".join(row(i) for i in range(9000))
inputs={"lines":big,"no newline":"".join(row(i) for i in range(9000)),"pretty":"\n".join(json.dumps(json.loads(row(i)),indent=2) for i in range(5000)),
"one array":"["+",".join(row(i) for i in range(9000))+"]","numbers":" ".join(str(i*7919) for i in range(120000)),"digits over the edge":" "*262140+"123456789 5",
"long blank":"1"+" "*700000+"2","word over the edge":" "*262142+"true false","text over the edge":" "*262130+'"abc☆☆☆☆☆☆☆def" 1',
"broken late":big+"\n{\"id\":1,}\n","broken early":"{\"id\":1}\n{bad}\n"+big,"cut":big+"\n{\"id\":[1,2","cut text":big+"\n\"abc","bom":"\ufeff"+big,
"twice":'{"id":1,"id":2,"o":{"id":3},"o":{"id":4}}',"escaped key":'{"\\u0069d":5,"o":{"i\\u0064":6}}',"control":'{"id":1,"z":"a\x01b"}\n{"id":2}',"wrong passed over":'{"z":[1,,2],"id":1}',"wrong text":'{"z":"\\q","id":1}',"wrong number":'{"z":01x,"id":1}',"wrong word":'{"z":nul,"id":1}',"empty":"","blank":"  \n ","nan":'{"id":nan,"z":NaN}',"lone":'{"id":"\\ud800","z":"\\udc00"}',"mismatch":'{"z":[1},"id":1}',"no colon":'{"z" 1,"id":2}',"deep":'{"z":'+"["*300+"]"*300+',"id":1}',"scalars":'1 "a" null [1] {"id":3}'}
filters=[".id",".",".o.id?",".o.x[1].id?","select(.id==2)","length",".id?,.n?","input_line_number"]
bad=n=0
for name,t in inputs.items():
    b=t.encode("utf-8","surrogatepass"); p=D+"in.json"; open(p,"wb").write(b)
    for f in filters:
        for how in ("file","stdin"):
            a=["-c",f]+([p] if how=="file" else []); i=b if how=="stdin" else None
            j,w=run(J,a,i),run(W,a,i); n+=1
            if j[:2]!=w[:2] or j[2]!=w[2]:
                bad+=1; print("--",name,"|",f,"|",how,"codes",j[0],w[0],"out same" if j[1]==w[1] else f"out {len(j[1])} {len(w[1])}","|",j[2][-110:],"|",w[2][-110:])
E=D+"two.json"; open(E,"w").write('{"id":1}\n2\n\n3 "x"'); L=D+"lines.txt"; open(L,"w").write("a\nb\n\nc")
open(D+"in.json","w").write(big)
for a in (["-c",".id",E,L],["-c","[.,input_line_number,input_filename]",E,E],["-R",".x",L,E],["-R","[.,input_line_number,input_filename]",L,E],["-s",".x",E,E],["-n","input,input|.x",E],["-n","[inputs|input_line_number]",E,D+"in.json",E],["-n",".a,(1|.x)",E],["-c","[input_line_number,input_filename,(.id? //.)]",E,D+"in.json",E],["-n","input_filename"],["-Rs",".x",E],["-n","input.x"],["-n","[inputs]"],["-c","[.id,(input|.id)]",D+"in.json"],["-c","input|.id",D+"in.json"],["-c","first(inputs)|.id",D+"in.json"],["-n","reduce inputs as $x (0;.+$x.id)",D+"in.json"],["-c","def f: input; [.id,(f|.id)]",D+"in.json",D+"in.json"]):
    j,w=run(J,a,b"5 6\n7"),run(W,a,b"5 6\n7"); n+=1
    if j!=w: bad+=1; print("--",a,j[0],w[0],j[1][-200:],w[1][-200:],j[2][-200:],w[2][-200:])
print(n-bad,"of",n,"the same")
