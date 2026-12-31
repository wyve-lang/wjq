import os,subprocess,sys,time
os.makedirs('out',exist_ok=True); W=sys.argv[1]
for n in ('base64','json','mapint'):
  for cpu in ('','x86-64-v3'):
    E=dict(os.environ); 
    if cpu: E['WYVE_CPU']=cpu
    o='out/%s%s'%(n,'-v3' if cpu else ''); subprocess.run([W,'exe','wyve/%s.wyv'%n,'-o',o],env=E,check=True); best=None
    for _ in range(11):
        a=time.perf_counter(); p=subprocess.Popen([o],stdout=subprocess.DEVNULL); _,_,u=os.wait4(p.pid,0); w=(time.perf_counter()-a)*1e3; p.returncode=0
        if best is None or w<best[0]: best=(w,u.ru_utime*1e3,u.ru_stime*1e3,u.ru_minflt)
    print('LOOK %-14s wall %.1f user %.1f kernel %.1f faults %d'%((o,)+best),flush=True)
    subprocess.run('sudo perf record -F 20000 -q -o p.data %s >/dev/null 2>&1; sudo perf report -i p.data --stdio --percent-limit 1.5 2>/dev/null | grep -vE "^#|^$" | head -14 | sed "s/^/PERF /"; objdump -d --no-show-raw-insn %s > d.txt; for f in $(sudo perf report -i p.data --stdio --percent-limit 8 -F sym 2>/dev/null | grep -oE "[A-Z][A-Za-z_]+[^ ]*" | grep -vE "WYVP" | head -3); do sudo perf annotate -i p.data --stdio -s "$f" 2>/dev/null | grep -E "^ +[0-9]+\\.[0-9]+" | sort -rn | head -14 | sed "s/^/HOT /"; done'%(o,o),shell=True)
