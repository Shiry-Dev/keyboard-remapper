import json, platform, sys
from pathlib import Path
from engine import Engine
config = json.loads(Path(__file__).with_name('config.json').read_text())
if platform.system() == 'Windows':
    from windows import run
elif platform.system() == 'Linux':
    from linux import run
else:
    raise SystemExit('Unsupported OS')
run(config)
