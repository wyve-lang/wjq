"""17 programs in Wyve, Grace and Ichor on the same machine: builds them, checks each answer, and times them in turns."""
import ast,os,random,re,statistics as st,subprocess,sys,time,math,json
WY,GR,IC,G,I=map(os.path.abspath,sys.argv[1:6]); R=int(sys.argv[6]); os.makedirs('out',exist_ok=True)
src=open(G+'/bench/vs_ichor.py').read()
par=next(ast.literal_eval(n.value) for n in ast.parse(src).body if isinstance(n,(ast.Assign,ast.AnnAssign)) and 'GRACE_PARITY_SOURCES' in ast.unparse(n).split('=')[0])
for k,v in par.items(): open(f'out/{k}.grace','w').write(v)
g=lambda n:f'{G}/bench/grace/{n}.grace'; s=lambda n:f'{G}/bench/std_grace/{n}.grace'; p=lambda n:os.path.abspath(f'out/{n}.grace')
c=lambda n:f'bench/codegen/{n}.ichor'; t=lambda n:f'bench/std_ichor/{n}.ichor'
T=[('sieve_50m',g('sieve_50m'),c('sieve_50m'),'72619546875435'),('heap',s('heap'),t('heap'),'1701327552'),('spectral_norm',p('spectral_norm'),c('spectral_norm'),'1274224152'),
('quicksort',g('quicksort_2m'),c('quicksort'),'529663518'),('mapint',s('mapint'),t('mapint'),'1500006000000'),('json',s('json'),t('json'),'100000'),('crc32c',s('crc32c'),t('crc32c'),'2380675165'),
('churn',s('churn'),t('churn'),'248999187750'),('vec_sum',g('vec_sum'),c('vec_sum'),'248998078500'),('sort',s('sort'),t('sort'),'529663518'),('sum_proved',p('sum_proved'),c('sum_proved'),'12750000000'),
('base64',s('base64'),t('base64'),'33595392'),('sha256',s('sha256'),t('sha256'),'c46af5afefd58e2679edfeb6c3823706b8796e6494d8c9c76d3d8dfdde43fc11'),('collatz',g('collatz'),c('collatz'),'131434424'),
('mandelbrot',p('mandelbrot'),c('mandelbrot'),'329048732'),('tail_lcg',g('tail_lcg'),c('tailcall'),'1042931114'),('nbody',g('nbody'),c('nbody'),'-33815829')]
os.makedirs('/tmp/grace_std_bench',exist_ok=True)
open('/tmp/grace_std_bench/payload.json','w').write('['+','.join('{"id":%d,"name":"user_%d","score":%d,"active":%s,"tags":["a","b"]}'%(i,i,i*37%10000,'true' if i%2==0 else 'false') for i in range(100000))+']')
here=os.getcwd(); L=['wyve','wyve-v3','next-any','wyve-next','next-native','grace+chk','grace','ichor']; NX=os.path.abspath('wyve-src/build/wyvec'); E={'wyve-v3':{'WYVE_CPU':'x86-64-v3'},'wyve-next':{'WYVE_CPU':'x86-64-v3','WYVE_CACHE':here+'/cache-next'},'next-any':{'WYVE_CACHE':here+'/cache-next'},'next-native':{'WYVE_CPU':'native','WYVE_CACHE':here+'/cache-next'}}; W={}; J={}
def build(cmd,cwd,o,more={}):
    q=subprocess.run(cmd,cwd=cwd,env=dict(os.environ,**more),capture_output=True,text=True)
    if q.returncode or not os.path.exists(o): print('NO BUILD',cmd[1:4],(q.stdout+q.stderr)[-500:],flush=True); return None
    return o
def once(o):
    a=time.perf_counter(); q=subprocess.Popen([o],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL); out=q.stdout.read().decode().strip(); _,x,u=os.wait4(q.pid,0); q.returncode=x
    return (time.perf_counter()-a)*1e3,(u.ru_utime+u.ru_stime)*1e3,out,x
print(f"{'':14}"+''.join(f'{l:>11}' for l in L)+'   best    (wall ms; ! wrong answer)',flush=True)
for n,gs,is_,want in T:
    o={l:f'{here}/out/{n}-{l}' for l in L}
    B={'wyve':build([WY,'exe',f'wyve/{n}.wyv','-o',o['wyve']],here,o['wyve']),'grace':build([GR,'build',gs,'--release','-o',o['grace']],G,o['grace']),'grace+chk':build([GR,'build',gs,'--release','--checked-arith','-o',o['grace+chk']],G,o['grace+chk']),'ichor':build([IC,'build','--release',is_,'-o',o['ichor']],I,o['ichor'])}
    for l in E: B[l]=build([NX if 'next' in l else WY,'exe',f'wyve-next/{n}.wyv' if 'next' in l and os.path.exists(f'wyve-next/{n}.wyv') else f'wyve/{n}.wyv','-o',o[l]],here,o[l],E[l])
    print('ZMM',n,{l:subprocess.run(f"objdump -d {o[l]} | grep -c zmm",shell=True,capture_output=True,text=True).stdout.strip() for l in ('wyve-next','next-native','grace','ichor') if B.get(l)},flush=True)
    m={l:[] for l in L}; cpu={l:[] for l in L}; ok={}
    for r in range(R+1):
        q=[l for l in L if B[l]]; random.Random(f'{n}{r}').shuffle(q)
        for l in q:
            w,u,a,x=once(B[l]); w_=want if not(n=='nbody' and l[:5]=='grace') else '-338158298'
            ok[l]=ok.get(l,True) and a==w_
            if not ok[l] and r==0: print('  answer',n,l,repr(a[:80]),'status',x)
            if r: m[l].append(w); cpu[l].append(u)
    J[n]={l:dict(ms=st.median(m[l]),cpu=st.median(cpu[l]),ok=ok[l]) for l in L if m[l]}
    good={l:v['ms'] for l,v in J[n].items() if v['ok']}; b=min(good,key=good.get) if good else '-'; W[b]=W.get(b,0)+1
    print(f'{n:14}'+''.join(f"{(('%.2f'%J[n][l]['ms'])+('' if J[n][l]['ok'] else '!')) if l in J[n] else '-':>11}" for l in L)+f'   {b}   cpu '+' '.join('%.1f'%J[n][l]['cpu'] if l in J[n] else '-' for l in L),flush=True)
full=[n for n in J if len(J[n])==len(L) and all(v['ok'] for v in J[n].values())]
print('geomean of',len(full),{l:round(math.exp(sum(math.log(J[n][l]['ms']) for n in full)/len(full)),2) for l in L} if full else ''); print('wins',W); print('JSON17 '+json.dumps(J))
