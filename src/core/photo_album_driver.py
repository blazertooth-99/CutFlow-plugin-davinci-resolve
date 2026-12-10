# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.3.1 - Native DaVinci Resolve 21 Photo Album Driver
Creates and updates genuine DaVinci Resolve `Photo Album` items (`Sm2MpPhotoAlbumClip`, with the
stacked-photos Photo Album badge — NEVER a `Timeline`!), matching Resolve's native workflow:
  1. Direct Resolve Scripting API (`CreatePhotoAlbumFromClips` / `AddPhotos`) on Resolve 21.1.2+
  2. Pure-stdlib Windows UI Automation (`UIAutomationCore.dll` -> Resolve's Qt5 `QWindowsUiaMainProvider`)
     driving `mediaPoolClipView` -> `Create New Photo Album Using Selected Clips...` ->
     `UiPhotoNewPhotoAlbumDlg` (`lineEditName` + `btnCreate`) and `Add Photo(s) to Album` on Resolve 21.0+!
"""

import os
import time
import ctypes
import platform
import subprocess


# ==============================================================================
# WINDOWS PURE-STDLIB CTYPES UI AUTOMATION + INPUT HELPERS (64-BIT VERIFIED)
# ==============================================================================
if platform.system() == "Windows":
    from ctypes import wintypes

    _user32 = ctypes.windll.user32
    _kernel32 = ctypes.windll.kernel32
    _ole32 = ctypes.windll.ole32
    _oleaut32 = ctypes.windll.oleaut32

    _oleaut32.SysAllocString.argtypes = [ctypes.c_wchar_p]
    _oleaut32.SysAllocString.restype = ctypes.c_void_p
    _oleaut32.SysFreeString.argtypes = [ctypes.c_void_p]

    try:
        _user32.SetThreadDpiAwarenessContext.argtypes = [ctypes.c_void_p]
        _user32.SetThreadDpiAwarenessContext.restype = ctypes.c_void_p
        _HAS_THREAD_DPI = True
    except Exception:
        _HAS_THREAD_DPI = False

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

    _VK_BACK = 0x08
    _VK_RETURN = 0x0D
    _VK_SHIFT = 0x10
    _VK_CONTROL = 0x11
    _VK_ESCAPE = 0x1B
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

    def _send_vk(vk_code, key_up=False):
        inp = _INPUT()
        inp.type = _INPUT_KEYBOARD
        inp.u.ki.wVk = vk_code
        inp.u.ki.dwFlags = _KEYEVENTF_KEYUP if key_up else 0
        _user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(_INPUT))

    def _tap_vk(vk_code):
        _send_vk(vk_code, False)
        _send_vk(vk_code, True)

    def _send_chord(mod_vk, key_vk):
        _send_vk(mod_vk, False)
        _tap_vk(key_vk)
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

    def _mouse_click_at(x, y, right=False, double=False, restore_cursor=True):
        orig = wintypes.POINT()
        _user32.GetCursorPos(ctypes.byref(orig))
        _user32.SetCursorPos(int(x), int(y))
        time.sleep(0.025)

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
            time.sleep(0.015)
            _user32.SendInput(1, ctypes.byref(inp_u), ctypes.sizeof(_INPUT))
            if i + 1 < clicks:
                time.sleep(0.04)

        if restore_cursor:
            time.sleep(0.03)
            _user32.SetCursorPos(orig.x, orig.y)

    class _WinUIASession:
        """Lightweight pure-ctypes COM wrapper around Windows IUIAutomation."""

        def __init__(self):
            _ole32.CoInitialize(None)
            self.uia = ctypes.c_void_p()
            hr = _ole32.CoCreateInstance(
                ctypes.byref(_CLSID_CUIAutomation),
                None,
                1,
                ctypes.byref(_IID_IUIAutomation),
                ctypes.byref(self.uia),
            )
            if hr != 0 or not self.uia.value:
                raise RuntimeError(f"IUIAutomation init failed (0x{hr & 0xFFFFFFFF:X})")
            self.true_cond = ctypes.c_void_p()
            _vtable_call(self.uia, 21, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))(
                self.uia, ctypes.byref(self.true_cond)
            )

        def close(self):
            _com_release(self.true_cond)
            _com_release(self.uia)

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

        def create_int_cond(self, prop_id, int_val):
            var = _VARIANT()
            var.vt = 3  # VT_I4
            var.u.lVal = int(int_val)
            cond = ctypes.c_void_p()
            _vtable_call(
                self.uia,
                23,
                ctypes.c_long,
                ctypes.c_int,
                ctypes.POINTER(_VARIANT),
                ctypes.POINTER(ctypes.c_void_p),
            )(self.uia, int(prop_id), ctypes.byref(var), ctypes.byref(cond))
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
        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

        candidates = []
        cutflow_hwnds = []

        def _enum_cb(hwnd, _lp):
            if not _user32.IsWindowVisible(hwnd):
                return True
            n_len = _user32.GetWindowTextLengthW(hwnd)
            t_buf = ctypes.create_unicode_buffer(n_len + 2)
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
            return True

        _user32.EnumWindows(WNDENUMPROC(_enum_cb), 0)
        if not candidates:
            return None, 0, cutflow_hwnds
        candidates.sort(reverse=True)
        return candidates[0][1], candidates[0][2], cutflow_hwnds

    class _NudgeCutFlowGuard:
        """Temporarily moves CutFlow floating dialog aside during Resolve Qt menu/dialog automation."""

        def __init__(self, cutflow_hwnds):
            self._saved = []
            for h in (cutflow_hwnds or []):
                rc = wintypes.RECT()
                if _user32.GetWindowRect(h, ctypes.byref(rc)):
                    w = rc.right - rc.left
                    h_px = rc.bottom - rc.top
                    self._saved.append((h, rc.left, rc.top, w, h_px))
                    _user32.SetWindowPos(h, 0, -3200, rc.top, w, h_px, 0x0014)  # SWP_NOACTIVATE | SWP_NOZORDER

        def __enter__(self):
            if self._saved:
                time.sleep(0.025)
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            for h, left, top, w, h_px in self._saved:
                try:
                    _user32.SetWindowPos(h, 0, left, top, w, h_px, 0x0014)
                except Exception:
                    pass


# ==============================================================================
# WINDOWS NATIVE PHOTO ALBUM UI AUTOMATION WORKFLOW
# ==============================================================================
def _find_visible_clip_view_win(sess, win_el):
    cond = sess.create_str_cond(_UIA_AutomationIdPropertyId, "mediaPoolClipView")
    try:
        views = sess.find_all(win_el, _TreeScope_Descendants, cond)
    finally:
        _com_release(cond)

    best = ctypes.c_void_p()
    best_area = 0
    for v in views:
        l, t, r, b = sess.get_rect(v)
        w, h = r - l, b - t
        if not sess.is_offscreen(v) and w >= 80 and h >= 50 and (w * h) > best_area:
            if best.value:
                _com_release(best)
            best = v
            best_area = w * h
        else:
            _com_release(v)
    return best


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
    """Locate UiPhotoNewPhotoAlbumDlg -> (dlg_el, line_edit_el, btn_create_el)."""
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

        # Fallback: check descendants of main Resolve window directly
        ed = sess.find_first(win_el, _TreeScope_Descendants, cond_edit)
        bt = sess.find_first(win_el, _TreeScope_Descendants, cond_btn)
        if ed.value and bt.value:
            for sr in search_roots:
                _com_release(sr)
            return ctypes.c_void_p(), ed, bt
        _com_release(ed)
        _com_release(bt)
    finally:
        _com_release(cond_edit)
        _com_release(cond_btn)

    for sr in search_roots:
        _com_release(sr)
    return ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p()


def _match_clip_ui_items_win(sess, clip_view_el, target_names):
    """Find child UIA items inside mediaPoolClipView matching target clip names/stems."""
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
        if sess.is_offscreen(ch) or w < 16 or h < 14 or w > 900 or h > 500:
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


def _open_clip_context_menu_win(sess, resolve_hwnd, resolve_pid, cutflow_hwnds, clip_view_el, target_names, folder_clips, mp, first_photo_item, user_had_selection):
    """
    Ensure target photos are selected in mediaPoolClipView and open Resolve's clip context menu
    without clearing multi-selection!
    """
    _user32.SetForegroundWindow(resolve_hwnd)
    time.sleep(0.04)

    matched_els, selected_els = _match_clip_ui_items_win(sess, clip_view_el, target_names)
    click_rect = None

    try:
        # If user hadn't explicitly selected photos in Media Pool, select all target photos now!
        if not user_had_selection:
            if matched_els:
                sess.select_item(matched_els[0], add=False)
                for extra_el in matched_els[1:]:
                    sess.select_item(extra_el, add=True)
                click_rect = sess.get_rect(matched_els[0])
            elif first_photo_item is not None and hasattr(mp, "SetSelectedClip"):
                try:
                    mp.SetSelectedClip(first_photo_item)
                except Exception:
                    pass
        else:
            # Preserve existing multi-selection; pick rect of an already-selected photo item!
            if selected_els:
                click_rect = sess.get_rect(selected_els[0])
            elif matched_els:
                click_rect = sess.get_rect(matched_els[0])

        # Tier A: Try keyboard context menu (VK_APPS, then Shift+F10) when selection is already active
        sess.set_focus(clip_view_el)
        time.sleep(0.03)
        for key_fn in (lambda: _tap_vk(_VK_APPS), lambda: _send_chord(_VK_SHIFT, _VK_F10)):
            key_fn()
            deadline = time.time() + 0.18
            while time.time() < deadline:
                time.sleep(0.035)
                menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
                if menus:
                    # Accept only if it is the selected-clips context menu (contains 'Using Selected' or 'Add Photo')
                    probe = _find_menu_item_in_qmenus_win(
                        sess,
                        menus,
                        lambda n: ("using selected" in n.lower()) or ("add photo" in n.lower()),
                    )
                    if probe.value:
                        _com_release(probe)
                        return menus
                    _tap_vk(_VK_ESCAPE)
                    for m in menus:
                        _com_release(m)
                    time.sleep(0.04)
                    break

        # Tier B: Exact DPI-aware mouse right-click on the selected clip item's center!
        if click_rect is None:
            vl, vt, vr, vb = sess.get_rect(clip_view_el)
            # Estimate tile center inside mediaPoolClipView if custom-painted without child UIA rects
            idx_in_bin = 0
            if first_photo_item is not None and folder_clips:
                first_nm = str(first_photo_item.GetName() or "")
                for idx_c, fc in enumerate(folder_clips):
                    try:
                        if (fc.GetName() or "") == first_nm:
                            idx_in_bin = idx_c
                            break
                    except Exception:
                        pass
            cols = max(1, (vr - vl - 24) // 136)
            col_i = idx_in_bin % cols
            row_i = idx_in_bin // cols
            cx = min(vr - 24, vl + 68 + col_i * 136)
            cy = min(vb - 20, vt + 52 + row_i * 108)
        else:
            cx = (click_rect[0] + click_rect[2]) // 2
            cy = (click_rect[1] + click_rect[3]) // 2

        _user32.SetForegroundWindow(resolve_hwnd)
        time.sleep(0.025)
        _mouse_click_at(cx, cy, right=True, restore_cursor=True)

        deadline = time.time() + 0.45
        while time.time() < deadline:
            time.sleep(0.04)
            menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
            if menus:
                return menus
        return []
    finally:
        seen_ptrs = set()
        for el in matched_els + selected_els:
            if el.value and el.value not in seen_ptrs:
                seen_ptrs.add(el.value)
                _com_release(el)


def _invoke_or_click_menu_item_win(sess, item_el):
    l, t, r, b = sess.get_rect(item_el)
    if sess.invoke(item_el):
        return True
    if r > l and b > t:
        cx, cy = (l + r) // 2, (t + b) // 2
        _mouse_click_at(cx, cy, right=False, restore_cursor=True)
        return True
    return False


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
    Drive DaVinci Resolve 21's native Qt UI on Windows to create a genuine `Photo Album`
    (`Sm2MpPhotoAlbumClip`) or append selected photos via `Add Photo(s) to Album`.
    Returns (ok: bool, message: str).
    """
    if platform.system() != "Windows":
        return False, "Windows UIA driver hanya untuk Windows."

    with _DpiGuard():
        resolve_hwnd, resolve_pid, cutflow_hwnds = _find_resolve_and_cutflow_hwnds()
        if not resolve_hwnd:
            return False, "Jendela utama DaVinci Resolve tidak ditemukan."

        orig_page = None
        switched_to_media = False
        try:
            orig_page = resolve.GetCurrentPage()
        except Exception:
            orig_page = None

        with _NudgeCutFlowGuard(cutflow_hwnds), _WinUIASession() as sess:
            win_el = sess.element_from_hwnd(resolve_hwnd)
            if not win_el.value:
                return False, "Gagal terhubung ke UI DaVinci Resolve."

            clip_view = ctypes.c_void_p()
            try:
                clip_view = _find_visible_clip_view_win(sess, win_el)
                if not clip_view.value:
                    # Media Pool panel is hidden on active page -> open Media Page briefly where Media Pool is always visible!
                    try:
                        resolve.OpenPage("media")
                        switched_to_media = True
                    except Exception:
                        pass
                    deadline = time.time() + 1.0
                    while time.time() < deadline and not clip_view.value:
                        time.sleep(0.08)
                        clip_view = _find_visible_clip_view_win(sess, win_el)

                if not clip_view.value:
                    return (
                        False,
                        "Buka panel Media Pool di DaVinci Resolve, pilih foto, lalu klik '+ Photo Album' kembali.",
                    )

                folder = mp.GetCurrentFolder()
                folder_clips = (folder.GetClipList() or []) if folder else []
                photo_names = []
                for it in photo_items:
                    try:
                        photo_names.append(it.GetName() or "")
                    except Exception:
                        pass

                menus = _open_clip_context_menu_win(
                    sess,
                    resolve_hwnd,
                    resolve_pid,
                    cutflow_hwnds,
                    clip_view,
                    photo_names,
                    folder_clips,
                    mp,
                    photo_items[0] if photo_items else None,
                    user_had_selection=user_had_selection,
                )
                if not menus:
                    return (
                        False,
                        "Gagal membuka menu Photo Album di Media Pool. Pastikan foto terpilih terlihat di Media Pool.",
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
                            _tap_vk(_VK_ESCAPE)
                            return (
                                False,
                                "Menu 'Create New Photo Album Using Selected Clips...' tidak muncul. Pastikan yang dipilih adalah foto di Media Pool.",
                            )
                        try:
                            _invoke_or_click_menu_item_win(sess, create_item)
                        finally:
                            _com_release(create_item)

                        # Wait for UiPhotoNewPhotoAlbumDlg (lineEditName + btnCreate)
                        dlg_el, edt_el, btn_el = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p()
                        deadline = time.time() + 1.4
                        while time.time() < deadline:
                            time.sleep(0.05)
                            dlg_el, edt_el, btn_el = _find_new_photo_album_dialog_win(sess, resolve_pid, win_el)
                            if edt_el.value and btn_el.value:
                                break

                        if not edt_el.value or not btn_el.value:
                            return False, "Dialog 'Create Photo Album' DaVinci Resolve tidak merespons."

                        try:
                            sess.set_focus(edt_el)
                            el_l, el_t, el_r, el_b = sess.get_rect(edt_el)
                            if el_r > el_l and el_b > el_t:
                                _mouse_click_at((el_l + el_r) // 2, (el_t + el_b) // 2, right=False, restore_cursor=True)
                            time.sleep(0.03)
                            _send_chord(_VK_CONTROL, _VK_A)
                            time.sleep(0.02)
                            _tap_vk(_VK_BACK)
                            time.sleep(0.02)
                            _type_unicode_text(album_name)
                            time.sleep(0.04)

                            if not sess.invoke(btn_el):
                                _tap_vk(_VK_RETURN)
                            else:
                                time.sleep(0.06)
                                # Press Enter if dialog still lingered (e.g. focus needed confirmation)
                                d2, e2, b2 = _find_new_photo_album_dialog_win(sess, resolve_pid, win_el)
                                if e2.value:
                                    _tap_vk(_VK_RETURN)
                                _com_release(d2)
                                _com_release(e2)
                                _com_release(b2)
                        finally:
                            _com_release(dlg_el)
                            _com_release(edt_el)
                            _com_release(btn_el)

                        # Confirm new Photo Album item appears in current Media Pool folder
                        deadline = time.time() + 1.2
                        created_ok = False
                        while time.time() < deadline:
                            time.sleep(0.06)
                            cur_f = mp.GetCurrentFolder()
                            for c_it in ((cur_f.GetClipList() or []) if cur_f else []):
                                try:
                                    if (c_it.GetName() or "").strip() == album_name:
                                        if album_checker_fn is None or album_checker_fn(c_it):
                                            created_ok = True
                                            break
                                except Exception:
                                    pass
                            if created_ok:
                                break

                        if not created_ok:
                            return (
                                False,
                                f"Photo Album '{album_name}' gagal dibuat (pastikan nama '{album_name}' belum terpakai).",
                            )
                        return True, f"Photo Album '{album_name}' berhasil dibuat ({len(photo_items)} foto)."

                    else:
                        # --- ADD SELECTED PHOTOS TO EXISTING PHOTO ALBUM ---
                        add_sub_item = _find_menu_item_in_qmenus_win(
                            sess,
                            menus,
                            lambda n: ("add photo" in n.lower() and "album" in n.lower()),
                        )
                        if not add_sub_item.value:
                            _tap_vk(_VK_ESCAPE)
                            return (
                                False,
                                f"Menu 'Add Photo(s) to Album' tidak tersedia untuk menambahkan foto ke '{album_name}'.",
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
                                    _tap_vk(_VK_ESCAPE)
                                    return False, f"Photo Album '{album_name}' tidak ditemukan di daftar 'Add Photo(s) to Album'."
                                try:
                                    _invoke_or_click_menu_item_win(sess, target_alb_item)
                                finally:
                                    _com_release(target_alb_item)
                            finally:
                                for am in all_menus:
                                    _com_release(am)
                        finally:
                            _com_release(add_sub_item)

                        time.sleep(0.15)
                        # Open the updated Photo Album so it becomes active immediately
                        _open_existing_album_item_in_view_win(
                            sess, resolve_hwnd, resolve_pid, cutflow_hwnds, clip_view, album_name
                        )
                        return True, f"+{len(photo_items)} foto ditambahkan ke Photo Album '{album_name}'."
                finally:
                    for m in menus:
                        _com_release(m)
            finally:
                _com_release(clip_view)
                _com_release(win_el)
                if switched_to_media and orig_page in ("photo", "color"):
                    try:
                        resolve.OpenPage(orig_page)
                    except Exception:
                        pass


def _open_existing_album_item_in_view_win(sess, resolve_hwnd, resolve_pid, cutflow_hwnds, clip_view_el, album_name):
    matched, _ = _match_clip_ui_items_win(sess, clip_view_el, [album_name])
    if not matched:
        return False
    try:
        l, t, r, b = sess.get_rect(matched[0])
        if r > l and b > t:
            cx, cy = (l + r) // 2, (t + b) // 2
            _user32.SetForegroundWindow(resolve_hwnd)
            _mouse_click_at(cx, cy, right=True, restore_cursor=True)
            time.sleep(0.12)
            menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
            try:
                open_it = _find_menu_item_in_qmenus_win(sess, menus, lambda n: n.strip().lower() == "open album")
                if open_it.value:
                    try:
                        _invoke_or_click_menu_item_win(sess, open_it)
                        return True
                    finally:
                        _com_release(open_it)
                _tap_vk(_VK_ESCAPE)
            finally:
                for m in menus:
                    _com_release(m)
            _mouse_click_at(cx, cy, right=False, double=True, restore_cursor=True)
            return True
    finally:
        for el in matched:
            _com_release(el)
    return False


def open_existing_photo_album_win_uia(resolve, album_name):
    """Open an existing Photo Album item in Media Pool so it becomes the active Photo Album."""
    if platform.system() != "Windows":
        return False
    with _DpiGuard():
        resolve_hwnd, resolve_pid, cutflow_hwnds = _find_resolve_and_cutflow_hwnds()
        if not resolve_hwnd:
            return False
        with _NudgeCutFlowGuard(cutflow_hwnds), _WinUIASession() as sess:
            win_el = sess.element_from_hwnd(resolve_hwnd)
            if not win_el.value:
                return False
            clip_view = _find_visible_clip_view_win(sess, win_el)
            try:
                if not clip_view.value:
                    return False
                return _open_existing_album_item_in_view_win(
                    sess, resolve_hwnd, resolve_pid, cutflow_hwnds, clip_view, album_name
                )
            finally:
                _com_release(clip_view)
                _com_release(win_el)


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
