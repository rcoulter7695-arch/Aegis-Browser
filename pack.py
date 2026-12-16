from pathlib import Path
with open('files.nsh','w') as out:
    for p in sorted(Path('win').rglob('*'),reverse=True):
        path=str(p.relative_to('win')).replace('/','\\')
        print(('RMDir' if p.is_dir() else 'Delete')+' "$INSTDIR\\'+path+'"',file=out)
