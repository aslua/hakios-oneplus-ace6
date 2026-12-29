import json,sys,re,statistics
from pathlib import Path
root=Path(sys.argv[1])
lines=set()
for f in sorted(root.glob('runtime-log*.txt')):
    for line in f.read_text(errors='replace').splitlines():
        if line in lines:continue
        lines.add(line)
        if 'taps:' in line and 'hakios' in line:print(f.name,line[:160])
for name in ('SpringBoard','backboardd'):
    times={}
    for line in lines:
        m=re.search('queue24: '+name+r'\[(\d+)\] phase=(\w+) scheduled=(\d+) tick=(\d+)',line)
        if m:times.setdefault((m[1],int(m[3])),{})[m[2]]=int(m[4])
    print(name)
    for (pid,t),v in sorted(times.items()):
        if 'worker' in v and 'main' in v:
            print(pid,t,'queue delta (ticks)',v['main']-v['worker'])
frames=json.loads((root/'xnu-frames.json').read_text())
last=None
for f in frames:
    if last is None or f['sequence']!=last['sequence']+1:
        print()
    print('%d@%.3f:%s'%(f['sequence'],f['kernel_nanoseconds']/1e9,f['rgb565_sha256'][:4]),end=' ')
    last=f
print()
