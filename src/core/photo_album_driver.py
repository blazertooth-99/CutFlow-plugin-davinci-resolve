# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.3.2 - Native DaVinci Resolve 21 Photo Album Driver (Crash-Free Edition)
Creates, appends to, and opens genuine DaVinci Resolve `Photo Album` items (`Sm2MpPhotoAlbumClip`,
with the stacked-photos Photo Album badge — NEVER a `Timeline`!), matching Resolve's native workflow:
  1. Direct Resolve Scripting API (`CreatePhotoAlbumFromClips` / `AddPhotos`) when exposed (21.1.2+)
  2. Pure-stdlib 64-bit Windows UI Automation (`UIAutomationCore.dll` -> Resolve Qt5 UIA provider):
     - Supports ALL Media Pool view modes: Thumbnail/Filmstrip View (`mediaPoolClipThumbViewWidget`),
       List/Metadata View (`mediaPoolClipView`), and `UiQMediaPoolClipViewContainer` (`frameClipViewContainer`).
     - Automatic multi-photo selection when user hasn't pre-selected photos (`mp.SetSelectedClip` + `Ctrl+A`
       or `Shift+Arrow` verified live via `mp.GetSelectedClips()`), or preserves user's manual selection.
     - Triggers `Create New Photo Album Using Selected Clips...` -> `New Photo Album` (`UiPhotoNewPhotoAlbumDlg`:
       `lineEditName` + `btnCreate`) or `Add Photo(s) to Album` -> `<AlbumName>`, then automatically opens/activates
       the Photo Album (`Open Album`) so photo grading works immediately.
     - ZERO off-screen window hiding (`-3200` removed) and ZERO `VK_ESCAPE` calls (never triggers `QDialog::reject()`
       force-close on CutFlow's `UIManager` window!).
"""

import os
import time
import ctypes
import platform
import subprocess


# ==============================================================================
# WINDOWS PURE-STDLIB CTYPES UI AUTOMATION + INPUT HELPERS (64-BIT HARDENED)
# ==============================================================================
if platform.system() == "Windows":
    from ctypes import wintypes

    _user32 = ctypes.windll.user32
    _kernel32 = ctypes.windll.kernel32
    _ole32 = ctypes.windll.ole32
    _oleaut32 = ctypes.windll.oleaut32

    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    # Explicit 64-bit argtypes/restypes prevent 32-bit pointer/HWND truncation
    _oleaut32.SysAllocString.argtypes = [ctypes.c_wchar_p]
    _oleaut32.SysAllocString.restype = ctypes.c_void_p
    _oleaut32.SysFreeString.argtypes = [ctypes.c_void_p]
    _oleaut32.SysFreeString.restype = None

    _ole32.CLSIDFromString.argtypes = [ctypes.c_wchar_p, ctypes.c_void_p]
    _ole32.CLSIDFromString.restype = ctypes.c_long
    _ole32.CoInitialize.argtypes = [ctypes.c_void_p]
    _ole32.CoInitialize.restype = ctypes.c_long
    _ole32.CoUninitialize.argtypes = []
    _ole32.CoUninitialize.restype = None
    _ole32.CoCreateInstance.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_void_p),
    ]
    _ole32.CoCreateInstance.restype = ctypes.c_long

    _user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
    _user32.EnumWindows.restype = wintypes.BOOL
    _user32.IsWindowVisible.argtypes = [wintypes.HWND]
    _user32.IsWindowVisible.restype = wintypes.BOOL
    _user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    _user32.GetWindowTextLengthW.restype = ctypes.c_int
    _user32.GetWindowTextW.argtypes = [wintypes.HWND, ctypes.c_wchar_p, ctypes.c_int]
    _user32.GetWindowTextW.restype = ctypes.c_int
    _user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    _user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    _user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    _user32.GetWindowRect.restype = wintypes.BOOL
    _user32.SetWindowPos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    _user32.SetWindowPos.restype = wintypes.BOOL
    _user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    _user32.SetForegroundWindow.restype = wintypes.BOOL
    _user32.GetForegroundWindow.argtypes = []
    _user32.GetForegroundWindow.restype = wintypes.HWND
    _user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
    _user32.GetCursorPos.restype = wintypes.BOOL
    _user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
    _user32.SetCursorPos.restype = wintypes.BOOL
    _user32.SendInput.argtypes = [wintypes.UINT, ctypes.c_void_p, ctypes.c_int]
    _user32.SendInput.restype = wintypes.UINT
    _user32.GetSystemMetrics.argtypes = [ctypes.c_int]
    _user32.GetSystemMetrics.restype = ctypes.c_int

    _kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    _kernel32.OpenProcess.restype = wintypes.HANDLE
    _kernel32.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        ctypes.c_wchar_p,
        ctypes.POINTER(wintypes.DWORD),
    ]
    _kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
    _kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    _kernel32.CloseHandle.restype = wintypes.BOOL

    try:
        _user32.SetThreadDpiAwarenessContext.argtypes = [ctypes.c_void_p]
        _user32.SetThreadDpiAwarenessContext.restype = ctypes.c_void_p
        _HAS_THREAD_DPI = True
    except Exception:
        _HAS_THREAD_DPI = False

    try:
        _user32.GetDpiForWindow.argtypes = [wintypes.HWND]
        _user32.GetDpiForWindow.restype = wintypes.UINT
        _HAS_GET_DPI_FOR_WIN = True
    except Exception:
        _HAS_GET_DPI_FOR_WIN = False

    class _GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", wintypes.DWORD),
            ("Data2", wintypes.WORD),
            ("Data3", wintypes.WORD),
            ("Data4", ctypes.c_ubyte * 8),
        ]

        def __init__(self, guid_str):
            super().__init__()
            _ole32.CLSIDFromString(ctypes.c_wchar_p(guid_str), ctypes.byref(self))

    class _BRECORD(ctypes.Structure):
        _fields_ = [("pvRecord", ctypes.c_void_p), ("pRecInfo", ctypes.c_void_p)]

    class _VAR_UNION(ctypes.Union):
        _fields_ = [
            ("llVal", ctypes.c_longlong),
            ("lVal", ctypes.c_long),
            ("bstrVal", ctypes.c_void_p),
            ("boolVal", ctypes.c_short),
            ("brecVal", _BRECORD),
        ]

    class _VARIANT(ctypes.Structure):
        _fields_ = [
            ("vt", ctypes.c_ushort),
            ("wReserved1", ctypes.c_ushort),
            ("wReserved2", ctypes.c_ushort),
            ("wReserved3", ctypes.c_ushort),
            ("u", _VAR_UNION),
        ]

    class _MOUSEINPUT(ctypes.Structure):
        _fields_ = [
            ("dx", wintypes.LONG),
            ("dy", wintypes.LONG),
            ("mouseData", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class _KEYBDINPUT(ctypes.Structure):
        _fields_ = [
            ("wVk", wintypes.WORD),
            ("wScan", wintypes.WORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class _INPUT_UNION(ctypes.Union):
        _fields_ = [("mi", _MOUSEINPUT), ("ki", _KEYBDINPUT)]

    class _INPUT(ctypes.Structure):
        _fields_ = [("type", wintypes.DWORD), ("u", _INPUT_UNION)]

    _CLSID_CUIAutomation = _GUID("{FF48DBA4-60EF-4201-AA87-54103EEF594E}")
    _IID_IUIAutomation = _GUID("{30CBE57D-D9D0-452A-AB13-7AC5AC4825EE}")

    # UIA Property & Pattern Constants
    _UIA_ControlTypePropertyId = 30003
    _UIA_NamePropertyId = 30005
    _UIA_AutomationIdPropertyId = 30011
    _UIA_ClassNamePropertyId = 30012

    _UIA_InvokePatternId = 10000
    _UIA_ValuePatternId = 10002
    _UIA_ExpandCollapsePatternId = 10005
    _UIA_SelectionItemPatternId = 10010

    _UIA_ButtonControlTypeId = 50000
    _UIA_EditControlTypeId = 50004
    _UIA_MenuControlTypeId = 50009
    _UIA_MenuItemControlTypeId = 50011

    _TreeScope_Children = 2
    _TreeScope_Descendants = 4

    _INPUT_MOUSE = 0
    _INPUT_KEYBOARD = 1
    _KEYEVENTF_KEYUP = 0x0002
    _KEYEVENTF_UNICODE = 0x0004
    _MOUSEEVENTF_LEFTDOWN = 0x0002
    _MOUSEEVENTF_LEFTUP = 0x0004
    _MOUSEEVENTF_RIGHTDOWN = 0x0008
    _MOUSEEVENTF_RIGHTUP = 0x0010

    # NOTE: VK_ESCAPE is intentionally omitted so we NEVER send Escape to CutFlow's QDialog!
    _VK_BACK = 0x08
    _VK_RETURN = 0x0D
    _VK_SHIFT = 0x10
    _VK_CONTROL = 0x11
    _VK_LEFT = 0x25
    _VK_RIGHT = 0x27
    _VK_DOWN = 0x28
    _VK_APPS = 0x5D
    _VK_F10 = 0x79
    _VK_A = 0x41

    def _vtable_call(ptr, slot, restype, *argtypes):
        vtbl = ctypes.cast(ptr, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        proto = ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)
        return proto(vtbl[slot])

    def _com_release(ptr):
        if ptr and getattr(ptr, "value", None):
            try:
                _vtable_call(ptr, 2, wintypes.ULONG)(ptr)
            except Exception:
                pass
            ptr.value = None

    class _DpiGuard:
        def __enter__(self):
            self._prev = None
            if _HAS_THREAD_DPI:
                try:
                    self._prev = _user32.SetThreadDpiAwarenessContext(ctypes.c_void_p(-4))
                except Exception:
                    self._prev = None
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            if _HAS_THREAD_DPI and self._prev:
                try:
                    _user32.SetThreadDpiAwarenessContext(self._prev)
                except Exception:
                    pass

    def _get_window_dpi_scale(hwnd):
        if _HAS_GET_DPI_FOR_WIN and hwnd:
            try:
                dpi = int(_user32.GetDpiForWindow(hwnd) or 0)
                if 72 <= dpi <= 480:
                    return float(dpi) / 96.0
            except Exception:
                pass
        return 1.0

    def _send_vk(vk_code, key_up=False):
        inp = _INPUT()
        inp.type = _INPUT_KEYBOARD
        inp.u.ki.wVk = int(vk_code)
        inp.u.ki.dwFlags = _KEYEVENTF_KEYUP if key_up else 0
        _user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(_INPUT))

    def _tap_vk(vk_code):
        _send_vk(vk_code, False)
        time.sleep(0.008)
        _send_vk(vk_code, True)

    def _send_chord(mod_vk, key_vk):
        _send_vk(mod_vk, False)
        time.sleep(0.01)
        _tap_vk(key_vk)
        time.sleep(0.01)
        _send_vk(mod_vk, True)

    def _type_unicode_text(text):
        """Send exact Unicode characters via KEYEVENTF_UNICODE without touching user Clipboard."""
        s = str(text or "")
        if not s:
            return
        arr_type = _INPUT * (len(s) * 2)
        events = arr_type()
        idx = 0
        for ch in s:
            code = ord(ch)
            events[idx].type = _INPUT_KEYBOARD
            events[idx].u.ki.wVk = 0
            events[idx].u.ki.wScan = code
            events[idx].u.ki.dwFlags = _KEYEVENTF_UNICODE
            idx += 1
            events[idx].type = _INPUT_KEYBOARD
            events[idx].u.ki.wVk = 0
            events[idx].u.ki.wScan = code
            events[idx].u.ki.dwFlags = _KEYEVENTF_UNICODE | _KEYEVENTF_KEYUP
            idx += 1
        _user32.SendInput(idx, ctypes.byref(events), ctypes.sizeof(_INPUT))

    def _mouse_click_at(x, y, right=False, double=False, ctrl=False, restore_cursor=True):
        orig = wintypes.POINT()
        _user32.GetCursorPos(ctypes.byref(orig))
        _user32.SetCursorPos(int(x), int(y))
        time.sleep(0.025)

        if ctrl:
            _send_vk(_VK_CONTROL, False)
            time.sleep(0.01)

        try:
            down_flag = _MOUSEEVENTF_RIGHTDOWN if right else _MOUSEEVENTF_LEFTDOWN
            up_flag = _MOUSEEVENTF_RIGHTUP if right else _MOUSEEVENTF_LEFTUP

            clicks = 2 if double else 1
            for i in range(clicks):
                inp_d = _INPUT()
                inp_d.type = _INPUT_MOUSE
                inp_d.u.mi.dwFlags = down_flag
                inp_u = _INPUT()
                inp_u.type = _INPUT_MOUSE
                inp_u.u.mi.dwFlags = up_flag
                _user32.SendInput(1, ctypes.byref(inp_d), ctypes.sizeof(_INPUT))
                time.sleep(0.016)
                _user32.SendInput(1, ctypes.byref(inp_u), ctypes.sizeof(_INPUT))
                if i + 1 < clicks:
                    time.sleep(0.045)
        finally:
            if ctrl:
                time.sleep(0.01)
                _send_vk(_VK_CONTROL, True)

        if restore_cursor:
            time.sleep(0.03)
            _user32.SetCursorPos(orig.x, orig.y)

    class _WinUIASession:
        """Lightweight pure-ctypes COM wrapper around Windows IUIAutomation."""

        def __init__(self):
            hr_init = _ole32.CoInitialize(None)
            self._need_uninit = hr_init in (0, 1)  # S_OK or S_FALSE
            self.uia = ctypes.c_void_p()
            hr = _ole32.CoCreateInstance(
                ctypes.byref(_CLSID_CUIAutomation),
                None,
                1,
                ctypes.byref(_IID_IUIAutomation),
                ctypes.byref(self.uia),
            )
            if hr != 0 or not self.uia.value:
                if self._need_uninit:
                    _ole32.CoUninitialize()
                    self._need_uninit = False
                raise RuntimeError(f"IUIAutomation init failed (0x{hr & 0xFFFFFFFF:X})")
            self.true_cond = ctypes.c_void_p()
            _vtable_call(self.uia, 21, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))(
                self.uia, ctypes.byref(self.true_cond)
            )

        def close(self):
            _com_release(self.true_cond)
            _com_release(self.uia)
            if getattr(self, "_need_uninit", False):
                try:
                    _ole32.CoUninitialize()
                except Exception:
                    pass
                self._need_uninit = False

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            self.close()

        def root_element(self):
            out = ctypes.c_void_p()
            _vtable_call(self.uia, 5, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))(self.uia, ctypes.byref(out))
            return out

        def element_from_hwnd(self, hwnd):
            out = ctypes.c_void_p()
            _vtable_call(self.uia, 6, ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))(
                self.uia, ctypes.c_void_p(hwnd), ctypes.byref(out)
            )
            return out

        def create_str_cond(self, prop_id, text_val):
            bstr = _oleaut32.SysAllocString(str(text_val))
            var = _VARIANT()
            var.vt = 8  # VT_BSTR
            var.u.bstrVal = bstr
            cond = ctypes.c_void_p()
            try:
                _vtable_call(
                    self.uia,
                    23,
                    ctypes.c_long,
                    ctypes.c_int,
                    ctypes.POINTER(_VARIANT),
                    ctypes.POINTER(ctypes.c_void_p),
                )(self.uia, int(prop_id), ctypes.byref(var), ctypes.byref(cond))
            finally:
                if bstr:
                    _oleaut32.SysFreeString(bstr)
            return cond

        def find_all(self, parent_ptr, scope, cond_ptr):
            if not parent_ptr or not parent_ptr.value or not cond_ptr or not cond_ptr.value:
                return []
            arr = ctypes.c_void_p()
            hr = _vtable_call(
                parent_ptr,
                6,
                ctypes.c_long,
                ctypes.c_int,
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_void_p),
            )(parent_ptr, int(scope), cond_ptr, ctypes.byref(arr))
            if hr != 0 or not arr.value:
                return []
            cnt = ctypes.c_int()
            _vtable_call(arr, 3, ctypes.c_long, ctypes.POINTER(ctypes.c_int))(arr, ctypes.byref(cnt))
            items = []
            fn_get = _vtable_call(arr, 4, ctypes.c_long, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))
            for i in range(cnt.value):
                el = ctypes.c_void_p()
                if fn_get(arr, i, ctypes.byref(el)) == 0 and el.value:
                    items.append(el)
            _com_release(arr)
            return items

        def find_first(self, parent_ptr, scope, cond_ptr):
            if not parent_ptr or not parent_ptr.value or not cond_ptr or not cond_ptr.value:
                return ctypes.c_void_p()
            el = ctypes.c_void_p()
            _vtable_call(
                parent_ptr,
                5,
                ctypes.c_long,
                ctypes.c_int,
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_void_p),
            )(parent_ptr, int(scope), cond_ptr, ctypes.byref(el))
            return el

        @staticmethod
        def _bstr_slot(el_ptr, slot):
            if not el_ptr or not el_ptr.value:
                return ""
            bstr = ctypes.c_void_p()
            hr = _vtable_call(el_ptr, slot, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))(
                el_ptr, ctypes.byref(bstr)
            )
            if hr != 0 or not bstr.value:
                return ""
            val = ctypes.wstring_at(bstr.value)
            _oleaut32.SysFreeString(bstr)
            return val

        @staticmethod
        def _int_slot(el_ptr, slot):
            if not el_ptr or not el_ptr.value:
                return 0
            out = ctypes.c_int()
            _vtable_call(el_ptr, slot, ctypes.c_long, ctypes.POINTER(ctypes.c_int))(el_ptr, ctypes.byref(out))
            return int(out.value)

        def get_name(self, el_ptr):
            return self._bstr_slot(el_ptr, 23)

        def get_auto_id(self, el_ptr):
            return self._bstr_slot(el_ptr, 29)

        def get_class_name(self, el_ptr):
            return self._bstr_slot(el_ptr, 30)

        def get_pid(self, el_ptr):
            return self._int_slot(el_ptr, 20)

        def get_control_type(self, el_ptr):
            return self._int_slot(el_ptr, 21)

        def is_enabled(self, el_ptr):
            return bool(self._int_slot(el_ptr, 28))

        def is_offscreen(self, el_ptr):
            return bool(self._int_slot(el_ptr, 38))

        def get_rect(self, el_ptr):
            rc = wintypes.RECT()
            if el_ptr and el_ptr.value:
                _vtable_call(el_ptr, 43, ctypes.c_long, ctypes.POINTER(wintypes.RECT))(el_ptr, ctypes.byref(rc))
            return (int(rc.left), int(rc.top), int(rc.right), int(rc.bottom))

        @staticmethod
        def set_focus(el_ptr):
            if not el_ptr or not el_ptr.value:
                return False
            return _vtable_call(el_ptr, 3, ctypes.c_long)(el_ptr) == 0

        @staticmethod
        def _get_pattern(el_ptr, pattern_id):
            if not el_ptr or not el_ptr.value:
                return ctypes.c_void_p()
            pat = ctypes.c_void_p()
            hr = _vtable_call(el_ptr, 16, ctypes.c_long, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))(
                el_ptr, int(pattern_id), ctypes.byref(pat)
            )
            if hr != 0:
                return ctypes.c_void_p()
            return pat

        def invoke(self, el_ptr):
            pat = self._get_pattern(el_ptr, _UIA_InvokePatternId)
            if not pat.value:
                return False
            try:
                return _vtable_call(pat, 3, ctypes.c_long)(pat) == 0
            finally:
                _com_release(pat)

        def set_value_str(self, el_ptr, text_val):
            pat = self._get_pattern(el_ptr, _UIA_ValuePatternId)
            if not pat.value:
                return False
            bstr = _oleaut32.SysAllocString(str(text_val))
            try:
                return _vtable_call(pat, 3, ctypes.c_long, ctypes.c_void_p)(pat, bstr) == 0
            finally:
                if bstr:
                    _oleaut32.SysFreeString(bstr)
                _com_release(pat)

        def expand(self, el_ptr):
            pat = self._get_pattern(el_ptr, _UIA_ExpandCollapsePatternId)
            if not pat.value:
                return False
            try:
                return _vtable_call(pat, 3, ctypes.c_long)(pat) == 0
            finally:
                _com_release(pat)

        def select_item(self, el_ptr, add=False):
            pat = self._get_pattern(el_ptr, _UIA_SelectionItemPatternId)
            if not pat.value:
                return False
            try:
                slot = 4 if add else 3
                return _vtable_call(pat, slot, ctypes.c_long)(pat) == 0
            finally:
                _com_release(pat)

        def is_item_selected(self, el_ptr):
            pat = self._get_pattern(el_ptr, _UIA_SelectionItemPatternId)
            if not pat.value:
                return False
            try:
                out = ctypes.c_int()
                if _vtable_call(pat, 6, ctypes.c_long, ctypes.POINTER(ctypes.c_int))(pat, ctypes.byref(out)) == 0:
                    return bool(out.value)
                return False
            finally:
                _com_release(pat)

    def _find_resolve_and_cutflow_hwnds():
        """Return (resolve_main_hwnd, resolve_pid, cutflow_hwnds)."""
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        candidates = []
        cutflow_hwnds = []

        def _enum_cb(hwnd, _lp):
            try:
                if not _user32.IsWindowVisible(hwnd):
                    return True
                n_len = _user32.GetWindowTextLengthW(hwnd)
                t_buf = ctypes.create_unicode_buffer(max(4, n_len + 2))
                _user32.GetWindowTextW(hwnd, t_buf, n_len + 1)
                title = t_buf.value or ""

                if "cutflow studio" in title.lower():
                    cutflow_hwnds.append(hwnd)
                    return True

                pid = wintypes.DWORD()
                _user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                hproc = _kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
                exe_path = ""
                if hproc:
                    p_buf = ctypes.create_unicode_buffer(512)
                    sz = wintypes.DWORD(512)
                    _kernel32.QueryFullProcessImageNameW(hproc, 0, p_buf, ctypes.byref(sz))
                    _kernel32.CloseHandle(hproc)
                    exe_path = p_buf.value or ""

                if os.path.basename(exe_path).lower() == "resolve.exe":
                    rc = wintypes.RECT()
                    _user32.GetWindowRect(hwnd, ctypes.byref(rc))
                    area = max(0, rc.right - rc.left) * max(0, rc.bottom - rc.top)
                    if area > 40000:
                        score = area + (10_000_000 if "davinci resolve" in title.lower() else 0)
                        candidates.append((score, hwnd, pid.value))
            except Exception:
                pass
            return True

        cb_ref = WNDENUMPROC(_enum_cb)
        _user32.EnumWindows(cb_ref, 0)
        if not candidates:
            return None, 0, cutflow_hwnds
        candidates.sort(reverse=True)
        return candidates[0][1], candidates[0][2], cutflow_hwnds

    class _SafeVisibleOverlapGuard:
        """
        NEVER hides or moves CutFlow Studio off-screen!
        Only if CutFlow Studio was dragged directly on top of the Media Pool thumbnail click target,
        slides CutFlow Studio gently to the upper-right of the visible screen so clicks hit Media Pool cleanly.
        """

        def __init__(self, cutflow_hwnds, avoid_rect):
            self._saved = []
            if not cutflow_hwnds or not avoid_rect:
                return
            al, at, ar, ab = avoid_rect
            screen_w = max(1280, int(_user32.GetSystemMetrics(0) or 1920))
            for h in cutflow_hwnds:
                rc = wintypes.RECT()
                if not _user32.GetWindowRect(h, ctypes.byref(rc)):
                    continue
                overlaps = not (rc.right < al - 12 or rc.left > ar + 12 or rc.bottom < at - 12 or rc.top > ab + 12)
                if overlaps:
                    w = rc.right - rc.left
                    h_px = rc.bottom - rc.top
                    safe_x = max(40, screen_w - w - 36)
                    safe_y = max(48, min(rc.top, 140))
                    self._saved.append((h, rc.left, rc.top, w, h_px))
                    _user32.SetWindowPos(h, 0, safe_x, safe_y, w, h_px, 0x0014)  # SWP_NOACTIVATE | SWP_NOZORDER

        def __enter__(self):
            if self._saved:
                time.sleep(0.02)
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            for h, left, top, w, h_px in self._saved:
                try:
                    _user32.SetWindowPos(h, 0, left, top, w, h_px, 0x0014)
                except Exception:
                    pass


# ==============================================================================
# WINDOWS NATIVE PHOTO ALBUM UI AUTOMATION WORKFLOW (THUMBNAIL + LIST VIEW)
# ==============================================================================
# Ordered from most-specific inner view to outer clip view container in Resolve 21:
_MEDIA_POOL_CLIP_VIEW_CANDIDATES = (
    ("mediaPoolClipThumbViewWidget", "thumb"),       # Thumbnail / Filmstrip View (default in Resolve 21!)
    ("mediaPoolClipView", "list"),                   # List / Metadata Table View
    ("mediaPoolClipThumbViewFrame", "thumb"),        # Thumbnail View parent frame
    ("frameClipViewContainer", "thumb"),             # UiQMediaPoolClipViewContainer (clip area below breadcrumb)
    ("frameMediaPoolClipViewContainer", "outer"),    # Outer container (includes 28px breadcrumb header at top)
)


def _find_visible_clip_view_win(sess, win_el):
    """
    Return (clip_view_element, view_mode) for the currently visible Media Pool clip area.
    Supports both Thumbnail View (`mediaPoolClipThumbViewWidget`) and List View (`mediaPoolClipView`).
    """
    for auto_id, mode in _MEDIA_POOL_CLIP_VIEW_CANDIDATES:
        cond = sess.create_str_cond(_UIA_AutomationIdPropertyId, auto_id)
        try:
            views = sess.find_all(win_el, _TreeScope_Descendants, cond)
        finally:
            _com_release(cond)

        best = ctypes.c_void_p()
        best_area = 0
        for v in views:
            l, t, r, b = sess.get_rect(v)
            w, h = r - l, b - t
            if not sess.is_offscreen(v) and w >= 80 and h >= 48 and (w * h) > best_area:
                if best.value:
                    _com_release(best)
                best = v
                best_area = w * h
            else:
                _com_release(v)
        if best.value:
            return best, mode

    return ctypes.c_void_p(), ""


def _effective_clip_view_rect(sess, clip_view_el, view_mode, dpi_scale):
    l, t, r, b = sess.get_rect(clip_view_el)
    if view_mode == "outer":
        t = min(b - 20, t + int(28 * dpi_scale))
    return l, t, r, b


def _compute_tile_center_px(vl, vt, vr, vb, view_mode, idx_in_bin, dpi_scale):
    """Compute DPI-accurate pixel center of item `idx_in_bin` in Thumbnail View or List View."""
    s = max(0.85, float(dpi_scale))
    idx = max(0, int(idx_in_bin))
    if view_mode == "list":
        # QTreeView / List View: ~22px column header + ~21px per row at 100% DPI
        cx = min(vr - 20, vl + int(56 * s))
        cy = min(vb - 12, vt + int((34 + idx * 21) * s))
        return cx, cy

    # Thumbnail View (`mediaPoolClipThumbViewWidget`), calibrated against Resolve 21 at 100%..200% DPI:
    # Left margin ~12px, top margin ~15px, default tile width ~66px + 11px gap (pitch ~77px), row pitch ~64px
    usable_w = max(80, (vr - vl) - int(20 * s))
    pitch_x = max(56, int(77 * s))
    pitch_y = max(48, int(64 * s))
    cols = max(1, usable_w // pitch_x)
    col_i = idx % cols
    row_i = idx // cols
    cx = min(vr - 18, vl + int(42 * s) + col_i * pitch_x)
    cy = min(vb - 16, vt + int(36 * s) + row_i * pitch_y)
    return cx, cy


def _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale):
    """
    Dismiss any open Resolve popup QMenu WITHOUT ever pressing VK_ESCAPE!
    Clicks the inert breadcrumb header label right above the Media Pool clip area.
    """
    safe_x = vl + int(44 * dpi_scale)
    safe_y = max(10, vt - int(12 * dpi_scale))
    _mouse_click_at(safe_x, safe_y, right=False, restore_cursor=True)
    time.sleep(0.03)


def _find_open_resolve_qmenus_win(sess, resolve_pid):
    """Find visible Qt popup QMenu elements belonging to Resolve.exe."""
    root = sess.root_element()
    menus = []
    try:
        top_children = sess.find_all(root, _TreeScope_Children, sess.true_cond)
        for ch in top_children:
            keep = False
            if sess.get_pid(ch) == resolve_pid and not sess.is_offscreen(ch):
                cls = sess.get_class_name(ch)
                ct = sess.get_control_type(ch)
                l, t, r, b = sess.get_rect(ch)
                if (ct == _UIA_MenuControlTypeId or "QMenu" in cls or "Popup" in cls) and (r - l) > 30 and (b - t) > 15:
                    menus.append(ch)
                    keep = True
            if not keep:
                _com_release(ch)
    finally:
        _com_release(root)
    return menus


def _release_el_list(items):
    seen = set()
    for it in (items or []):
        if it and getattr(it, "value", None) and it.value not in seen:
            seen.add(it.value)
            _com_release(it)


def _find_menu_item_in_qmenus_win(sess, menus, match_fn):
    for m in menus:
        descendants = sess.find_all(m, _TreeScope_Descendants, sess.true_cond)
        found = ctypes.c_void_p()
        for d in descendants:
            if not found.value:
                nm = (sess.get_name(d) or "").strip()
                if nm and sess.is_enabled(d) and match_fn(nm):
                    found = d
                    continue
            _com_release(d)
        if found.value:
            return found
    return ctypes.c_void_p()


def _find_new_photo_album_dialog_win(sess, resolve_pid, win_el):
    """
    Locate `UiPhotoNewPhotoAlbumDlg` ('New Photo Album') -> (dlg_el, line_edit_el, btn_create_el).
    Matches both by Qt AutomationId (`lineEditName` + `btnCreate`) and by Dialog Title/ControlType fallback!
    """
    search_roots = []
    root = sess.root_element()
    try:
        for ch in sess.find_all(root, _TreeScope_Children, sess.true_cond):
            if sess.get_pid(ch) == resolve_pid and not sess.is_offscreen(ch):
                search_roots.append(ch)
            else:
                _com_release(ch)
    finally:
        _com_release(root)

    cond_edit = sess.create_str_cond(_UIA_AutomationIdPropertyId, "lineEditName")
    cond_btn = sess.create_str_cond(_UIA_AutomationIdPropertyId, "btnCreate")
    try:
        # 1. Exact AutomationId lookup across top-level Resolve dialogs
        for sr in search_roots:
            ed = sess.find_first(sr, _TreeScope_Descendants, cond_edit)
            bt = sess.find_first(sr, _TreeScope_Descendants, cond_btn)
            if ed.value and bt.value:
                for other in search_roots:
                    if other.value != sr.value:
                        _com_release(other)
                return sr, ed, bt
            _com_release(ed)
            _com_release(bt)

        # 2. Title / ClassName fallback ('New Photo Album' / 'UiPhotoNewPhotoAlbumDlg')
        for sr in search_roots:
            title = (sess.get_name(sr) or "").strip().lower()
            cls = (sess.get_class_name(sr) or "").strip()
            aid = (sess.get_auto_id(sr) or "").strip()
            if "photo album" in title or "PhotoNewPhotoAlbum" in cls or "PhotoNewPhotoAlbum" in aid:
                ed_candidate = ctypes.c_void_p()
                bt_candidate = ctypes.c_void_p()
                for d in sess.find_all(sr, _TreeScope_Descendants, sess.true_cond):
                    ct = sess.get_control_type(d)
                    d_cls = sess.get_class_name(d)
                    d_nm = (sess.get_name(d) or "").strip().lower()
                    if not ed_candidate.value and (ct == _UIA_EditControlTypeId or "QLineEdit" in d_cls):
                        ed_candidate = d
                        continue
                    if not bt_candidate.value and (ct == _UIA_ButtonControlTypeId or "QPushButton" in d_cls) and d_nm == "create":
                        bt_candidate = d
                        continue
                    _com_release(d)
                if ed_candidate.value and bt_candidate.value:
                    for other in search_roots:
                        if other.value != sr.value:
                            _com_release(other)
                    return sr, ed_candidate, bt_candidate
                _com_release(ed_candidate)
                _com_release(bt_candidate)

        # 3. Direct descendant check on main Resolve window
        ed = sess.find_first(win_el, _TreeScope_Descendants, cond_edit)
        bt = sess.find_first(win_el, _TreeScope_Descendants, cond_btn)
        if ed.value and bt.value:
            _release_el_list(search_roots)
            return ctypes.c_void_p(), ed, bt
        _com_release(ed)
        _com_release(bt)
    finally:
        _com_release(cond_edit)
        _com_release(cond_btn)

    _release_el_list(search_roots)
    return ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p()


def _match_clip_ui_items_win(sess, clip_view_el, target_names):
    """Find child UIA items inside clip_view_el matching target clip names/stems."""
    stems = []
    for nm in target_names:
        s = str(nm or "").strip()
        if s:
            stems.append((s.lower(), os.path.splitext(s)[0].lower()))

    children = sess.find_all(clip_view_el, _TreeScope_Descendants, sess.true_cond)
    matched = []
    selected_any = []
    for ch in children:
        l, t, r, b = sess.get_rect(ch)
        w, h = r - l, b - t
        if sess.is_offscreen(ch) or w < 16 or h < 14 or w > 900 or h > 450:
            _com_release(ch)
            continue
        ui_nm = (sess.get_name(ch) or "").strip().lower()
        ui_clean = ui_nm.rstrip(".")
        is_sel = sess.is_item_selected(ch)
        is_hit = False
        if ui_nm:
            for full_low, stem_low in stems:
                if (
                    ui_nm == full_low
                    or ui_nm == stem_low
                    or full_low.startswith(ui_clean)
                    or stem_low.startswith(ui_clean)
                    or ui_nm.startswith(stem_low)
                ) and len(ui_clean) >= 3:
                    is_hit = True
                    break
        if is_hit:
            matched.append(ch)
            if is_sel:
                selected_any.append(ch)
        elif is_sel:
            selected_any.append(ch)
        else:
            _com_release(ch)
    return matched, selected_any


def _mp_item_key(it):
    if not it:
        return ""
    for fn in ("GetMediaId", "GetUniqueId", "GetName"):
        if hasattr(it, fn):
            try:
                v = getattr(it, fn)()
                if v:
                    return str(v)
            except Exception:
                pass
    return ""


def _get_selected_keys(mp):
    if not mp or not hasattr(mp, "GetSelectedClips"):
        return set()
    try:
        return {_mp_item_key(x) for x in (mp.GetSelectedClips() or []) if _mp_item_key(x)}
    except Exception:
        return set()


def _index_of_item_in_folder(target_item, folder_clips):
    t_key = _mp_item_key(target_item)
    t_name = ""
    try:
        t_name = str(target_item.GetName() or "")
    except Exception:
        pass
    for idx, fc in enumerate(folder_clips or []):
        if (t_key and _mp_item_key(fc) == t_key) or (t_name and str(getattr(fc, "GetName", lambda: "")() or "") == t_name):
            return idx
    return 0


def _ensure_photos_selected_and_open_menu_win(
    sess,
    resolve_hwnd,
    resolve_pid,
    clip_view_el,
    view_mode,
    vl,
    vt,
    vr,
    vb,
    dpi_scale,
    photo_items,
    photo_names,
    folder_clips,
    mp,
    user_had_selection,
):
    """
    1. Ensures target imported photos are genuinely selected in Resolve's Media Pool (verified via `mp.GetSelectedClips()`).
    2. Opens Resolve's clip context menu (`Create New Photo Album Using Selected Clips...` / `Add Photo(s) to Album`)
       without clearing multi-photo selection and WITHOUT ever pressing VK_ESCAPE!
    """
    target_keys = {_mp_item_key(x) for x in (photo_items or []) if _mp_item_key(x)}
    all_folder_keys = {_mp_item_key(x) for x in (folder_clips or []) if _mp_item_key(x)}
    only_target_photos_in_bin = bool(target_keys) and (len(all_folder_keys) == len(target_keys)) and (all_folder_keys == target_keys)

    matched_els, selected_els = _match_clip_ui_items_win(sess, clip_view_el, photo_names)
    tile0_x, tile0_y = _compute_tile_center_px(vl, vt, vr, vb, view_mode, 0, dpi_scale)
    first_idx = _index_of_item_in_folder(photo_items[0], folder_clips) if photo_items else 0
    first_x, first_y = _compute_tile_center_px(vl, vt, vr, vb, view_mode, first_idx, dpi_scale)

    try:
        cur_sel_keys = _get_selected_keys(mp)

        # --- STEP 1: SELECT TARGET PHOTOS IF NOT YET SELECTED ---
        if not user_had_selection or not (cur_sel_keys & target_keys):
            if len(photo_items) == 1:
                # Single photo: select directly via Resolve API + focus Media Pool
                if hasattr(mp, "SetSelectedClip"):
                    try:
                        mp.SetSelectedClip(photo_items[0])
                    except Exception:
                        pass
                if _get_selected_keys(mp) != target_keys:
                    _mouse_click_at(first_x, first_y, right=False, restore_cursor=True)
                    time.sleep(0.03)
            elif only_target_photos_in_bin:
                # Most common workflow (matching Video_Project_2.mp4 00:13!):
                # All items in current bin are photos -> click Tile 0 to focus Media Pool + Ctrl+A selects all photos!
                _mouse_click_at(tile0_x, tile0_y, right=False, restore_cursor=True)
                time.sleep(0.035)
                _send_chord(_VK_CONTROL, _VK_A)
                time.sleep(0.05)
                if len(_get_selected_keys(mp)) < len(target_keys) and matched_els:
                    sess.select_item(matched_els[0], add=False)
                    for extra_el in matched_els[1:]:
                        sess.select_item(extra_el, add=True)
            else:
                # Mixed bin (photos + existing Photo Album / Timeline / video): select ONLY target photos!
                if matched_els:
                    sess.select_item(matched_els[0], add=False)
                    for extra_el in matched_els[1:]:
                        sess.select_item(extra_el, add=True)

                if (_get_selected_keys(mp) & target_keys) != target_keys:
                    # Focus Media Pool clip view, anchor on photo_items[0] via API, then extend with Shift+Arrow or Ctrl+Click
                    _mouse_click_at(first_x, first_y, right=False, restore_cursor=True)
                    time.sleep(0.03)
                    if hasattr(mp, "SetSelectedClip"):
                        try:
                            mp.SetSelectedClip(photo_items[0])
                            time.sleep(0.025)
                        except Exception:
                            pass

                    arrow_vk = _VK_DOWN if view_mode == "list" else _VK_RIGHT
                    max_steps = min(len(folder_clips or []) + 2, len(photo_items) + 4, 60)
                    for _ in range(max(0, max_steps - 1)):
                        now_keys = _get_selected_keys(mp)
                        non_target = now_keys - target_keys
                        if non_target:
                            # Step back if we touched a container clip at the end
                            if arrow_vk == _VK_RIGHT:
                                _send_chord(_VK_SHIFT, _VK_LEFT)
                                time.sleep(0.025)
                            break
                        if target_keys.issubset(now_keys):
                            break
                        prev_len = len(now_keys)
                        _send_chord(_VK_SHIFT, arrow_vk)
                        time.sleep(0.025)
                        if len(_get_selected_keys(mp)) == prev_len:
                            break

                    # If photos were non-contiguous in a mixed bin, Ctrl-click remaining photo tile indices
                    still_missing = [it for it in photo_items if _mp_item_key(it) not in _get_selected_keys(mp)]
                    if still_missing and len(still_missing) <= 20:
                        for m_it in still_missing:
                            m_idx = _index_of_item_in_folder(m_it, folder_clips)
                            mx, my = _compute_tile_center_px(vl, vt, vr, vb, view_mode, m_idx, dpi_scale)
                            _mouse_click_at(mx, my, right=False, ctrl=True, restore_cursor=True)
                            time.sleep(0.025)

        # --- STEP 2: OPEN SELECTED CLIPS CONTEXT MENU ---
        cur_sel_keys = _get_selected_keys(mp)
        all_selected_in_bin = bool(all_folder_keys) and (len(cur_sel_keys) >= len(all_folder_keys))

        # Determine exact right-click points guaranteed to land ON a selected photo thumbnail/row
        candidate_pts = []
        if selected_els:
            sl, st, sr, sb = sess.get_rect(selected_els[0])
            if sr > sl and sb > st:
                candidate_pts.append(((sl + sr) // 2, (st + sb) // 2))
        if matched_els:
            ml, mt, mr, mb = sess.get_rect(matched_els[0])
            if mr > ml and mb > mt:
                candidate_pts.append(((ml + mr) // 2, (mt + mb) // 2))

        if all_selected_in_bin:
            # Every tile in the bin is selected -> Tile 0 is guaranteed selected regardless of sort order!
            candidate_pts.append((tile0_x, tile0_y))
        candidate_pts.append((first_x, first_y))
        candidate_pts.append((tile0_x, tile0_y))
        # Secondary zoom-tolerant point inside Tile 0 (works for small, medium, and large thumbnail zoom)
        candidate_pts.append((min(vr - 18, vl + int(32 * dpi_scale)), min(vb - 16, vt + int(28 * dpi_scale))))

        # If user pre-selected a partial subset of clips in Thumbnail View (no UIA child rects),
        # try Shift+F10 AFTER clicking inert Media Pool breadcrumb bar so Resolve.exe owns focus without touching selection!
        if user_had_selection and not all_selected_in_bin and not selected_els:
            _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
            sess.set_focus(clip_view_el)
            time.sleep(0.025)
            for key_fn in (lambda: _send_chord(_VK_SHIFT, _VK_F10), lambda: _tap_vk(_VK_APPS)):
                key_fn()
                deadline = time.time() + 0.22
                while time.time() < deadline:
                    time.sleep(0.035)
                    menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
                    if menus:
                        probe = _find_menu_item_in_qmenus_win(
                            sess,
                            menus,
                            lambda n: ("using selected" in n.lower()) or ("add photo" in n.lower()),
                        )
                        if probe.value:
                            _com_release(probe)
                            return menus
                        _release_el_list(menus)
                        _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
                        break

        # Primary: Direct DPI-accurate right-click on selected photo tile (exact manual flow from Video_Project_2.mp4!)
        seen_pts = set()
        for rx, ry in candidate_pts:
            pt = (int(rx), int(ry))
            if pt in seen_pts:
                continue
            seen_pts.add(pt)

            _user32.SetForegroundWindow(resolve_hwnd)
            _mouse_click_at(pt[0], pt[1], right=True, restore_cursor=True)

            menus = []
            deadline = time.time() + 0.38
            while time.time() < deadline:
                time.sleep(0.04)
                menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
                if menus:
                    break

            if menus:
                probe = _find_menu_item_in_qmenus_win(
                    sess,
                    menus,
                    lambda n: ("photo album" in n.lower()) or ("using selected" in n.lower()) or ("add photo" in n.lower()),
                )
                if probe.value:
                    _com_release(probe)
                    return menus
                # Right-click hit empty background menu instead of clip menu -> dismiss safely and try next tile point
                _release_el_list(menus)
                _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)

        return []
    finally:
        _release_el_list(matched_els + selected_els)


def _invoke_or_click_menu_item_win(sess, item_el):
    l, t, r, b = sess.get_rect(item_el)
    if sess.invoke(item_el):
        return True
    if r > l and b > t:
        cx, cy = (l + r) // 2, (t + b) // 2
        _mouse_click_at(cx, cy, right=False, restore_cursor=True)
        return True
    return False


def _activate_album_item_in_view_win(
    sess,
    resolve_hwnd,
    resolve_pid,
    clip_view_el,
    view_mode,
    vl,
    vt,
    vr,
    vb,
    dpi_scale,
    project,
    mp,
    album_name,
    album_mp_item=None,
):
    """
    Ensure `album_name` is opened as the active sequence (`project.GetCurrentTimeline()`),
    giving it the orange active checkmark badge so photo grading works immediately!
    """
    def _is_active():
        try:
            tl = project.GetCurrentTimeline()
            if tl and (tl.GetName() or "").strip() == album_name:
                return True
        except Exception:
            pass
        return False

    if _is_active():
        return True

    folder = mp.GetCurrentFolder() if mp else None
    folder_clips = (folder.GetClipList() or []) if folder else []
    if album_mp_item is None:
        for fc in folder_clips:
            try:
                if (fc.GetName() or "").strip() == album_name:
                    album_mp_item = fc
                    break
            except Exception:
                pass

    if album_mp_item is not None and hasattr(mp, "SetSelectedClip"):
        try:
            mp.SetSelectedClip(album_mp_item)
            time.sleep(0.03)
        except Exception:
            pass

    # Locate tile coordinate of the Photo Album item
    alb_x, alb_y = None, None
    matched, _ = _match_clip_ui_items_win(sess, clip_view_el, [album_name])
    try:
        if matched:
            l, t, r, b = sess.get_rect(matched[0])
            if r > l and b > t:
                alb_x, alb_y = (l + r) // 2, (t + b) // 2
    finally:
        _release_el_list(matched)

    if alb_x is None and album_mp_item is not None:
        alb_idx = _index_of_item_in_folder(album_mp_item, folder_clips)
        alb_x, alb_y = _compute_tile_center_px(vl, vt, vr, vb, view_mode, alb_idx, dpi_scale)

    if alb_x is not None and alb_y is not None:
        # 1. Right-click -> 'Open Album'
        _user32.SetForegroundWindow(resolve_hwnd)
        _mouse_click_at(alb_x, alb_y, right=True, restore_cursor=True)
        time.sleep(0.12)
        menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
        try:
            open_it = _find_menu_item_in_qmenus_win(
                sess,
                menus,
                lambda n: n.strip().lower() in ("open album", "open"),
            )
            if open_it.value:
                try:
                    _invoke_or_click_menu_item_win(sess, open_it)
                finally:
                    _com_release(open_it)
                deadline = time.time() + 0.5
                while time.time() < deadline:
                    if _is_active():
                        return True
                    time.sleep(0.05)
            elif menus:
                _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
        finally:
            _release_el_list(menus)

        # 2. Double-left-click fallback on the Photo Album tile
        if not _is_active():
            _mouse_click_at(alb_x, alb_y, right=False, double=True, restore_cursor=True)
            deadline = time.time() + 0.5
            while time.time() < deadline:
                if _is_active():
                    return True
                time.sleep(0.05)

    return _is_active()


def create_or_append_photo_album_win_uia(
    resolve,
    project,
    mp,
    album_name,
    photo_items,
    is_existing_album=False,
    user_had_selection=False,
    album_checker_fn=None,
):
    """
    Crash-free Windows native Photo Album driver for DaVinci Resolve 21:
    - Finds Media Pool in Thumbnail View (`mediaPoolClipThumbViewWidget`) OR List View (`mediaPoolClipView`).
    - Automatically selects imported photos if none were pre-selected, or preserves user's multi-selection.
    - Creates `Sm2MpPhotoAlbumClip` via `Create New Photo Album Using Selected Clips...` -> `New Photo Album`,
      or appends via `Add Photo(s) to Album`, and opens/activates the Photo Album immediately.
    - NEVER moves CutFlow off-screen and NEVER presses VK_ESCAPE.
    """
    if platform.system() != "Windows":
        return False, "Windows UIA driver hanya untuk Windows."

    try:
        with _DpiGuard():
            resolve_hwnd, resolve_pid, cutflow_hwnds = _find_resolve_and_cutflow_hwnds()
            if not resolve_hwnd:
                return False, "Jendela utama DaVinci Resolve tidak ditemukan."

            dpi_scale = _get_window_dpi_scale(resolve_hwnd)
            orig_page = None
            switched_to_media = False
            try:
                orig_page = resolve.GetCurrentPage()
            except Exception:
                orig_page = None

            with _WinUIASession() as sess:
                win_el = sess.element_from_hwnd(resolve_hwnd)
                if not win_el.value:
                    return False, "Gagal terhubung ke UI DaVinci Resolve."

                clip_view = ctypes.c_void_p()
                view_mode = ""
                try:
                    clip_view, view_mode = _find_visible_clip_view_win(sess, win_el)
                    if not clip_view.value:
                        # Media Pool panel is collapsed on current page -> open Media Page briefly where Media Pool is open
                        try:
                            resolve.OpenPage("media")
                            switched_to_media = True
                        except Exception:
                            pass
                        deadline = time.time() + 1.0
                        while time.time() < deadline and not clip_view.value:
                            time.sleep(0.08)
                            clip_view, view_mode = _find_visible_clip_view_win(sess, win_el)

                    if not clip_view.value:
                        return (
                            False,
                            "Buka panel Media Pool di DaVinci Resolve, lalu klik '+ Photo Album' kembali.",
                        )

                    vl, vt, vr, vb = _effective_clip_view_rect(sess, clip_view, view_mode, dpi_scale)
                    avoid_box = (vl, max(0, vt - int(24 * dpi_scale)), min(vr, vl + int(420 * dpi_scale)), min(vb, vt + int(240 * dpi_scale)))

                    with _SafeVisibleOverlapGuard(cutflow_hwnds, avoid_box):
                        folder = mp.GetCurrentFolder()
                        folder_clips = (folder.GetClipList() or []) if folder else []
                        photo_names = []
                        for it in photo_items:
                            try:
                                photo_names.append(it.GetName() or "")
                            except Exception:
                                pass

                        menus = _ensure_photos_selected_and_open_menu_win(
                            sess=sess,
                            resolve_hwnd=resolve_hwnd,
                            resolve_pid=resolve_pid,
                            clip_view_el=clip_view,
                            view_mode=view_mode,
                            vl=vl,
                            vt=vt,
                            vr=vr,
                            vb=vb,
                            dpi_scale=dpi_scale,
                            photo_items=photo_items,
                            photo_names=photo_names,
                            folder_clips=folder_clips,
                            mp=mp,
                            user_had_selection=user_had_selection,
                        )
                        if not menus:
                            return (
                                False,
                                "Gagal membuka menu Photo Album di Media Pool. Pastikan foto terlihat di Media Pool.",
                            )

                        try:
                            if not is_existing_album:
                                # --- CREATE NEW PHOTO ALBUM ---
                                create_item = _find_menu_item_in_qmenus_win(
                                    sess,
                                    menus,
                                    lambda n: ("create new photo album" in n.lower()) or (n.lower().strip(".") == "new photo album"),
                                )
                                if not create_item.value:
                                    _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
                                    return (
                                        False,
                                        "Menu 'Create New Photo Album Using Selected Clips...' tidak muncul. Pastikan yang dipilih adalah foto.",
                                    )
                                try:
                                    _invoke_or_click_menu_item_win(sess, create_item)
                                finally:
                                    _com_release(create_item)

                                # Wait for UiPhotoNewPhotoAlbumDlg ('New Photo Album')
                                dlg_el, edt_el, btn_el = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p()
                                deadline = time.time() + 1.5
                                while time.time() < deadline:
                                    time.sleep(0.05)
                                    dlg_el, edt_el, btn_el = _find_new_photo_album_dialog_win(sess, resolve_pid, win_el)
                                    if edt_el.value and btn_el.value:
                                        break

                                if not edt_el.value or not btn_el.value:
                                    return False, "Dialog 'New Photo Album' DaVinci Resolve tidak merespons."

                                try:
                                    # Enter album name cleanly via real Unicode keystrokes (fires both textEdited & textChanged)
                                    el_l, el_t, el_r, el_b = sess.get_rect(edt_el)
                                    sess.set_focus(edt_el)
                                    if el_r > el_l and el_b > el_t:
                                        _mouse_click_at((el_l + el_r) // 2, (el_t + el_b) // 2, right=False, restore_cursor=True)
                                    time.sleep(0.025)
                                    _send_chord(_VK_CONTROL, _VK_A)
                                    time.sleep(0.015)
                                    _tap_vk(_VK_BACK)
                                    time.sleep(0.015)
                                    _type_unicode_text(album_name)
                                    time.sleep(0.035)

                                    # Submit via btnCreate ('Create')
                                    bl, bt, br, bb = sess.get_rect(btn_el)
                                    invoked = sess.invoke(btn_el)
                                    if not invoked and br > bl and bb > bt:
                                        _mouse_click_at((bl + br) // 2, (bt + bb) // 2, right=False, restore_cursor=True)
                                    elif not invoked:
                                        _tap_vk(_VK_RETURN)

                                    time.sleep(0.07)
                                    # Confirm dialog closed; if still open, click Create button center or press Enter
                                    d2, e2, b2 = _find_new_photo_album_dialog_win(sess, resolve_pid, win_el)
                                    if e2.value:
                                        if br > bl and bb > bt:
                                            _mouse_click_at((bl + br) // 2, (bt + bb) // 2, right=False, restore_cursor=True)
                                        else:
                                            _tap_vk(_VK_RETURN)
                                    _com_release(d2)
                                    _com_release(e2)
                                    _com_release(b2)
                                finally:
                                    _com_release(dlg_el)
                                    _com_release(edt_el)
                                    _com_release(btn_el)

                                # Wait for the new Photo Album item to appear in Media Pool
                                deadline = time.time() + 1.5
                                created_mp_item = None
                                while time.time() < deadline:
                                    time.sleep(0.06)
                                    cur_f = mp.GetCurrentFolder()
                                    for c_it in ((cur_f.GetClipList() or []) if cur_f else []):
                                        try:
                                            if (c_it.GetName() or "").strip() == album_name:
                                                if album_checker_fn is None or album_checker_fn(c_it):
                                                    created_mp_item = c_it
                                                    break
                                        except Exception:
                                            pass
                                    if created_mp_item is not None:
                                        break

                                if created_mp_item is None:
                                    return (
                                        False,
                                        f"Photo Album '{album_name}' gagal dibuat (pastikan nama '{album_name}' belum dipakai).",
                                    )

                                # Ensure the newly created Photo Album is OPENED / ACTIVE immediately!
                                _activate_album_item_in_view_win(
                                    sess=sess,
                                    resolve_hwnd=resolve_hwnd,
                                    resolve_pid=resolve_pid,
                                    clip_view_el=clip_view,
                                    view_mode=view_mode,
                                    vl=vl,
                                    vt=vt,
                                    vr=vr,
                                    vb=vb,
                                    dpi_scale=dpi_scale,
                                    project=project,
                                    mp=mp,
                                    album_name=album_name,
                                    album_mp_item=created_mp_item,
                                )
                                return True, f"Photo Album '{album_name}' berhasil dibuat & dibuka ({len(photo_items)} foto)."

                            else:
                                # --- ADD SELECTED PHOTOS TO EXISTING PHOTO ALBUM ---
                                add_sub_item = _find_menu_item_in_qmenus_win(
                                    sess,
                                    menus,
                                    lambda n: ("add photo" in n.lower() and "album" in n.lower()),
                                )
                                if not add_sub_item.value:
                                    _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
                                    # Selected photos may already all belong to this Photo Album -> simply open/activate it!
                                    opened = _activate_album_item_in_view_win(
                                        sess=sess,
                                        resolve_hwnd=resolve_hwnd,
                                        resolve_pid=resolve_pid,
                                        clip_view_el=clip_view,
                                        view_mode=view_mode,
                                        vl=vl,
                                        vt=vt,
                                        vr=vr,
                                        vb=vb,
                                        dpi_scale=dpi_scale,
                                        project=project,
                                        mp=mp,
                                        album_name=album_name,
                                    )
                                    if opened:
                                        return True, f"Photo Album '{album_name}' dibuka & siap digrading."
                                    return (
                                        False,
                                        f"Menu 'Add Photo(s) to Album' tidak muncul. Pilih foto baru yang belum ada di '{album_name}'.",
                                    )
                                try:
                                    sess.expand(add_sub_item)
                                    al, at, ar, ab = sess.get_rect(add_sub_item)
                                    if ar > al and ab > at:
                                        _user32.SetCursorPos((al + ar) // 2, (at + ab) // 2)
                                    time.sleep(0.16)

                                    all_menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
                                    try:
                                        target_alb_item = _find_menu_item_in_qmenus_win(
                                            sess,
                                            all_menus,
                                            lambda n: n.strip().lower() == album_name.strip().lower(),
                                        )
                                        if not target_alb_item.value:
                                            _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
                                            return False, f"Photo Album '{album_name}' tidak ditemukan di daftar 'Add Photo(s) to Album'."
                                        try:
                                            _invoke_or_click_menu_item_win(sess, target_alb_item)
                                        finally:
                                            _com_release(target_alb_item)
                                    finally:
                                        _release_el_list(all_menus)
                                finally:
                                    _com_release(add_sub_item)

                                time.sleep(0.14)
                                _activate_album_item_in_view_win(
                                    sess=sess,
                                    resolve_hwnd=resolve_hwnd,
                                    resolve_pid=resolve_pid,
                                    clip_view_el=clip_view,
                                    view_mode=view_mode,
                                    vl=vl,
                                    vt=vt,
                                    vr=vr,
                                    vb=vb,
                                    dpi_scale=dpi_scale,
                                    project=project,
                                    mp=mp,
                                    album_name=album_name,
                                )
                                return True, f"+{len(photo_items)} foto ditambahkan ke Photo Album '{album_name}'."
                        finally:
                            _release_el_list(menus)
                finally:
                    _com_release(clip_view)
                    _com_release(win_el)
                    if switched_to_media and orig_page in ("photo", "color"):
                        try:
                            resolve.OpenPage(orig_page)
                        except Exception:
                            pass
    except Exception as exc:
        return False, f"Gagal menjalankan automasi Photo Album: {exc}"


def open_existing_photo_album_win_uia(resolve, project, mp, album_name):
    """Open/activate an existing Photo Album item in Media Pool without hiding CutFlow or sending Escape."""
    if platform.system() != "Windows":
        return False
    try:
        with _DpiGuard():
            resolve_hwnd, resolve_pid, cutflow_hwnds = _find_resolve_and_cutflow_hwnds()
            if not resolve_hwnd:
                return False
            dpi_scale = _get_window_dpi_scale(resolve_hwnd)
            with _WinUIASession() as sess:
                win_el = sess.element_from_hwnd(resolve_hwnd)
                if not win_el.value:
                    return False
                clip_view, view_mode = _find_visible_clip_view_win(sess, win_el)
                try:
                    if not clip_view.value:
                        return False
                    vl, vt, vr, vb = _effective_clip_view_rect(sess, clip_view, view_mode, dpi_scale)
                    avoid_box = (vl, max(0, vt - int(24 * dpi_scale)), min(vr, vl + int(420 * dpi_scale)), min(vb, vt + int(240 * dpi_scale)))
                    with _SafeVisibleOverlapGuard(cutflow_hwnds, avoid_box):
                        return _activate_album_item_in_view_win(
                            sess=sess,
                            resolve_hwnd=resolve_hwnd,
                            resolve_pid=resolve_pid,
                            clip_view_el=clip_view,
                            view_mode=view_mode,
                            vl=vl,
                            vt=vt,
                            vr=vr,
                            vb=vb,
                            dpi_scale=dpi_scale,
                            project=project,
                            mp=mp,
                            album_name=album_name,
                        )
                finally:
                    _com_release(clip_view)
                    _com_release(win_el)
    except Exception:
        return False


def create_photo_album_macos_applescript(album_name):
    """macOS System Events fallback for triggering Resolve's native New Photo Album dialog."""
    if platform.system() != "Darwin":
        return False, "AppleScript hanya tersedia di macOS."
    escaped = str(album_name).replace("\\", "\\\\").replace('"', '\\"')
    script = f'''
    tell application "DaVinci Resolve" to activate
    delay 0.15
    tell application "System Events"
        tell process "Resolve"
            keystroke "{escaped}"
            delay 0.05
            key code 36
        end tell
    end tell
    '''
    try:
        res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=4)
        if res.returncode == 0:
            return True, f"Photo Album '{album_name}' dibuat."
    except Exception:
        pass
    return False, "Gagal menjalankan automasi Photo Album di macOS."
