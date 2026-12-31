import os,subprocess,sys,time,json
names='json base64 churn mapint sort heap quicksort sieve_50m vec_sum sum_proved'.split()
os.makedirs('out',exist_ok=True); here=os.getcwd()
os.makedirs('/tmp/grace_std_bench',exist_ok=True)
open('/tmp/grace_std_bench/payload.json','w').write('['+','.join('{"id":%d,"name":"user_%d","score":%d,"active":%s,"tags":["a","b"]}'%(i,i,i*37%10000,'true' if i%2==0 else 'false') for i in range(100000))+']')
T={'as is':{},'thp':{'GLIBC_TUNABLES':'glibc.malloc.hugetlb=1'},'keep':{'GLIBC_TUNABLES':'glibc.malloc.trim_threshold=4000000000:glibc.malloc.mmap_threshold=4000000000:glibc.malloc.top_pad=67108864'},'both':{'GLIBC_TUNABLES':'glibc.malloc.hugetlb=1:glibc.malloc.trim_threshold=4000000000:glibc.malloc.mmap_threshold=4000000000:glibc.malloc.top_pad=67108864'}}
print(open('/sys/kernel/mm/transparent_hugepage/enabled').read().strip())
E=dict(os.environ,WYVE_CPU='x86-64-v3',WYVE_SOURCES=here+'/next')
for n in names:
    subprocess.run([sys.argv[1],'exe','wyve/%s.wyv'%n,'-o','out/'+n],env=E,check=True)
    for t,e in T.items():
        best=None
        for _ in range(7):
            a=time.perf_counter(); p=subprocess.Popen(['out/'+n],stdout=subprocess.DEVNULL,env=dict(os.environ,**e)); _,_,u=os.wait4(p.pid,0); w=(time.perf_counter()-a)*1e3; p.returncode=0
            if best is None or w<best[0]: best=(w,u.ru_utime*1e3,u.ru_stime*1e3,u.ru_minflt,u.ru_maxrss//1024)
        print('LOOK %-11s %-6s wall %7.1f  user %7.1f  kernel %6.1f  faults %7d  peak %4d MB'%((n,t)+best),flush=True)
for n in ('base64','churn','mapint','json'):
    subprocess.run('sudo perf record -q -o p.data out/%s >/dev/null 2>&1; echo "PERF %s"; sudo perf report -i p.data --stdio --percent-limit 1.5 2>/dev/null | grep -vE "^#|^$" | head -16 | sed "s/^/PERF /"'%(n,n),shell=True)
