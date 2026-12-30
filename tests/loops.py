"""python3 tests/loops.py ./wjq SEED N: random foreach and reduce, joins, texts in JSON and entries, beside jq"""
import subprocess,random,sys,concurrent.futures as cf
W,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(seed); c=r.choice
src=lambda: c(["range(5)","range(.n)",".a[]",".[]?",".o[]","range(2;6)","range(0;6;2)","range(-1)",".a","(.a[]|select(.!=null))","range(\"x\")",".s[]","empty","(1,2)"])
one=lambda: c([".","$x",". + 1",".+$x","[.,$x]","$x|tostring","{a:$x}",".[0]?","($x|-.)","if $x==2 then error(\"no\") else . end","(.,$x)","empty","$x as $y|[$y,.]","1/0?","[$x,.]|tojson","null",".+($x|length)?"])
def f():
    k=r.randrange(8); ini=c(["0","null","[]","{}",".n","(0,1)","\"\"",".zz.y","error(\"i\")"])
    if k<4: return c(["[%s]","%s","[limit(4;%s)]","[%s]|length","last(%s)","first(%s)","[.a[]?|%s]"[:0] or "[%s]|tojson"])%(f"foreach {src()} as $x ({ini}; {one()}"+c([")",f"; {one()})",f"; {one()},{one()})"]))
    if k==4: return f"reduce {src()} as $x ({ini if ini != '(0,1)' else 0}; {one()})"      # with several, jq loses its input
    if k==5: return c([".a","[.s[]]","[.a[]|tojson]","[range(90)|tostring]",".w"])+"|join("+c(['","','""','", and so on, "','null','"é"','.[0]?'])+")"
    if k==6: return c([".","[.a,.s,.w]","[range(200)]","[.w[]|tojson]",".s"])+c(["|tojson","|tojson|fromjson","|tojson|length","|[tojson,tojson]|add","|tostring|fromjson","|@json","|tojson|tojson|fromjson|fromjson"])
    return c([".o",".e","[{key:.s[0],value:1}]","[{name:\"x\",value:.a},{k:\"y\",v:2},{key:null,name:\"q\"},{key:false}]","[{key:\"a\",value:1},{value:2,key:\"b\"},{key:\"a\",value:3}]","[{key:1,value:2}]","{}","[]"])+c(["|to_entries|from_entries","|with_entries(.value|=[.])","|from_entries","|to_entries","|with_entries(select(.key!=\"b\"))","|with_entries(.key|=ascii_upcase)"])
V=["0","1","-3","2.5","null","true","\"a\"","\"é\\n\"","\"q\\\"\"","[1,0]","{\"b\":0}","1.50","123456789","1234567890","\"\"",'"'+"long "*20+'"']
arr=lambda n: "["+",".join(c(V) for _ in range(n))+"]"
st=lambda n: "["+",".join(c(['"a"','"bc"','""','"é"','"\\u0001"','"'+"w"*61+'"','"'+"z"*70+'"','1','null']) for _ in range(n))+"]"
doc=lambda: '{"n":%s,"a":%s,"s":%s,"w":%s,"o":{"b":%s,"a":%s,"k":%s},"e":[{"key":"p","value":%s},{"key":"q","value":%s}]}'%(c(["3","0","\"no\"","2.5"]),arr(r.randrange(6)),st(r.randrange(5)),st(r.randrange(40)),*[c(V) for _ in range(5)])
cs=[(f(),"\n".join(doc() for _ in range(3))) for _ in range(N)]
def go(x):
    g=lambda p:(lambda q:(q.returncode,q.stdout,len(q.stderr.splitlines())))(subprocess.run([p,"-c",x[0]],input=x[1].encode(),capture_output=True)); return g("jq"),g(W)
bad=er=0
with cf.ThreadPoolExecutor(6) as p:
    for x,(j,w) in zip(cs,p.map(go,cs)):
        er+=j[0]!=0
        if j!=w:
            bad+=1
            if bad<9: print(x[0],j[0],w[0],j[2],w[2],[(a[:90],b[:90]) for a,b in zip(j[1].split(b"\n"),w[1].split(b"\n")) if a!=b][:1])
print(N-bad,"of",N,"the same,",er,"with an error")
