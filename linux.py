import select
import evdev
from evdev import ecodes as e
from engine import Engine
aliases={'left_meta':'LEFTMETA','right_meta':'RIGHTMETA','left_ctrl':'LEFTCTRL','right_ctrl':'RIGHTCTRL','left_alt':'LEFTALT','right_alt':'RIGHTALT','left_shift':'LEFTSHIFT','right_shift':'RIGHTSHIFT','page_up':'PAGEUP','page_down':'PAGEDOWN'}
names={v:k for k,v in aliases.items()}
def run(config):
    devices=[]
    for path in evdev.list_devices():
        d=evdev.InputDevice(path)
        if e.KEY_A in d.capabilities().get(e.EV_KEY,[]) and e.KEY_SPACE in d.capabilities().get(e.EV_KEY,[]): devices.append(d)
        else: d.close()
    if not devices: raise RuntimeError('No accessible keyboards')
    ui=evdev.UInput({e.EV_KEY:list(set(e.keys.keys()) & set(range(e.KEY_MAX+1)))},name='Python remapper')
    def emit(key, pressed):
        code=key if isinstance(key,int) else getattr(e,'KEY_'+aliases.get(key,key.upper()))
        ui.write(e.EV_KEY,code,int(pressed)); ui.syn()
    engine=Engine(config,emit)
    grabbed=[]
    try:
        for d in devices: d.grab(); grabbed.append(d)
        while True:
            engine.tick()
            for d in select.select(devices,[],[],0.01)[0]:
                for event in d.read():
                    if event.type!=e.EV_KEY: continue
                    raw=e.KEY.get(event.code,'')
                    if isinstance(raw,list): raw=raw[0]
                    name=raw.removeprefix('KEY_')
                    key=names.get(name,name.lower()) if name else event.code
                    engine.event(key,event.value!=0)
    finally:
        engine.close()
        for d in grabbed: d.ungrab()
        ui.close()
