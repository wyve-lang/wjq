"""python3 tests/orders.py ./wjq: whole numbers of many widths, sorted and grouped, beside jq"""
import subprocess,random,sys
random.seed(6); bad=N=0
for hi in (3,100,5000,70000,1<<21,1<<23,(1<<31)-2,1<<31,1<<33,1<<45,(1<<53)-5):
    for n in (2,65,300,20000):
        s=str([random.randrange(-hi//2,hi//2+1) for _ in range(n)])
        r=[subprocess.run([p,"-c","sort,([to_entries|sort_by(.value)[]|.key]),(group_by(.)|map(length)),unique,([.[]|{a:.,b:1}]|sort_by(.a)|map(.a)),min,max"],input=s.encode(),capture_output=True).stdout for p in("jq",sys.argv[1])]
        N+=1; bad+=r[0]!=r[1]
        if r[0]!=r[1]: print("differs",hi,n)
print(N-bad,"of",N,"the same")
