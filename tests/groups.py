"""groups.py PROGRAM: filters on arrays and objects, each on many values, against the jq that is installed"""
import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
W=sys.argv[1]
V=['null','0','-0.0','3','"ab"','true','[]','{}','[3,1,2]','[1,2,3]','[3,2,1]','[1,1,1]','[null,true,"a",[1],{"a":1},2,nan]','{"a":1,"b":[2]}','{"b":2,"a":{"c":3}}','[[1,2],[3]]','[{"a":2,"b":1},{"a":1,"b":2},{"a":2,"b":3},{"b":4}]','[[2,1],[1],[1,0]]','["b","a","c","a"]','[0,-0.0,0]']
F=['-.','map(-.)','reverse','sort','[.[]]|reverse','[.[]]|sort,length','[.[]]|sort|reverse','[.[]?]|reverse|.,first','group_by(.a)','group_by(.)','sort_by(.a)','sort_by(.a,.b)','sort_by(.a;.b)?','min_by(.a)','max_by(.a)','unique_by(.a)','unique_by(length)','unique','min,max','last(.[])','last(.[]|.a)','last(.[]?|select(.a?))','last(.[]|select(false))','last(range(3))','last(range(5;0;-2))','last(range(0))','last(empty)','last(range(3)|error)','[last(.[]?),1]','last(last(.[]))','[.[]|[.]]','[.[]|.a]','[.[]?|.a?]','map([.])|map(.[0])','[range(length)]','[range(length)|.*2]|reverse','[range(3)]|reverse as [$a]|$a','[.[]] as $x|$x|reverse,$x','[[.[]?]|reverse,.]','path(last(.[]))','path(last(.[]?|.a?))','last(.[])=9','last|=5','to_entries?','group_by(.a)|map(length)','[.[]?]|group_by(type)','map(.a)|sort','add','any,all','[limit(2;.[]?)]','first(.[]?)','reduce .[] as $x (0;$x)','[foreach .[]? as $x (0;.+1)]','sort_by(-.a?)','sort_by(error("x"))','group_by(empty)','sort_by(empty)','min_by(empty)','[.[]|empty]','transpose?','flatten?','[splits("a")?]','del(.[0])?','. as [$a,$b]|[$b,$a]','input_line_number','range(.)?','[range(.;5)]?','[range(1;.)]?']
def one(a):
    v,f=a
    r=[]
    for p in ("jq",W):
        q=subprocess.run([p,"-c",f],input=v.encode(),capture_output=True); r.append((q.returncode,q.stdout,q.stderr.replace(b"wjq",b"jq")))
    return a,r
with ThreadPoolExecutor(6) as p: R=list(p.map(one,[(v,f) for v in V for f in F]))
D=[x for x in R if x[1][0]!=x[1][1]]
E_=[x for x in D if x[1][0][:2]!=x[1][1][:2]]
for a,(j,w) in E_[:12]: print("--",a,j,w)
for a,(j,w) in [x for x in D if x not in E_][:4]: print("text",a,j[2][-90:],w[2][-90:])
print(len(R)-len(D),"of",len(R),"the same;",len(E_),"with another result")
