import tempfile,sys,runpy,hashlib,json,subprocess,shutil
from pathlib import Path
P=runpy.run_path('../../../hackios-xnu-kernel/devices/ace6/gpu/package-turnip-ios26.py')
src=Path('../storage14/ramboot-storage14')
out=Path('ramboot-touch19')
def sha(b):return hashlib.sha256(b).hexdigest()
subprocess.run(['shasum','-a','256','-c','SHA256SUMS'],cwd=src,check=True)
shutil.copytree(src,out,dirs_exist_ok=True)
payload=out/'ace6-24b156.xnup'
meta=payload.with_suffix('.xnup.json')
m=json.loads(meta.read_text())
old=P['payload_entries'](payload.read_bytes())
assert 'taps=1' in m['boot_args'].split()
img=out/'auxiliary.apfs'
assert img.read_bytes()==old['ramdisk']
with tempfile.TemporaryDirectory() as d:
 t=Path(d).resolve()
 def unpack(dest):
  dest.mkdir()
  P['extract_auxiliary'](img,dest)
  return {str(p.relative_to(dest)):(p.stat().st_mode,sha(p.read_bytes()) if p.is_file() else None) for p in dest.rglob('*')}
 tree=t/'tree'
 before=unpack(tree)
 assert 'taps.txt' not in before
 skel=tree/'etc/var.skel'
 data=skel.read_text()
 assert 'CoreDuet' not in data
 for folder in ('CoreDuet','CoreDuet/Knowledge'):
  data=data.rstrip('\n')+f'\nd\t755\t501\t501\t/private/var/mobile/Library/{folder}\n'
 skel.write_text(data)
 before['etc/var.skel']=(skel.stat().st_mode,sha(skel.read_bytes()))
 tap=Path('taps.txt').read_bytes()
 (tree/'taps.txt').write_bytes(tap)
 img.unlink()
 subprocess.run([sys.executable,P['APFS_TOOLS']/'mkapfs.py','-z','--plain','fw','-o',img,f'Hakios={tree}'],check=True)
 after=unpack(t/'verify')
 assert after.pop('taps.txt')[1]==sha(tap) and after==before
 k=t/'kernel'; k.write_bytes(old['kernel'])
 payload.unlink()
 subprocess.run([sys.executable,P['COMMON']/'arch/arm64/boot/mkpayload.py','-o',payload,'--cmdline',m['boot_args'],'--rdres',old['rdres'].rstrip(b'\0').decode(),f'kernel={k}',f'ramdisk={img}',f'identity={out}/identity.bin'],check=True)
 new=P['payload_entries'](payload.read_bytes())
 assert new==dict(old,ramdisk=img.read_bytes())
 m.update(payload_bytes=payload.stat().st_size,payload_sha256=sha(payload.read_bytes()),entry_sha256={k:sha(v) for k,v in new.items()},entry_bytes={k:len(v) for k,v in new.items()},tap_script_sha256=sha(tap),hardware_tested=False)
 meta.write_text(json.dumps(m,indent=2)+'\n')
 (out/'SHA256SUMS').write_text(''.join(sha(p.read_bytes())+'  '+p.name+'\n' for p in sorted(out.iterdir()) if p.name!='SHA256SUMS' and not p.name.startswith('.')))
