import os,subprocess,sys,time
os.makedirs('out',exist_ok=True); W=sys.argv[1]; E=dict(os.environ,WYVE_CPU='x86-64-v3')
for n in ('heap','sort','churn','mapint','spectral_norm','mandelbrot'):
    subprocess.run([W,'exe','wyve/%s.wyv'%n,'-o','out/'+n],env=E,check=True); best=None
    for _ in range(11):
        a=time.perf_counter(); p=subprocess.Popen(['out/'+n],stdout=subprocess.DEVNULL); _,_,u=os.wait4(p.pid,0); w=(time.perf_counter()-a)*1e3; p.returncode=0
        if best is None or w<best[0]: best=(w,u.ru_utime*1e3,u.ru_stime*1e3,u.ru_minflt)
    print('LOOK %-10s wall %.1f user %.1f kernel %.1f faults %d'%((n,)+best),flush=True)
    subprocess.run('sudo perf record -F 20000 -q -o p.data out/%s >/dev/null 2>&1; sudo perf report -i p.data --stdio --percent-limit 2 2>/dev/null | grep -vE "^#|^$" | head -12 | sed "s/^/PERF /"; sudo perf annotate -i p.data --stdio -s WYVProgram_main 2>/dev/null | grep -E "^ +[0-9]+\\.[0-9]+" | sort -rn | head -24 | sed "s/^/HOT /"'%n,shell=True)
