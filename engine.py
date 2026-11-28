import time

class Engine:
    def __init__(self, config, emit):
        self.c, self.emit = config, emit
        self.pending, self.active, self.down = {}, {}, set()
        self.enabled = True
        self.layer = False
        self.toggle_key = False

    def promote(self, key):
        self.pending.pop(key)
        if key == self.c['layer_key']:
            self.layer = True
            self.active[key] = None
        else:
            target = self.c['mods'][key]
            self.active[key] = target
            self.emit(target, True)

    def tick(self):
        now = time.monotonic()
        for key, start in list(self.pending.items()):
            if now-start >= self.c['hold_ms']/1000:
                self.promote(key)

    def event(self, key, pressed):
        if pressed and key == 'f12' and self.down & {'left_ctrl','right_ctrl'} and self.down & {'left_alt','right_alt'}:
            if not self.toggle_key:
                self.toggle_key = True
                self.enabled = not self.enabled
            return
        if key == 'f12' and self.toggle_key:
            if not pressed: self.toggle_key = False
            return
        if pressed:
            if key in self.down:
                if key in self.active and self.active[key] is not None and key not in self.c['mods']:
                    self.emit(self.active[key], True)
                return
            self.down.add(key)
            if self.enabled:
                for p in list(self.pending): self.promote(p)
                if self.layer and key in self.c['navigation']:
                    target = self.c['navigation'][key]
                elif key in self.c['mods'] or key == self.c['layer_key']:
                    self.pending[key] = time.monotonic()
                    return
                else: target = key
            else: target = key
            self.active[key] = target
            self.emit(target, True)
        else:
            self.down.discard(key)
            if key in self.pending:
                self.pending.pop(key)
                self.emit(key, True); self.emit(key, False)
            elif key in self.active:
                target = self.active.pop(key)
                if target is None: self.layer = False
                else: self.emit(target, False)

    def close(self):
        for target in self.active.values():
            if target is not None: self.emit(target, False)
        self.active.clear(); self.pending.clear(); self.down.clear(); self.layer=False
