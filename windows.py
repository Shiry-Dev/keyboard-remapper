import ctypes as c
from ctypes import wintypes as w
from engine import Engine

def run(config):
    u=c.WinDLL('user32',use_last_error=True); k=c.WinDLL('kernel32',use_last_error=True)
    ptr=c.c_size_t; result=c.c_ssize_t
    class KBD(c.Structure):
        _fields_=[('vk',w.DWORD),('scan',w.DWORD),('flags',w.DWORD),('time',w.DWORD),('extra',ptr)]
    class KI(c.Structure):
        _fields_=[('vk',w.WORD),('scan',w.WORD),('flags',w.DWORD),('time',w.DWORD),('extra',ptr)]
    class MI(c.Structure):
        _fields_=[('dx',w.LONG),('dy',w.LONG),('data',w.DWORD),('flags',w.DWORD),('time',w.DWORD),('extra',ptr)]
    class Union(c.Union): _fields_=[('ki',KI),('mi',MI)]
    class Input(c.Structure): _fields_=[('type',w.DWORD),('data',Union)]
    mapping={chr(i).lower():i for i in range(65,91)} | {str(i):48+i for i in range(10)} | {'enter':13,'backspace':8,'esc':27,'space':32,'semicolon':186,'comma':188,'dot':190,'slash':191,'left_meta':91,'right_meta':92,'left_ctrl':162,'right_ctrl':163,'left_alt':164,'right_alt':165,'left_shift':160,'right_shift':161,'left':37,'up':38,'right':39,'down':40,'home':36,'end':35,'page_up':33,'page_down':34,'delete':46,'f12':123}
    reverse={v:k for k,v in mapping.items()}; marker=0x524D4150
    u.SendInput.argtypes=[w.UINT,c.POINTER(Input),c.c_int]; u.SendInput.restype=w.UINT
    def emit(key,pressed):
        vk=key if isinstance(key,int) else mapping[key]
        flags=(0 if pressed else 2) | (1 if vk in {33,34,35,36,37,38,39,40,45,46,91,92,163,165} else 0)
        inp=Input(1,Union(ki=KI(vk,0,flags,0,marker)))
        u.SendInput(1,c.byref(inp),c.sizeof(inp))
    engine=Engine(config,emit)
    CALLBACK=c.WINFUNCTYPE(result,c.c_int,w.WPARAM,w.LPARAM)
    u.CallNextHookEx.argtypes=[w.HANDLE,c.c_int,w.WPARAM,w.LPARAM]; u.CallNextHookEx.restype=result
    @CALLBACK
    def hook(code,wp,lp):
        if code>=0:
            event=c.cast(lp,c.POINTER(KBD)).contents
            if not event.flags & 16:
                try: engine.event(reverse.get(event.vk,event.vk),not bool(event.flags & 128)); return 1
                except Exception: pass
        return u.CallNextHookEx(None,code,wp,lp)
    u.SetWindowsHookExW.argtypes=[c.c_int,CALLBACK,w.HINSTANCE,w.DWORD]; u.SetWindowsHookExW.restype=w.HANDLE
    k.GetModuleHandleW.argtypes=[w.LPCWSTR]; k.GetModuleHandleW.restype=w.HMODULE
    u.UnhookWindowsHookEx.argtypes=[w.HANDLE]
    u.SetTimer.argtypes=[w.HWND,ptr,w.UINT,c.c_void_p]; u.SetTimer.restype=ptr
    u.KillTimer.argtypes=[w.HWND,ptr]
    h=u.SetWindowsHookExW(13,hook,k.GetModuleHandleW(None),0)
    if not h: raise c.WinError(c.get_last_error())
    timer=u.SetTimer(None,0,10,None)
    try:
        msg=w.MSG()
        while u.GetMessageW(c.byref(msg),None,0,0)>0:
            if msg.message==0x113: engine.tick()
            else: u.TranslateMessage(c.byref(msg)); u.DispatchMessageW(c.byref(msg))
    finally:
        u.UnhookWindowsHookEx(h); u.KillTimer(None,timer); engine.close()
