import re,json,sys,statistics
from pathlib import Path
p=Path(sys.argv[1])
records={}
seen=set()
for f in sorted(p.glob('runtime-log*.txt')):
 for line in f.read_text(errors='replace').splitlines():
  if line in seen:continue
  seen.add(line)
  if 'hakios26: taps:' in line:print(f.name,line)
  m=re.search(r'queue24: (SpringBoard|backboardd)\[(\d+)\] phase=(\w+) scheduled=(\d+) tick=(\d+)',line)
  if m: records.setdefault((m[1],m[2]),{}).setdefault(int(m[4]),{})[m[3]]=int(m[5])
print('finger0 events',sum('input:' in l and 'finger 0 ' in l for l in seen))
for label,rows in records.items():
 if 'init' not in rows.get(0,{}):continue
 base=rows[0]['init']
 hz=[(v['worker']-base)/sec for sec,v in rows.items() if sec>=13 and 'worker' in v]
 if not hz:continue
 rate=statistics.median(hz)
 pairs=[(sec,round((v['main']-v['worker'])*1000/rate,3)) for sec,v in sorted(rows.items()) if 'main' in v and 'worker' in v]
 print(label,'estimated ticks/s',int(rate),'paired schedule vs queue delay (ms)',pairs)
frames=json.loads((p/'xnu-frames.json').read_text())
print('frames',len(frames),'unique',len({f['rgb565_sha256'] for f in frames}),'late',frames[-1].get('late_flushes_total'))
print('sequence, kernel time, gap (ms), before and after same pixels')
for a,b in zip(frames,frames[1:]):
 delta=(b['kernel_nanoseconds']-a['kernel_nanoseconds'])/1e6
 if b['sequence']==a['sequence']+1 and delta>400:
  print(b['sequence'],round(b['kernel_nanoseconds']/1e9,3),round(delta,1),a['rgb565_sha256']==b['rgb565_sha256'])
