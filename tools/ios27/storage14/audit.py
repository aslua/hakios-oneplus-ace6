from pathlib import Path
import runpy,plistlib,gzip,hashlib,json,struct
base=Path('/tmp/ace273out')
P=runpy.run_path('/tmp/ace273/repo/hackios-xnu-kernel/devices/ace6/gpu/direct-metal/package27.py')['P']
for image,label in [(base/'base/system-24b156.apfs','System'),(Path('ramboot-storage14/auxiliary.apfs'),'Hakios')]:
 c=P['Container'](image)
 v=P['pick_volume'](c,label)
 path='/System/Library/xpc/launchd.plist' if label=='System' else '/xpc/launchd.plist'
 print(label,flush=True)
 if label=='System':
  for prog in ['keybagd','securityd']:
   try: print(prog,v.lookup('/usr/libexec/'+prog)[0])
   except Exception as e: print(e)
 try:cache=plistlib.loads(v.inode(v.lookup(path)[0]).contents())
 except Exception as e:print(e);continue
 jobs=cache['LaunchDaemons']
 for name in ['com.apple.securityd','com.apple.mobile.keybagd','com.apple.trustd']:
  j=next((x for x in jobs.values() if x.get('Label')==name),{})
  print(name, j.get('ProgramArguments',['missing'])[:1],j.get('Disabled'),len(j.get('MachServices',{})))
d=base/'deploy'
receipt=json.loads((d/'ufs-deployment-01.json').read_text())['darwin_var']
with gzip.open(d/'darwin-var-empty-apfs-512m.gz') as f:
 h=hashlib.sha256()
 for block in iter(lambda:f.read(4096),b''):
  h.update(block)
  if block[32:36]==b'APSB':print('APSB fs_flags',hex(struct.unpack_from('<Q',block,264)[0]))
 print('matches deployment',h.hexdigest()==receipt['sha256'],receipt['direct_readback_verified'])
stock='/System/Library/LaunchDaemons/com.apple.mobile.keybagd.plist'
assert jobs[stock]==plistlib.loads((base/'ios/rootfs'/stock[1:]).read_bytes())
print('stock keybagd job verified')
skel=v.inode(v.lookup('/etc/var.skel')[0]).contents().decode()
for line in skel.splitlines():
 if '/keybags' in line: print(line)
print('systembag.kb in var.skel', 'systembag.kb' in skel)
assert [s for s in skel.splitlines() if s.endswith('\t/private/var/Keychains')]==['d\t700\t64\t64\t/private/var/Keychains']
print('securityd directory 64:64 0700 verified')
assert 'OS_ACTIVITY_DT_MODE' not in jobs['/System/Library/LaunchDaemons/com.apple.securityd.plist']['EnvironmentVariables']
assert b'mobileactivationd' not in v.inode(v.lookup('/etc/inject.conf')[0]).contents()
print('No activation probe or securityd debug mode')
