"""Per-user AppImage installation. No elevated access or default changes."""
from pathlib import Path
import hashlib,os,re,shutil,sys,tempfile
def replace(src,path,mode):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        temp=Path(f.name)
    try:
        if isinstance(src,str):temp.write_text(src)
        else:
            shutil.copyfile(src,temp)
            with src.open('rb') as a,temp.open('rb') as b:
                if hashlib.file_digest(a,'sha256').digest()!=hashlib.file_digest(b,'sha256').digest():raise OSError('Copy failed')
        temp.chmod(mode)
        os.replace(temp,path)
    finally:temp.unlink(missing_ok=True)
def install(source,home):
    dest=home/'Applications/Aegis.AppImage'
    share=Path(os.getenv('XDG_DATA_HOME') or home/'.local/share')
    if not share.is_absolute() or not all(re.fullmatch(r'[/A-Za-z0-9_. -]+',str(x)) for x in (dest,share)):
        raise ValueError('Unsupported launcher path')
    launcher=share/'applications/aegis.desktop'
    icon=share/'icons/aegis-browser.png'
    if source.resolve()!=dest.resolve():replace(source,dest,0o755)
    replace(Path(__file__).with_name('aegis.png'),icon,0o644)
    replace(f'[Desktop Entry]\nType=Application\nName=Aevora\nExec="{dest}" %u\nIcon={icon}\nTerminal=false\nCategories=Network;WebBrowser;\nMimeType=x-scheme-handler/https;x-scheme-handler/http;\n',launcher,0o644)
    print('Installed',dest)
if __name__=='__main__':install(Path(os.environ['APPIMAGE']),Path.home())
