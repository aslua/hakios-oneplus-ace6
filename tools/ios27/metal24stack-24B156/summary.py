import sys,re,json
from pathlib import Path
p=Path(sys.argv[1])
lines=set()
for f in p.glob('runtime-log*.txt'):
    lines.update(f.read_text(errors='replace').splitlines())
for proc in ('SpringBoard','backboardd'):
    print(proc)
    for phase in ('init','worker','main','query','returned','exception'):
        hits={int(m[1]) for l in lines if (m:=re.search(r'queue24: '+proc+r'\[\d+\] phase='+phase+r' scheduled=(\d+)',l))}
        if hits: print(phase, len(hits), '最后计划时间', max(hits))
    devices={l.split('class=')[-1] for l in lines if 'metal24: '+proc+'[' in l and 'class=' in l}
    print('设备记录', sorted(devices) or '未采集到')
frames=p/'xnu-frames.json'
if frames.exists():
    data=json.loads(frames.read_text())
    print('采样帧数',len(data),'不同画面数',len({x['rgb565_sha256'] for x in data}))
samples={}
for line in lines:
    m=re.search(r'stack24: t=(\d+) (.+)',line)
    if m:
        samples.setdefault(int(m[1]),set()).add(m[2])
for sec,entries in sorted(samples.items()):
    for entry in sorted(entries):
        if entry.startswith('frames='):
            print(f'主线程采样 {sec}s',entry)
if not samples:
    print('未采集到主线程样本')

# Group whole stacks across overlapping USB snapshots. Keep the caller chain.
stacks = {}
for sec, entries in sorted(samples.items()):
    chain = tuple(sorted((int(m[1]), m[2].strip()) for entry in entries
                          if (m := re.fullmatch(r'#(\d+) (.+)', entry))))
    if chain:
        stacks.setdefault(chain, []).append(sec)
for chain, times in stacks.items():
    print('相同主线程调用栈，采样秒数', times)
    for index, frame in reversed(chain):
        print(f'  #{index} {frame}')

crashes = {}
for line in lines:
    match = re.search(r'hakios: crash (\S+)\[(\d+)\] signal (\d+) pc ([\da-f]+) ', line)
    if match:
        name, pid, signal, pc = match.groups()
        crashes.setdefault((name, int(signal)), set()).add((int(pid), pc))
for (name, signal), events in sorted(crashes.items()):
    if len(events) > 1 or name in ('SpringBoard', 'backboardd', 'mobileactivation'):
        print(f'{name} signal={signal} 去重崩溃记录={len(events)} PID及PC', sorted(events))
