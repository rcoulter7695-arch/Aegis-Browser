# Copyright © 2026 Randall Coulter — GPL-3.0
import ctypes,os,runpy,traceback
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
try:
    qt=root/'PyQt6'/'Qt6'
    dll=os.add_dll_directory(str(qt/'bin'))
    os.environ['QT_PLUGIN_PATH']=str(qt/'plugins')
    os.environ['QTWEBENGINEPROCESS_PATH']=str(qt/'bin'/'QtWebEngineProcess.exe')
    os.environ['QTWEBENGINE_RESOURCES_PATH']=str(qt/'resources')
    os.environ['QTWEBENGINE_LOCALES_PATH']=str(qt/'translations'/'qtwebengine_locales')
    runpy.run_path(str(root/'aegis.py'),run_name='__main__')
except Exception:
    ctypes.windll.user32.MessageBoxW(0,traceback.format_exc(),"Aevora startup error",16)
