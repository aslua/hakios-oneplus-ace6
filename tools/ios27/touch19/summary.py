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

ticket_pids=set()
migration_pids=set()
for f in p.glob('runtime-log*.txt'):
    data=f.read_text(errors='replace')
    ticket_pids.update(map(int,re.findall(r'mobileactivationd\[(\d+):\d+\] AMFDRDataApTicketPopulate: Unable to read AP Ticket',data)))
    for match in re.finditer(r'hakios: crash mobileactivation\[(\d+)\] signal 5 pc ([0-9a-f]+) [^\n]*\n(?:hakios:   x0 [^\n]*\n)hakios:   frame 0: ([0-9a-f]+)',data):
        pid,pc,caller=match.groups()
        # 24B156 main.cold.8 and its return address, with the same page-aligned load base.
        base=int(pc,16)-0x34c654
        if base%16384==0 and int(caller,16)-base==0x33c758:
            migration_pids.add(int(pid))
print('24B156 迁移失败路径 PID',sorted(migration_pids))
print('同一 PID 出现 AP Ticket 读取错误',sorted(ticket_pids & migration_pids))
print('未捕获 AP Ticket 错误的迁移失败 PID',sorted(migration_pids-ticket_pids))
for line in sorted(lines):
    if 'avail06 pid=' in line:
        print(line[line.index('avail06 pid='):])
for msg in ['does not support Data Protection','Could not open /private/var/keybags/systembag.kb: No such file or directory','Unable to load keybag with Crypto: -8']:
    if any(msg in line for line in lines):print('MKB_INIT:',msg)
print('数据库与服务状态（仅元数据）')
for line in sorted({s for s in lines if s.startswith('status12 ') and (' db inode=' in s or ' proc=securityd ' in s or ' path=/private/var/Keychains ' in s)},key=lambda s:int(re.search(r't=(\d+)',s)[1])):
    print(line)
print('数据库权限错误记录',sum('open(/private/var/Keychains/keychain-2.db) - Permission denied' in s for s in lines))
print('启动日志报告不支持 Data Protection',any('does not support Data Protection' in s for s in lines))
