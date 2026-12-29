"""24B156 Ace6 resident image with the stock keybag job and observed securityd account."""
from pathlib import Path
import sys

def fix_owner(data):
    path='/private/var/Keychains'
    old='d\t755\t501\t20\t'+path
    new='d\t700\t64\t64\t'+path
    lines=data.splitlines()
    matches=[i for i,line in enumerate(lines) if line.endswith('\t'+path)]
    if len(matches)!=1 or lines[matches[0]] not in (old,new):
        raise ValueError('Unexpected Keychains skeleton')
    lines[matches[0]]=new
    return '\n'.join(lines)+('\n' if data.endswith('\n') else '')

def main():
    path=Path(sys.argv[1])
    sys.path.insert(0,str(path.parent))
    sys.argv=sys.argv[1:]
    source=path.read_text()
    anchor='                restore_resident_locationd(jobs, original, volume)'
    if source.count(anchor)!=1:
        raise RuntimeError('Expected a single launchd cache stage')
    extra="""
                skel=tree/'etc/var.skel'
                skel.write_text(fix_owner(skel.read_text()))
                label='com.apple.mobile.keybagd'
                path='/System/Library/LaunchDaemons/'+label+'.plist'
                stock=plistlib.loads((original/path[1:]).read_bytes())
                require(stock['Label']==label and stock['ProgramArguments'][0]=='/usr/libexec/keybagd','unexpected job')
                require(volume.lookup('/usr/libexec/keybagd'),'missing keybagd')
                require(not any(j.get('Label')==label for j in jobs.values()),'duplicate keybagd')
                jobs[path]=stock
                label='org.ace6.storage-status'
                jobs['/System/Library/LaunchDaemons/'+label+'.plist']=dict(Label=label,RunAtLoad=True,
                    UserName='root',ProgramArguments=['/hakios/sbin/storage-status'],StandardErrorPath='/dev/console')
                shutil.copy2('/tmp/ace273out/storage-status',tree/'sbin/storage-status')
"""
    exec(compile(source.replace(anchor,anchor+extra),str(path),'exec'),
         dict(__file__=str(path),__name__='__main__',fix_owner=fix_owner))

if __name__=='__main__':
    main()
