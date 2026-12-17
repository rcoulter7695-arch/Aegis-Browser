# Copyright © 2026 Randall Coulter — GPL-3.0
from pathlib import Path
import subprocess
import os, tempfile
from adblock import FilterSet, Engine

folder = Path.home()/'.local/share/aegis'
target = folder/'filters.txt'
if __name__ != '__main__' and not target.exists(): target=Path(__file__).with_name('filters.txt')

def compile_rules(data):
    rules = FilterSet()
    rules.add_filters(data.splitlines())
    return Engine(rules)

def refresh():
    folder.mkdir(parents=True, exist_ok=True)
    lists = []
    for name in ('easylist','easyprivacy'):
        print('Fetching',name,flush=True)
        data = subprocess.check_output([str(Path(os.environ["SystemRoot"])/"System32"/"curl.exe") if os.name=="nt" else "curl","-q","--fail","--silent","--show-error","--proto","=https","--max-time","60","--max-filesize","12000000",f"https://easylist.to/easylist/{name}.txt"])
        if len(data)<100000 or b"[Adblock" not in data[:100]:
            raise ValueError("Unexpected filter list")
        lists.append(data.decode("utf-8-sig"))
    combined = '\n'.join(lists)
    engine=compile_rules(combined)
    with tempfile.NamedTemporaryFile(dir=folder,delete=False,mode='w',encoding='utf8') as f:
        f.write(combined)
    os.replace(f.name,folder/"filters.txt")
    return engine

if __name__=="__main__":
    refresh()
    print('Filters ready. Restart Aevora to activate.')
