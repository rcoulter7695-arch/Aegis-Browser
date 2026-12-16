# Copyright © 2026 Randall Coulter — GPL-3.0
import runpy, sys, os
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
if os.geteuid()==0 or os.getenv('QTWEBENGINE_DISABLE_SANDBOX') or '--no-sandbox' in os.getenv('QTWEBENGINE_CHROMIUM_FLAGS',''):
    sys.exit('Use a regular account with sandboxing enabled.')
script={'--install':'install_linux.py','--self-test':'test.py','--update-filters':'update.py'}.get(next(iter(sys.argv[1:]),''),'aegis.py')
runpy.run_path(str(root/script),run_name='__main__')
