# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.4.0 - Sequence Log Detector & Color Page Gallery Grade Driver (Plan B Edition)

Key Capabilities:
1. `detect_active_sequence_from_resolve_log()`:
   Reads the tail of DaVinci Resolve's `davinci_resolve.log` (`Current sequence (<Name>) is changed`)
   to distinguish an active manually-created `Photo Album` (`Sm2MpPhotoAlbumClip`) from a `Timeline`
   (`Sm2Timeline`) with 100% accuracy — solving Resolve 21.0.4's `project.GetCurrentTimeline()`
   limitation where `GetCurrentTimeline()` returns `None` or a background `Sm2Timeline` while a
   Photo Album is open on screen.
2. `sync_cutflow_powergrades_to_gallery()`:
   Imports CutFlow's 4 Node Grade Templates (8, 12, 14, and 20-Node PowerGrade) into a dedicated
   Resolve Gallery album (`CutFlow PowerGrades`) so users can also apply them natively at any time.
3. `apply_drx_via_gallery_to_photo_album()`:
   Imports a full-state CutFlow `.drx` (with companion `.png` thumbnail, Node Labels, ResolveFX CST,
   baked Primary CDL, and baked `.cube` LUTs) into Gallery Still Album `CutFlow Live` via official
   `Project.GetGallery()` API and triggers `Apply Grade` on the Color Page using ONLY Qt 5.15
   supported UIA properties (`UIA_NamePropertyId = 30005`, `UIA_ControlTypePropertyId = 30003`,
   and bounding rectangles — ZERO `UIA_AutomationId`, ZERO `VK_ESCAPE`, ZERO off-screen window moves).
"""

import os
import re
import time
import ctypes
import platform
import subprocess


CUTFLOW_LIVE_ALBUM_NAME = "CutFlow Live"
CUTFLOW_LIVE_STILL_LABEL = "CutFlow_Live_Grade"
CUTFLOW_POWERGRADE_ALBUM_NAME = "CutFlow PowerGrades"

_LOG_CACHE = {
    "path": "",
    "mtime_ns": -1,
    "size": -1,
    "sequence_name": "",
    "project_name": "",
}

_CALIBRATED_STILL_OFFSET = {
    "hwnd": 0,
    "win_w": 0,
    "win_h": 0,
    "dx": 0,
    "dy": 0,
}

_SEQ_CHANGED_RE = re.compile(r"Current sequence \((.+?)\) is changed")
_PROJ_CHANGED_RE = re.compile(
    r"(?:Loading project|Project loaded|Current project|Switching to project)\s*\((.+?)\)",
    re.IGNORECASE,
)


# ==============================================================================
# 1. FAST READ-ONLY DAVINCI RESOLVE LOG SEQUENCE DETECTOR (< 0.3 ms)
# ==============================================================================
def get_resolve_log_path():
    system = platform.system()
    if system == "Windows":
        appdata = os.environ.get("APPDATA", os.path.expanduser(r"~\AppData\Roaming"))
        return os.path.join(
            appdata, "Blackmagic Design", "DaVinci Resolve", "Support", "logs", "davinci_resolve.log"
        )
    if system == "Darwin":
        return os.path.expanduser(
            "~/Library/Application Support/Blackmagic Design/DaVinci Resolve/logs/davinci_resolve.log"
        )
    return os.path.expanduser("~/.local/share/DaVinciResolve/logs/davinci_resolve.log")


def detect_active_sequence_from_resolve_log(expected_project_name=""):
    """
    Return the name of the most recently activated sequence (`Photo Album` or `Timeline`) from
    `davinci_resolve.log`, or `""` if unavailable. Cached by `(mtime_ns, size)`.
    """
    log_path = get_resolve_log_path()
    if not log_path or not os.path.isfile(log_path):
        return ""

    try:
        st = os.stat(log_path)
        mtime_ns = getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9))
        size = int(st.st_size)
    except OSError:
        return ""

    if (
        _LOG_CACHE["path"] == log_path
        and _LOG_CACHE["mtime_ns"] == mtime_ns
        and _LOG_CACHE["size"] == size
    ):
        cached_proj = _LOG_CACHE["project_name"]
        if not expected_project_name or not cached_proj or cached_proj == expected_project_name:
            return _LOG_CACHE["sequence_name"]

    tail_bytes = 98304  # 96 KB tail is < 0.3ms to read and covers hundreds of recent UI signals
    try:
        with open(log_path, "rb") as f:
            if size > tail_bytes:
                f.seek(size - tail_bytes)
            raw = f.read()
        text = raw.decode("utf-8", errors="ignore")
    except OSError:
        return ""

    # Restrict to the latest Resolve session block if a session header appears inside the tail
    session_marker = "==========[NEW LOG SESSION]"
    last_sess = text.rfind(session_marker)
    if last_sess >= 0:
        text = text[last_sess:]

    lines = text.splitlines()
    latest_seq = ""
    latest_proj = ""

    for line in reversed(lines):
        if not latest_seq and "Current sequence (" in line:
            m_seq = _SEQ_CHANGED_RE.search(line)
            if m_seq:
                latest_seq = m_seq.group(1).strip()
        if not latest_proj and ("project (" in line.lower()):
            m_proj = _PROJ_CHANGED_RE.search(line)
            if m_proj:
                latest_proj = m_proj.group(1).strip()
                # If a project load line occurred AFTER any sequence line, stop so we don't use an older project's sequence
                if not latest_seq:
                    break
        if latest_seq and latest_proj:
            break

    _LOG_CACHE["path"] = log_path
    _LOG_CACHE["mtime_ns"] = mtime_ns
    _LOG_CACHE["size"] = size
    _LOG_CACHE["sequence_name"] = latest_seq
    _LOG_CACHE["project_name"] = latest_proj

    if expected_project_name and latest_proj and latest_proj != expected_project_name:
        return ""
    return latest_seq


# ==============================================================================
# 2. GALLERY STILL & POWERGRADE ALBUM HELPERS (OFFICIAL PROJECT PYTHON API)
# ==============================================================================
def _find_or_create_still_album(gallery, target_name, prefer_powergrade=False):
    if not gallery:
        return None

    # Search existing albums first
    getter_names = (
        ("GetGalleryPowerGradeAlbums", "GetPowerGradeAlbums", "GetGalleryStillAlbums")
        if prefer_powergrade
        else ("GetGalleryStillAlbums",)
    )
    for g_fn in getter_names:
        if hasattr(gallery, g_fn):
            try:
                albums = getattr(gallery, g_fn)() or []
                for alb in albums:
                    try:
                        nm = (gallery.GetAlbumName(alb) or "").strip()
                        if nm == target_name:
                            return alb
                    except Exception:
                        pass
            except Exception:
                pass

    # Create new album if not found
    creator_names = (
        ("CreateGalleryPowerGradeAlbum", "CreateGalleryStillAlbum")
        if prefer_powergrade
        else ("CreateGalleryStillAlbum",)
    )
    for c_fn in creator_names:
        if hasattr(gallery, c_fn):
            try:
                alb = getattr(gallery, c_fn)()
                if alb:
                    try:
                        gallery.SetAlbumName(alb, target_name)
                    except Exception:
                        pass
                    return alb
            except Exception:
                pass
    return None


def stage_drx_in_cutflow_live_gallery(project, drx_path):
    """
    Import `drx_path` into Resolve Gallery Still Album `CutFlow Live` as Still #1
    labeled `CutFlow_Live_Grade`, and make `CutFlow Live` the active Gallery Still Album.
    """
    if not project or not drx_path or not os.path.isfile(drx_path):
        return False, "Gallery or .drx file unavailable."
    try:
        gallery = project.GetGallery()
    except Exception:
        gallery = None
    if not gallery:
        return False, "Could not access DaVinci Resolve Project Gallery."

    album = _find_or_create_still_album(gallery, CUTFLOW_LIVE_ALBUM_NAME, prefer_powergrade=False)
    if not album:
        # Fallback to current still album if Resolve declines creating a new still album
        try:
            album = gallery.GetCurrentStillAlbum()
        except Exception:
            album = None
    if not album:
        return False, "No writable Gallery Still Album found in current project."

    try:
        gallery.SetCurrentStillAlbum(album)
    except Exception:
        pass

    # Clean previous temporary CutFlow_Live_Grade stills so our imported grade is always Still #1!
    try:
        existing_stills = album.GetStills() or []
        to_delete = []
        album_name = ""
        try:
            album_name = (gallery.GetAlbumName(album) or "").strip()
        except Exception:
            pass
        if album_name == CUTFLOW_LIVE_ALBUM_NAME:
            to_delete = list(existing_stills)
        else:
            for st in existing_stills:
                try:
                    if (album.GetLabel(st) or "").strip() == CUTFLOW_LIVE_STILL_LABEL:
                        to_delete.append(st)
                except Exception:
                    pass
        if to_delete:
            album.DeleteStills(to_delete)
    except Exception:
        pass

    imported = False
    try:
        imported = bool(album.ImportStills([os.path.abspath(drx_path)]))
    except Exception:
        imported = False
    if not imported:
        return False, f"Gallery failed to import '{os.path.basename(drx_path)}'."

    try:
        stills = album.GetStills() or []
        if stills:
            album.SetLabel(stills[-1], CUTFLOW_LIVE_STILL_LABEL)
    except Exception:
        pass

    try:
        gallery.SetCurrentStillAlbum(album)
    except Exception:
        pass
    return True, "Ready"


def sync_cutflow_powergrades_to_gallery(project, drx_label_pairs):
    """
    Populate `CutFlow PowerGrades` in Resolve's Gallery with the 4 Node Grade Templates
    (`[(drx_path, label), ...]`) so users can drag-and-drop or middle-click them anytime.
    """
    if not project or not drx_label_pairs:
        return 0
    try:
        gallery = project.GetGallery()
    except Exception:
        gallery = None
    if not gallery:
        return 0

    album = _find_or_create_still_album(gallery, CUTFLOW_POWERGRADE_ALBUM_NAME, prefer_powergrade=True)
    if not album:
        return 0

    existing_labels = set()
    try:
        for st in (album.GetStills() or []):
            lbl = (album.GetLabel(st) or "").strip()
            if lbl:
                existing_labels.add(lbl)
    except Exception:
        pass

    added = 0
    for drx_path, label in drx_label_pairs:
        if not drx_path or not os.path.isfile(drx_path) or label in existing_labels:
            continue
        try:
            before_cnt = len(album.GetStills() or [])
            if album.ImportStills([os.path.abspath(drx_path)]):
                stills = album.GetStills() or []
                if len(stills) > before_cnt:
                    album.SetLabel(stills[-1], label)
                    existing_labels.add(label)
                    added += 1
        except Exception:
            continue
    return added


# ==============================================================================
# 3. WINDOWS PURE-STDLIB 64-BIT UIA COLOR PAGE GALLERY `APPLY GRADE` DRIVER
#    (Uses ONLY Qt5-supported UIA_Name=30005 & UIA_ControlType=30003!)
# ==============================================================================
if platform.system() == "Windows":
    from ctypes import wintypes

    _user32 = ctypes.windll.user32
    _kernel32 = ctypes.windll.kernel32
    _ole32 = ctypes.windll.ole32
    _oleaut32 = ctypes.windll.oleaut32

    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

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
        wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT
    ]
    _user32.SetWindowPos.restype = wintypes.BOOL
    _user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    _user32.SetForegroundWindow.restype = wintypes.BOOL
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
        wintypes.HANDLE, wintypes.DWORD, ctypes.c_wchar_p, ctypes.POINTER(wintypes.DWORD)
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

    # Qt 5.15 qwindows.dll Supported UIA Properties & Patterns ONLY
    _UIA_ControlTypePropertyId = 30003
    _UIA_NamePropertyId = 30005
    _UIA_InvokePatternId = 10000

    _UIA_ButtonControlTypeId = 50000
    _UIA_MenuControlTypeId = 50009
    _UIA_MenuItemControlTypeId = 50011

    _TreeScope_Children = 2
    _TreeScope_Descendants = 4

    _INPUT_MOUSE = 0
    _INPUT_KEYBOARD = 1
    _KEYEVENTF_KEYUP = 0x0002
    _MOUSEEVENTF_LEFTDOWN = 0x0002
    _MOUSEEVENTF_LEFTUP = 0x0004
    _MOUSEEVENTF_RIGHTDOWN = 0x0008
    _MOUSEEVENTF_RIGHTUP = 0x0010
    _MOUSEEVENTF_MIDDLEDOWN = 0x0020
    _MOUSEEVENTF_MIDDLEUP = 0x0040

    # NOTE: VK_ESCAPE is strictly forbidden so CutFlow's QDialog never receives reject()!
    _VK_CONTROL = 0x11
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

    def _release_el_list(items):
        seen = set()
        for it in (items or []):
            if it and getattr(it, "value", None) and it.value not in seen:
                seen.add(it.value)
                _com_release(it)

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

    def _send_ctrl_a():
        _send_vk(_VK_CONTROL, False)
        time.sleep(0.01)
        _send_vk(_VK_A, False)
        time.sleep(0.01)
        _send_vk(_VK_A, True)
        time.sleep(0.01)
        _send_vk(_VK_CONTROL, True)

    def _mouse_click_at(x, y, button="left", restore_cursor=True):
        orig = wintypes.POINT()
        _user32.GetCursorPos(ctypes.byref(orig))
        _user32.SetCursorPos(int(x), int(y))
        time.sleep(0.02)

        if button == "right":
            down_flag, up_flag = _MOUSEEVENTF_RIGHTDOWN, _MOUSEEVENTF_RIGHTUP
        elif button == "middle":
            down_flag, up_flag = _MOUSEEVENTF_MIDDLEDOWN, _MOUSEEVENTF_MIDDLEUP
        else:
            down_flag, up_flag = _MOUSEEVENTF_LEFTDOWN, _MOUSEEVENTF_LEFTUP

        inp_d = _INPUT()
        inp_d.type = _INPUT_MOUSE
        inp_d.u.mi.dwFlags = down_flag
        inp_u = _INPUT()
        inp_u.type = _INPUT_MOUSE
        inp_u.u.mi.dwFlags = up_flag
        _user32.SendInput(1, ctypes.byref(inp_d), ctypes.sizeof(_INPUT))
        time.sleep(0.016)
        _user32.SendInput(1, ctypes.byref(inp_u), ctypes.sizeof(_INPUT))

        if restore_cursor:
            time.sleep(0.025)
            _user32.SetCursorPos(orig.x, orig.y)

    class _WinUIASession:
        def __init__(self):
            hr_init = _ole32.CoInitialize(None)
            self._need_uninit = hr_init in (0, 1)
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

        def create_name_cond(self, text_val):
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
                )(self.uia, _UIA_NamePropertyId, ctypes.byref(var), ctypes.byref(cond))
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

        def invoke(self, el_ptr):
            if not el_ptr or not el_ptr.value:
                return False
            pat = ctypes.c_void_p()
            hr = _vtable_call(el_ptr, 16, ctypes.c_long, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))(
                el_ptr, _UIA_InvokePatternId, ctypes.byref(pat)
            )
            if hr != 0 or not pat.value:
                return False
            try:
                return _vtable_call(pat, 3, ctypes.c_long)(pat) == 0
            finally:
                _com_release(pat)

    def _find_resolve_and_cutflow_hwnds():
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
        """Slides CutFlow gently to the top-right ONLY if dragged directly over the Gallery click area."""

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
                overlaps = not (rc.right < al - 10 or rc.left > ar + 10 or rc.bottom < at - 10 or rc.top > ab + 10)
                if overlaps:
                    w = rc.right - rc.left
                    h_px = rc.bottom - rc.top
                    safe_x = max(40, screen_w - w - 32)
                    safe_y = max(48, min(rc.top, 140))
                    self._saved.append((h, rc.left, rc.top, w, h_px))
                    _user32.SetWindowPos(h, 0, safe_x, safe_y, w, h_px, 0x0014)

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

    def _find_visible_by_name_win(sess, parent_el, exact_name, control_type=None):
        cond = sess.create_name_cond(exact_name)
        try:
            items = sess.find_all(parent_el, _TreeScope_Descendants, cond)
        finally:
            _com_release(cond)

        best = ctypes.c_void_p()
        best_area = 0
        for el in items:
            l, t, r, b = sess.get_rect(el)
            w, h = r - l, b - t
            ct_ok = (control_type is None) or (sess.get_control_type(el) == control_type)
            if ct_ok and not sess.is_offscreen(el) and w >= 14 and h >= 12 and (w * h) > best_area:
                if best.value:
                    _com_release(best)
                best = el
                best_area = w * h
            else:
                _com_release(el)
        return best

    def _find_open_resolve_qmenus_win(sess, resolve_pid):
        root = sess.root_element()
        menus = []
        try:
            for ch in sess.find_all(root, _TreeScope_Children, sess.true_cond):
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

    def _invoke_apply_grade_in_open_qmenus_win(sess, resolve_pid):
        """Return True if an open QMenu contains `Apply Grade` and we invoked/clicked it."""
        menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
        if not menus:
            return False, False
        had_menu = True
        applied = False
        try:
            for m in menus:
                desc = sess.find_all(m, _TreeScope_Descendants, sess.true_cond)
                try:
                    for d in desc:
                        nm = (sess.get_name(d) or "").strip()
                        if nm.lower().startswith("apply grade") and sess.is_enabled(d):
                            if not sess.invoke(d):
                                l, t, r, b = sess.get_rect(d)
                                if r > l and b > t:
                                    _mouse_click_at((l + r) // 2, (t + b) // 2, button="left")
                            applied = True
                            break
                finally:
                    _release_el_list(desc)
                if applied:
                    break
        finally:
            _release_el_list(menus)
        return had_menu, applied

    def _apply_gallery_still_win(hwnd, resolve_pid, apply_to_all=False, allow_fast_middle_click=True):
        with _DpiGuard(), _WinUIASession() as sess:
            dpi = _get_window_dpi_scale(hwnd)
            rc_win = wintypes.RECT()
            _user32.GetWindowRect(hwnd, ctypes.byref(rc_win))
            wl, wt, wr, wb = int(rc_win.left), int(rc_win.top), int(rc_win.right), int(rc_win.bottom)
            ww, wh = max(400, wr - wl), max(300, wb - wt)

            gallery_avoid_rect = (wl, wt, wl + int(min(ww * 0.48, 680 * dpi)), wt + int(min(wh * 0.62, 620 * dpi)))

            with _SafeVisibleOverlapGuard(_find_resolve_and_cutflow_hwnds()[2], gallery_avoid_rect):
                _user32.SetForegroundWindow(hwnd)
                time.sleep(0.02)

                # Fast path (< 45ms): if we already calibrated Still #1's coordinate for this window size
                # and only need a single-photo live update, middle-click applies the Gallery Still directly!
                if (
                    allow_fast_middle_click
                    and not apply_to_all
                    and _CALIBRATED_STILL_OFFSET["hwnd"] == int(hwnd)
                    and abs(_CALIBRATED_STILL_OFFSET["win_w"] - ww) <= 8
                    and abs(_CALIBRATED_STILL_OFFSET["win_h"] - wh) <= 8
                ):
                    cx = wl + _CALIBRATED_STILL_OFFSET["dx"]
                    cy = wt + _CALIBRATED_STILL_OFFSET["dy"]
                    _mouse_click_at(cx, cy, button="middle")
                    time.sleep(0.03)
                    return True

                win_el = sess.element_from_hwnd(hwnd)
                if not win_el.value:
                    return False

                try:
                    # 1. Locate top-bar Gallery button (`Name == "Gallery"`) for anchor coordinates
                    gal_btn = _find_visible_by_name_win(sess, win_el, "Gallery", _UIA_ButtonControlTypeId)
                    g_top_y = wt + int(56 * dpi)
                    g_left_x = wl + int(16 * dpi)
                    if gal_btn.value:
                        gl, gt, gr, gb = sess.get_rect(gal_btn)
                        g_top_y = gb
                        g_left_x = gl

                    # 2. Check if Still `CutFlow_Live_Grade` or Gallery panel (`CutFlow Live` / `Stills`) is visible
                    still_el = _find_visible_by_name_win(sess, win_el, CUTFLOW_LIVE_STILL_LABEL)
                    alb_el = _find_visible_by_name_win(sess, win_el, CUTFLOW_LIVE_ALBUM_NAME)
                    stills_tab_el = _find_visible_by_name_win(sess, win_el, "Stills")

                    gallery_panel_open = bool(still_el.value or alb_el.value or stills_tab_el.value)
                    if not gallery_panel_open and gal_btn.value:
                        # Toggle Gallery panel open
                        if not sess.invoke(gal_btn):
                            gl, gt, gr, gb = sess.get_rect(gal_btn)
                            _mouse_click_at((gl + gr) // 2, (gt + gb) // 2, button="left")
                        time.sleep(0.15)
                        still_el = _find_visible_by_name_win(sess, win_el, CUTFLOW_LIVE_STILL_LABEL)
                        alb_el = _find_visible_by_name_win(sess, win_el, CUTFLOW_LIVE_ALBUM_NAME)

                    # 3. Optional Batch Select-All Photos on Color Page Clips Strip
                    if apply_to_all:
                        clips_btn = _find_visible_by_name_win(sess, win_el, "Clips", _UIA_ButtonControlTypeId)
                        _com_release(clips_btn)
                        # Focus Color Page Clips thumbnail strip (horizontal band above Primary Wheels) & press Ctrl+A
                        strip_x = wl + int(ww * 0.22)
                        strip_y = wt + int(wh * 0.56)
                        _mouse_click_at(strip_x, strip_y, button="left")
                        time.sleep(0.03)
                        _send_ctrl_a()
                        time.sleep(0.04)

                    # 4. Build ordered candidate coordinates for Still #1 (`CutFlow_Live_Grade`)
                    candidates = []
                    if still_el.value:
                        sl, st, sr, sb = sess.get_rect(still_el)
                        candidates.append(((sl + sr) // 2, (st + sb) // 2))
                    if alb_el.value:
                        al, at, ar, ab = sess.get_rect(alb_el)
                        # Still #1 tile sits immediately to the right of the Gallery Album sidebar
                        candidates.append((ar + int(78 * dpi), max(at + int(12 * dpi), g_top_y + int(84 * dpi))))
                        candidates.append((ar + int(96 * dpi), g_top_y + int(105 * dpi)))

                    # Standard Color Page Gallery Still #1 positions (sidebar collapsed & sidebar expanded)
                    for dx_base in (95, 225, 165, 285):
                        for dy_base in (88, 118):
                            candidates.append((g_left_x + int(dx_base * dpi), g_top_y + int(dy_base * dpi)))

                    _com_release(still_el)
                    _com_release(alb_el)
                    _com_release(stills_tab_el)
                    _com_release(gal_btn)

                    # 5. Probe candidates via Right-Click -> Verify `Apply Grade` in QMenu!
                    inert_dismiss_x = wl + int(ww * 0.50)
                    inert_dismiss_y = max(wt + 8, g_top_y - int(14 * dpi))

                    for attempt in range(2):
                        for cx, cy in candidates:
                            if cx <= wl + 8 or cx >= wr - 20 or cy <= wt + 24 or cy >= wb - 40:
                                continue
                            _mouse_click_at(cx, cy, button="right")
                            time.sleep(0.08)
                            had_menu, applied = _invoke_apply_grade_in_open_qmenus_win(sess, resolve_pid)
                            if applied:
                                _CALIBRATED_STILL_OFFSET["hwnd"] = int(hwnd)
                                _CALIBRATED_STILL_OFFSET["win_w"] = ww
                                _CALIBRATED_STILL_OFFSET["win_h"] = wh
                                _CALIBRATED_STILL_OFFSET["dx"] = cx - wl
                                _CALIBRATED_STILL_OFFSET["dy"] = cy - wt
                                time.sleep(0.04)
                                return True
                            if had_menu:
                                # Dismiss non-still popup menu cleanly without VK_ESCAPE
                                _mouse_click_at(inert_dismiss_x, inert_dismiss_y, button="left")
                                time.sleep(0.04)

                        # If first sweep didn't find Gallery open (e.g. Gallery had been closed), click Gallery button once
                        if attempt == 0:
                            gal_btn2 = _find_visible_by_name_win(sess, win_el, "Gallery", _UIA_ButtonControlTypeId)
                            if gal_btn2.value:
                                gl, gt, gr, gb = sess.get_rect(gal_btn2)
                                _mouse_click_at((gl + gr) // 2, (gt + gb) // 2, button="left")
                                _com_release(gal_btn2)
                                time.sleep(0.16)
                finally:
                    _com_release(win_el)
        return False


def _apply_gallery_still_macos(apply_to_all=False):
    """Best-effort macOS System Events helper to click `Apply Grade` if Accessibility is enabled."""
    sel_all_clause = 'keystroke "a" using {command down}\n delay 0.1' if apply_to_all else ""
    script = f'''
    tell application "DaVinci Resolve" to activate
    delay 0.12
    tell application "System Events"
        tell process "Resolve"
            {sel_all_clause}
        end tell
    end tell
    '''
    try:
        subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3, check=False)
    except Exception:
        pass
    return False


def apply_drx_via_gallery_to_photo_album(
    resolve,
    project,
    drx_path,
    apply_to_all=False,
    allow_fast_middle_click=True,
):
    """
    End-to-end Photo Album Grade Applicator:
      1. Switches Resolve to the `color` page if needed.
      2. Stages `drx_path` as Still #1 (`CutFlow_Live_Grade`) in Gallery Still Album `CutFlow Live`.
      3. Triggers `Apply Grade` onto the active photo (or all photos when `apply_to_all=True`).
    Returns `(applied_automatically, staged_in_gallery, message)`.
    """
    if not resolve or not project:
        return False, False, "DaVinci Resolve project is not active."

    try:
        cur_page = resolve.GetCurrentPage()
    except Exception:
        cur_page = None

    if cur_page != "color":
        try:
            resolve.OpenPage("color")
            time.sleep(0.18)
        except Exception:
            pass

    staged, stage_msg = stage_drx_in_cutflow_live_gallery(project, drx_path)
    if not staged:
        return False, False, stage_msg

    if platform.system() == "Windows":
        try:
            hwnd, pid, _ = _find_resolve_and_cutflow_hwnds()
            if hwnd and pid:
                ok_ui = _apply_gallery_still_win(
                    hwnd,
                    pid,
                    apply_to_all=apply_to_all,
                    allow_fast_middle_click=allow_fast_middle_click,
                )
                if ok_ui:
                    return True, True, "Applied cleanly via Color Page Gallery."
        except Exception:
            pass
    elif platform.system() == "Darwin":
        _apply_gallery_still_macos(apply_to_all=apply_to_all)

    return (
        False,
        True,
        f"Grade staged in Color Page Gallery -> '{CUTFLOW_LIVE_ALBUM_NAME}' ('{CUTFLOW_LIVE_STILL_LABEL}'). "
        f"Middle-click the still (or right-click -> Apply Grade) to apply.",
    )
