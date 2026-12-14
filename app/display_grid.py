"""Fit the default view and support manual terminal zoom."""
import ctypes as ct
from ctypes import wintypes as wt
import os
import time
import sys

VIEW_COLS, VIEW_ROWS = 235, 56
HUD_ROWS = 8


def viewport(cols, rows, preset):
    height = rows - HUD_ROWS
    if preset:
        return min(cols, VIEW_COLS), min(height, VIEW_ROWS)
    return cols, height


def fits():
    cols, rows = os.get_terminal_size()
    return cols >= VIEW_COLS and rows >= VIEW_ROWS + HUD_ROWS



class Font(ct.Structure):
    _fields_ = [('size', wt.ULONG), ('index', wt.DWORD),
                ('width', wt.SHORT), ('height', wt.SHORT),
                ('family', wt.UINT), ('weight', wt.UINT), ('face', wt.WCHAR * 32)]


class Keyboard(ct.Structure):
    _fields_ = [('vk', wt.WORD), ('scan', wt.WORD), ('flags', wt.DWORD),
                ('time', wt.DWORD), ('extra', ct.c_size_t)]


class Input(ct.Structure):
    # INPUT reserves space for the larger MOUSEINPUT member of its union.
    _fields_ = [('kind', wt.DWORD), ('key', Keyboard), ('padding', ct.c_byte * 8)]


def send_keys(ui, events):
    records = (Input * len(events))(*(Input(1, Keyboard(vk, 0, flags)) for vk, flags in events))
    return ui.SendInput(len(events), records, ct.sizeof(Input)) == len(events)


class Display:
    def __init__(self, api, output):
        self.api, self.output = api, output
        self.ui = ct.windll.user32
        api.GetConsoleWindow.restype = wt.HWND
        self.window = wt.HWND(api.GetConsoleWindow())
        self.ui.GetForegroundWindow.restype = wt.HWND
        self.ui.GetAncestor.restype = wt.HWND
        # Shell-launched .cmd files can be delegated to Windows Terminal
        # without WT_SESSION. The console proxy's root owner is the real host.
        self.host = self.ui.GetAncestor(self.window, 3) if self.window else None
        host_class = self.window_class(self.host)
        self.terminal = host_class == 'CASCADIA_HOSTING_WINDOW_CLASS'
        self.default = None
        if not self.terminal:
            if self.window_class(self.window) == 'ConsoleWindowClass':
                self.default = self.font()
            elif os.getenv('WT_SESSION'):
                self.terminal = True
        self.changed = False

    def window_class(self, window):
        name = ct.create_unicode_buffer(128)
        if window:
            self.ui.GetClassNameW(window if isinstance(window, wt.HWND) else wt.HWND(window), name, len(name))
        return name.value

    def fit_view(self, reset=False):
        """Request space for the HUD too. Don't change terminal profiles."""
        if not reset and fits():
            return
        if not self.terminal:
            if reset:
                self.change('F7')
            for _ in range(12):
                if fits():
                    break
                before = os.get_terminal_size()
                self.change('F5')
                if before == os.get_terminal_size():
                    break
            return

        # A tab can share its window with other tabs or panes. Verify the
        # game's own title immediately before every automatic zoom step.
        if self.window_class(self.host) != 'CASCADIA_HOSTING_WINDOW_CLASS':
            return
        title = ct.create_unicode_buffer(32768)
        self.api.GetConsoleTitleW(title, len(title))
        token = f'DCSS 3D [{os.getpid()}]'
        def active():
            caption = ct.create_unicode_buffer(512)
            self.ui.GetWindowTextW(wt.HWND(self.host), caption, len(caption))
            return self.ui.GetForegroundWindow() == self.host and token in caption.value

        if not self.api.SetConsoleTitleW(token):
            return
        try:
            for _ in range(25):
                if active():
                    break
                time.sleep(.02)
            if not active():
                return
            if reset and self.terminal_change('F7'):
                time.sleep(.18)
            if not fits() and active() and not self.ui.IsZoomed(wt.HWND(self.host)):
                sys.stdout.write(f'\033[8;{VIEW_ROWS+HUD_ROWS};{VIEW_COLS}t')
                sys.stdout.flush()
                time.sleep(.3)
            for _ in range(10):
                if fits() or not active():
                    break
                before = os.get_terminal_size()
                if not self.terminal_change('F5'):
                    break
                for _ in range(20):
                    time.sleep(.025)
                    if os.get_terminal_size() != before:
                        time.sleep(.045)
                        break
                else:
                    break
        finally:
            self.api.SetConsoleTitleW(title.value)

    def terminal_change(self, key):
        # Both startup fitting and explicit hotkeys require a foreground terminal.
        # Never send a shortcut on exit, during redraw, or to a different app.
        window = self.ui.GetForegroundWindow()
        if self.window_class(window) != 'CASCADIA_HOSTING_WINDOW_CLASS':
            return False
        if self.window_class(self.host) == 'CASCADIA_HOSTING_WINDOW_CLASS' and window != self.host:
            return False
        if any(self.ui.GetAsyncKeyState(k) & 0x8000 for k in (16,17,18,91,92)):
            return False
        vk = {'F5': 0xbd, 'F6': 0xbb, 'F7': 0x30}[key]
        if self.ui.GetForegroundWindow() != window:
            return False
        return send_keys(self.ui, [(17,0), (vk,0), (vk,2), (17,2)])

    def font(self):
        font = Font(ct.sizeof(Font))
        if self.api.GetCurrentConsoleFontEx(self.output, False, ct.byref(font)):
            return font

    def change(self, key):
        if self.terminal:
            return self.terminal_change(key)
        old = self.font()
        bounds = wt.RECT()
        if not old or not self.default or not self.ui.GetWindowRect(self.window, ct.byref(bounds)):
            return
        maximized = self.ui.IsZoomed(self.window)
        target = Font.from_buffer_copy(self.default)
        if key != 'F7':
            target.height = max(8, min(64, old.height + (-2 if key == 'F5' else 2)))
            target.width = 0
        if target.height == old.height:
            return

        def apply(font):
            if not self.api.SetCurrentConsoleFontEx(self.output, False, ct.byref(font)):
                return
            # Conhost asynchronously resizes to preserve character count.
            # Restore pixel bounds so it recomputes columns and rows instead.
            time.sleep(.06)
            if maximized:
                self.ui.ShowWindow(self.window, 3)
            else:
                self.ui.SetWindowPos(self.window, None, bounds.left, bounds.top,
                                     bounds.right-bounds.left, bounds.bottom-bounds.top, 0x14)
            time.sleep(.035)

        self.changed = True
        apply(target)
        cols, rows = os.get_terminal_size()
        if key == "F6" and (cols < 90 or rows < 32):
            apply(old)
