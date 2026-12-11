# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.4.0 - DaVinci Resolve 21 Studio API Bridge (Plan B + Multi-Template PowerGrade)

Upgrades in v1.4.0:
1. Plan B Reliable Sequence Detection (`Photo Album` vs `Video Timeline`):
   - Cross-references `detect_active_sequence_from_resolve_log()` (`Current sequence (<Name>) is changed`)
     with `list_existing_photo_album_names()` (`Sm2MpPhotoAlbumClip`) and `_get_all_sm2timeline_names()`
     (`Sm2Timeline`) so manually created Photo Albums and Timelines are detected accurately without
     ever confusing an open Photo Album with a background Timeline.
2. Full Photo Album Grading Support (`PhotoAlbumVirtualClipProxy` + Color Page Gallery Driver):
   - Compiles full-state `.drx` grades (Node Labels, ResolveFX CST In/Out, Primary CDL, and 3D `.cube`
     LUTs) and applies them to Photo Albums on the Color Page via `Project.GetGallery()` + Gallery
     `Apply Grade` (single photo or Batch Apply to All Photos).
3. Multi-Template Role Routing (8-Node Simple, 12-Node Standard, 14-Node Masking, 20-Node Effect PowerGrade):
   - Dynamically routes every slider, FX toggle (Denoise, Halation, Glow, Vignette, Blur), 8-Channel HSL,
     4-Zone Shadow/Tone, Before/After compare, 60fps Mode, and Creative LUT to the exact node index of
     the active Node Grade Template.
"""

import os
import re
import json
import math
import platform
import tempfile

from .constants import (
    DEFAULT_NODE_TEMPLATE_LABEL,
    INSTALLED_CUTFLOW_COPY_DIR,
    INSTALLED_CUTFLOW_DYNAMIC_LUT_DIR,
    INSTALLED_CUTFLOW_SYSTEM_LUT_DIR,
    MASTER_TEMPLATES,
    MASTER_TEMPLATES_DIR,
    METADATA_STATE_KEY,
    NODE_GRADE_TEMPLATES,
    NODE_PARAM_HINTS,
    RESOLVE_LUT_ROOT,
    STATE_CACHE_DIR,
    STILL_PHOTO_EXTENSIONS,
    TEMP_DIR,
    USER_CUSTOM_LUTS_DIR,
    VIDEO_MEDIA_EXTENSIONS,
    detect_node_template_id_by_count,
    format_cutflow_lut_filename,
    make_default_clip_state,
    make_default_hsl_dict,
    resolve_camera_info,
    resolve_camera_label,
    resolve_node_template_info,
    resolve_node_template_label,
    resolve_template_info,
    resolve_template_label,
)
from ..color_engine.system_luts import (
    bake_node09_hsl_lut,
    bake_node10_tone_lut,
    build_all_system_luts,
    is_hsl_neutral,
    is_tone_neutral,
)
from ..color_engine.drx_builder import build_cutflow_12node_drx
from .photo_album_driver import (
    apply_drx_via_gallery_to_photo_album,
    detect_active_sequence_from_resolve_log,
    sync_cutflow_powergrades_to_gallery,
)


def sanitize_filename(raw_text, max_len=40):
    cleaned = re.sub(r"[^A-Za-z0-9_\-]+", "_", str(raw_text or "clip")).strip("_")
    return cleaned[:max_len] or "clip"


def acquire_resolve_context():
    """Safely acquire resolve, fusion, and bmd globals inside Resolve's Python environment."""
    res = globals().get("resolve")
    fus = globals().get("fusion") or globals().get("fu")
    bmd_mod = globals().get("bmd")
    app_obj = globals().get("app")

    if res is None and app_obj is not None:
        try:
            res = app_obj.GetResolve()
        except Exception:
            pass

    if res is None:
        try:
            import DaVinciResolveScript as dvr_script
            res = dvr_script.scriptapp("Resolve")
        except Exception:
            pass

    if fus is None and res is not None:
        try:
            fus = res.Fusion()
        except Exception:
            pass

    return res, fus, bmd_mod


class PhotoAlbumVirtualClipProxy:
    """
    Lightweight proxy representing the active DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`)
    in Resolve 21.0.4, where `project.GetCurrentTimeline()` only returns `Sm2Timeline` objects.
    Allows state persistence, Reference Color Match, live sliders, LUT selection, Before/After,
    and Batch Apply to operate seamlessly via full-state `.drx` Gallery application.
    """

    is_photo_album_proxy = True

    def __init__(self, project, album_name, mp_album_item=None):
        self.project = project
        self.album_name = str(album_name or "Photo Album 1").strip()
        self._mp_item = mp_album_item
        proj_name = "Project"
        try:
            proj_name = project.GetName() or "Project"
        except Exception:
            pass
        self._uid = f"photo_album__{sanitize_filename(proj_name, 20)}__{sanitize_filename(self.album_name, 32)}"

    def GetName(self):
        return self.album_name

    def GetUniqueId(self):
        return self._uid

    def GetMediaPoolItem(self):
        return self._mp_item

    def __eq__(self, other):
        return isinstance(other, PhotoAlbumVirtualClipProxy) and other._uid == self._uid


class ResolveBridge:
    """Controller for CutFlow's Multi-Template PowerGrade pipeline across Photo Albums & Timelines."""

    def __init__(self, resolve_obj, lut_catalog=None):
        self.resolve = resolve_obj
        self.lut_catalog = lut_catalog
        self._lut_list_refreshed = False
        self._gallery_powergrades_synced_proj = ""
        self._last_photo_album_notice = ""

    # --------------------------------------------------------------------------
    # System LUT & Gallery PowerGrade Readiness
    # --------------------------------------------------------------------------
    def ensure_system_luts_ready(self, project=None, force_refresh=False):
        for target_dir in (INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, os.path.join(TEMP_DIR, "CutFlow_System")):
            try:
                build_all_system_luts(target_dir)
                break
            except Exception:
                continue

        if project and (force_refresh or not self._lut_list_refreshed):
            try:
                project.RefreshLUTList()
                self._lut_list_refreshed = True
            except Exception:
                pass

    def ensure_default_master_drx_files(self):
        """
        Pre-generate all 4 Multi-Level Node Grade `.drx` templates (`8, 12, 14, 20 Nodes`)
        plus the 3 Output Color Space `.drx` files in `~/CutFlow_Studio/Master_Templates/`.
        """
        generated = []
        for n_lbl, n_info in NODE_GRADE_TEMPLATES.items():
            dst = os.path.join(MASTER_TEMPLATES_DIR, n_info["file"])
            try:
                build_cutflow_12node_drx(
                    dst,
                    template_label="Standard Video (Rec.709)",
                    camera_label="Standard / Non-LOG (Rec.709)",
                    node_template_label=n_lbl,
                )
                generated.append(dst)
            except Exception:
                pass

        for tmpl_label, tmpl_info in MASTER_TEMPLATES.items():
            cam_default = (
                "Camera / Phone Photo (sRGB)"
                if tmpl_info["id"] == "photo_album_srgb"
                else "Standard / Non-LOG (Rec.709)"
            )
            dst = os.path.join(MASTER_TEMPLATES_DIR, tmpl_info["file"])
            try:
                build_cutflow_12node_drx(
                    dst,
                    template_label=tmpl_label,
                    camera_label=cam_default,
                    node_template_label=DEFAULT_NODE_TEMPLATE_LABEL,
                )
                generated.append(dst)
            except Exception:
                pass
        return generated

    def ensure_gallery_powergrades_populated(self, project):
        """Populate `CutFlow PowerGrades` in Resolve's Gallery once per opened project."""
        if not project:
            return 0
        proj_name = ""
        try:
            proj_name = project.GetName() or ""
        except Exception:
            pass
        if proj_name and self._gallery_powergrades_synced_proj == proj_name:
            return 0

        pairs = []
        for n_lbl, n_info in NODE_GRADE_TEMPLATES.items():
            drx_p = os.path.join(MASTER_TEMPLATES_DIR, n_info["file"])
            if not os.path.isfile(drx_p):
                try:
                    build_cutflow_12node_drx(drx_p, node_template_label=n_lbl)
                except Exception:
                    continue
            pairs.append((drx_p, f"CutFlow - {n_lbl}"))

        added = sync_cutflow_powergrades_to_gallery(project, pairs)
        if proj_name:
            self._gallery_powergrades_synced_proj = proj_name
        return added

    # --------------------------------------------------------------------------
    # Media Pool & Sequence Introspection (`Photo Album` vs `Timeline`)
    # --------------------------------------------------------------------------
    @staticmethod
    def _get_all_sm2timeline_names(project):
        """Return set of all Video Timeline (`Sm2Timeline`) names in the project."""
        names = set()
        if not project:
            return names
        try:
            cnt = int(project.GetTimelineCount() or 0)
        except Exception:
            cnt = 0
        for idx in range(1, cnt + 1):
            try:
                tl = project.GetTimelineByIndex(idx)
                if tl:
                    nm = (tl.GetName() or "").strip()
                    if nm:
                        names.add(nm)
            except Exception:
                pass
        return names

    @classmethod
    def is_photo_album_mp_item(cls, mp_item, project=None, known_timeline_names=None):
        """Return True ONLY if `mp_item` is a genuine DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`)."""
        if not mp_item:
            return False
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).strip().lower()
            fpath = str(props.get("File Path", "")).strip()
            name = str(mp_item.GetName() or "").strip()
        except Exception:
            return False

        if "photo album" in ctype or ctype == "album" or "still album" in ctype:
            return True
        if any(
            t in ctype
            for t in ("timeline", "compound", "multicam", "fusion", "generator", "title", "audio", "still", "video", "image")
        ):
            return False
        if fpath or any(name.lower().endswith(ext) for ext in STILL_PHOTO_EXTENSIONS + VIDEO_MEDIA_EXTENSIONS):
            return False

        tl_names = known_timeline_names if known_timeline_names is not None else cls._get_all_sm2timeline_names(project)
        if name and name in tl_names:
            return False
        if hasattr(mp_item, "GetTimeline"):
            try:
                if mp_item.GetTimeline() is not None:
                    return False
            except Exception:
                pass
        return bool(name and not fpath and ctype == "")

    @staticmethod
    def is_still_photo_mp_item(mp_item):
        if not mp_item or getattr(mp_item, "is_photo_album_proxy", False):
            return bool(getattr(mp_item, "is_photo_album_proxy", False))
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).lower()
            raw_fpath = str(props.get("File Path", "")).strip()
            name_low = str(mp_item.GetName() or "").lower()
            fpath = (raw_fpath or name_low).lower()
            if any(k in ctype for k in ("timeline", "album", "compound", "multicam", "fusion")):
                return False
            if any(fpath.endswith(ext) for ext in STILL_PHOTO_EXTENSIONS):
                return True
            if not raw_fpath:
                return False
            if "still" in ctype or "image" in ctype or ("photo" in ctype and "album" not in ctype):
                return True
            frames = str(props.get("Frames", "")).strip()
            if frames == "1" and "audio" not in ctype:
                return True
        except Exception:
            try:
                name = str(mp_item.GetName() or "").lower()
                return any(name.endswith(ext) for ext in STILL_PHOTO_EXTENSIONS)
            except Exception:
                return False
        return False

    @staticmethod
    def is_video_mp_item(mp_item):
        if not mp_item or getattr(mp_item, "is_photo_album_proxy", False):
            return False
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).lower()
            fpath = str(props.get("File Path", "") or mp_item.GetName() or "").lower()
            if "timeline" in ctype or "album" in ctype:
                return False
            if "video" in ctype and not any(fpath.endswith(ext) for ext in STILL_PHOTO_EXTENSIONS):
                return True
            if any(fpath.endswith(ext) for ext in VIDEO_MEDIA_EXTENSIONS):
                return True
        except Exception:
            pass
        return False

    @classmethod
    def _scan_photo_album_items(cls, project):
        """Return `(ordered_names, name_to_mp_item)` for all `Photo Album` items across Media Pool bins."""
        names = []
        item_map = {}
        if not project:
            return names, item_map

        # Future-proof Resolve 21.1+ native API check
        if hasattr(project, "GetPhotoAlbumList"):
            try:
                for alb in (project.GetPhotoAlbumList() or []):
                    nm = (alb.GetName() or "").strip()
                    if nm and nm not in item_map:
                        names.append(nm)
                        item_map[nm] = alb
            except Exception:
                pass

        tl_names = cls._get_all_sm2timeline_names(project)
        mp = project.GetMediaPool() if hasattr(project, "GetMediaPool") else None
        if not mp:
            return names, item_map

        folders = []
        visited = set()

        def _collect_folders(fld):
            if not fld:
                return
            fid = id(fld)
            if fid in visited:
                return
            visited.add(fid)
            folders.append(fld)
            try:
                for sub in (fld.GetSubFolderList() or []):
                    _collect_folders(sub)
            except Exception:
                pass

        try:
            cur_f = mp.GetCurrentFolder()
            if cur_f:
                folders.append(cur_f)
                visited.add(id(cur_f))
        except Exception:
            pass
        try:
            _collect_folders(mp.GetRootFolder())
        except Exception:
            pass

        for fld in folders:
            try:
                clips = fld.GetClipList() or []
            except Exception:
                clips = []
            for it in clips:
                if cls.is_photo_album_mp_item(it, project=project, known_timeline_names=tl_names):
                    try:
                        nm = (it.GetName() or "").strip()
                        if nm and nm not in item_map:
                            names.append(nm)
                            item_map[nm] = it
                    except Exception:
                        pass
        return names, item_map

    def list_existing_photo_album_names(self, project):
        names, _ = self._scan_photo_album_items(project)
        return names

    @staticmethod
    def _get_current_native_photo_album(project):
        if project and hasattr(project, "GetCurrentPhotoAlbum"):
            try:
                return project.GetCurrentPhotoAlbum()
            except Exception:
                return None
        return None

    @staticmethod
    def _get_active_item_from_native_album(photo_album):
        if not photo_album:
            return None
        for fn_name in ("GetCurrentPhotoItem", "GetCurrentItem", "GetCurrentVideoItem"):
            if hasattr(photo_album, fn_name):
                try:
                    it = getattr(photo_album, fn_name)()
                    if it:
                        return it
                except Exception:
                    pass
        return None

    def _resolve_active_sequence_target(self, project):
        """
        Plan B Core Sequence Detector:
        Determines whether the user is currently working in a `Photo Album` or a `Video Timeline`
        and returns `(mode, container, clip_or_proxy, active_sequence_name)`.
        """
        if not project:
            return "NO_MEDIA", None, None, ""

        page = None
        try:
            page = self.resolve.GetCurrentPage()
        except Exception:
            pass

        proj_name = ""
        try:
            proj_name = (project.GetName() or "").strip()
        except Exception:
            pass

        album_names, album_mp_map = self._scan_photo_album_items(project)
        album_set = set(album_names)
        tl_names = self._get_all_sm2timeline_names(project)

        # 1. Check future native Resolve PhotoAlbum API if exposed
        native_album = self._get_current_native_photo_album(project)
        if native_album:
            alb_nm = ""
            try:
                alb_nm = (native_album.GetName() or "").strip()
            except Exception:
                alb_nm = album_names[-1] if album_names else "Photo Album 1"
            p_item = self._get_active_item_from_native_album(native_album)
            if p_item and hasattr(p_item, "GetNodeGraph"):
                return "PHOTO_ALBUM", native_album, p_item, alb_nm
            proxy = PhotoAlbumVirtualClipProxy(project, alb_nm, album_mp_map.get(alb_nm))
            return "PHOTO_ALBUM", proxy, proxy, alb_nm

        # 2. Check if user currently highlighted a Photo Album item directly in Media Pool
        mp = project.GetMediaPool() if hasattr(project, "GetMediaPool") else None
        selected_album_name = ""
        if mp and hasattr(mp, "GetSelectedClips"):
            try:
                for sel_it in (mp.GetSelectedClips() or []):
                    if self.is_photo_album_mp_item(sel_it, project=project, known_timeline_names=tl_names):
                        nm = (sel_it.GetName() or "").strip()
                        if nm:
                            selected_album_name = nm
                            break
            except Exception:
                pass

        # 3. Ground-truth log signal (`Current sequence (<Name>) is changed`)
        log_seq = detect_active_sequence_from_resolve_log(expected_project_name=proj_name)

        # Case A: Resolve's active sequence on screen is a Photo Album!
        if log_seq and log_seq in album_set:
            proxy = PhotoAlbumVirtualClipProxy(project, log_seq, album_mp_map.get(log_seq))
            return "PHOTO_ALBUM", proxy, proxy, log_seq

        # Case B: User is on Photo page with at least one Photo Album in project
        if page == "photo" and album_names:
            chosen = selected_album_name or (log_seq if log_seq in album_set else album_names[-1])
            proxy = PhotoAlbumVirtualClipProxy(project, chosen, album_mp_map.get(chosen))
            return "PHOTO_ALBUM", proxy, proxy, chosen

        # Case C: User highlighted a Photo Album on the Media page
        if page == "media" and selected_album_name:
            proxy = PhotoAlbumVirtualClipProxy(project, selected_album_name, album_mp_map.get(selected_album_name))
            return "PHOTO_ALBUM", proxy, proxy, selected_album_name

        # 4. Check standard Video Timeline (`Sm2Timeline`)
        timeline = None
        try:
            timeline = project.GetCurrentTimeline()
        except Exception:
            timeline = None

        if timeline is not None:
            tl_name = ""
            try:
                tl_name = (timeline.GetName() or "").strip()
            except Exception:
                pass

            # Guard: If `GetCurrentTimeline()` wrapped a non-Sm2Timeline sequence (e.g. Photo Album in newer builds)
            if tl_name and tl_name in album_set and tl_name not in tl_names:
                clip = None
                try:
                    clip = timeline.GetCurrentVideoItem()
                except Exception:
                    clip = None
                if clip and hasattr(clip, "GetNodeGraph"):
                    return "PHOTO_ALBUM", timeline, clip, tl_name
                proxy = PhotoAlbumVirtualClipProxy(project, tl_name, album_mp_map.get(tl_name))
                return "PHOTO_ALBUM", proxy, proxy, tl_name

            clip = None
            try:
                clip = timeline.GetCurrentVideoItem()
            except Exception:
                clip = None
            if clip is None and hasattr(timeline, "GetItemListInTrack"):
                try:
                    v_tracks = int(timeline.GetTrackCount("video") or 0)
                    for t_i in range(1, v_tracks + 1):
                        items = timeline.GetItemListInTrack("video", t_i) or []
                        if items:
                            clip = items[0]
                            break
                except Exception:
                    pass
            if clip is not None:
                return "TIMELINE", timeline, clip, (tl_name or "Timeline")

        # Case D: No `Sm2Timeline` exists at all, but user created a manual Photo Album!
        if album_names:
            chosen = selected_album_name or album_names[-1]
            proxy = PhotoAlbumVirtualClipProxy(project, chosen, album_mp_map.get(chosen))
            return "PHOTO_ALBUM", proxy, proxy, chosen

        return "NO_MEDIA", timeline, None, ""

    def get_project_timeline_clip(self):
        """Return `(project, active_container, active_clip_or_photo_album_proxy)`."""
        if not self.resolve:
            return None, None, None
        pm = self.resolve.GetProjectManager()
        if not pm:
            return None, None, None
        project = pm.GetCurrentProject()
        if not project:
            return None, None, None
        _, container, clip, _ = self._resolve_active_sequence_target(project)
        return project, container, clip

    def inspect_media_context(self):
        """Inspect active Photo Album or Video Timeline and Media Pool counts for Plan B UI."""
        ctx = {
            "page": None,
            "mode": "NO_MEDIA",  # TIMELINE | PHOTO_ALBUM | NO_MEDIA
            "project": None,
            "timeline": None,
            "active_container": None,
            "active_sequence_name": "",
            "existing_album_names": [],
            "existing_timeline_names": [],
            "clip": None,
            "clip_name": "No active photo or clip",
            "clip_uid": "no_clip",
            "is_photo_album": False,
            "is_photo_clip": False,
            "node_count": 0,
            "expected_node_count": 12,
            "album_photo_items": [],
            "folder_video_items": [],
        }
        if not self.resolve:
            return ctx

        try:
            ctx["page"] = self.resolve.GetCurrentPage()
        except Exception:
            ctx["page"] = None

        pm = self.resolve.GetProjectManager()
        project = pm.GetCurrentProject() if pm else None
        ctx["project"] = project
        if not project:
            return ctx

        tl_names = sorted(self._get_all_sm2timeline_names(project))
        album_names = self.list_existing_photo_album_names(project)
        ctx["existing_timeline_names"] = tl_names
        ctx["existing_album_names"] = album_names

        mp = project.GetMediaPool() if hasattr(project, "GetMediaPool") else None
        folder = mp.GetCurrentFolder() if mp else None
        if folder:
            try:
                raw_items = folder.GetClipList() or []
            except Exception:
                raw_items = []
            ctx["album_photo_items"] = [it for it in raw_items if self.is_still_photo_mp_item(it)]
            ctx["folder_video_items"] = [it for it in raw_items if self.is_video_mp_item(it)]

        mode, container, clip, seq_name = self._resolve_active_sequence_target(project)
        ctx["mode"] = mode
        ctx["active_container"] = container
        ctx["timeline"] = container if mode == "TIMELINE" else project.GetCurrentTimeline()
        ctx["clip"] = clip
        ctx["active_sequence_name"] = seq_name

        if clip is not None:
            is_proxy = bool(getattr(clip, "is_photo_album_proxy", False))
            ctx["is_photo_album"] = (mode == "PHOTO_ALBUM") or is_proxy
            try:
                ctx["clip_name"] = clip.GetName() or seq_name or "Active Item"
            except Exception:
                ctx["clip_name"] = seq_name or "Active Item"
            ctx["clip_uid"] = self.get_clip_uid(clip)

            saved_state = self.load_clip_state(clip)
            node_tmpl = resolve_node_template_info(saved_state.get("node_template_id"))
            ctx["expected_node_count"] = int(node_tmpl["num_nodes"])

            if is_proxy:
                ctx["is_photo_clip"] = True
                ctx["node_count"] = int(saved_state.get("applied_node_count", 0)) if saved_state.get("cst_ofx_ready") else 0
            else:
                try:
                    mpi = clip.GetMediaPoolItem() if hasattr(clip, "GetMediaPoolItem") else clip
                    ctx["is_photo_clip"] = (mode == "PHOTO_ALBUM") or self.is_still_photo_mp_item(mpi)
                except Exception:
                    ctx["is_photo_clip"] = (mode == "PHOTO_ALBUM")
                if hasattr(clip, "GetNodeGraph"):
                    try:
                        graph = clip.GetNodeGraph()
                        if graph and hasattr(graph, "GetNumNodes"):
                            ctx["node_count"] = int(graph.GetNumNodes() or 0)
                    except Exception:
                        ctx["node_count"] = 0

        return ctx

    # --------------------------------------------------------------------------
    # Clip Identifiers, Dynamic Template Role Lookup & State Persistence
    # --------------------------------------------------------------------------
    @staticmethod
    def get_clip_uid(clip):
        if not clip:
            return "no_clip"
        try:
            uid = clip.GetUniqueId()
            if uid:
                return str(uid)
        except Exception:
            pass
        try:
            return sanitize_filename(clip.GetName(), 48)
        except Exception:
            return "unknown_clip"

    @staticmethod
    def detect_clip_camera_hint(clip):
        if not clip or getattr(clip, "is_photo_album_proxy", False):
            return ""
        try:
            mpi = clip.GetMediaPoolItem() if hasattr(clip, "GetMediaPoolItem") else clip
            if not mpi:
                return ""
            meta = mpi.GetMetadata() or {}
            parts = [
                str(meta.get("Camera Type", "")),
                str(meta.get("Camera Manufacturer", "")),
                str(meta.get("Gamma Notes", "")),
                str(meta.get("Color Space Notes", "")),
            ]
            return " ".join(p for p in parts if p).strip()
        except Exception:
            return ""

    def detect_recommended_camera_profile(self, clip):
        if getattr(clip, "is_photo_album_proxy", False):
            return "Camera / Phone Photo (sRGB)"
        hint = self.detect_clip_camera_hint(clip)
        if hint:
            matched = resolve_camera_label(hint)
            if matched != "Standard / Non-LOG (Rec.709)":
                return matched
        try:
            mpi = clip.GetMediaPoolItem() if (clip and hasattr(clip, "GetMediaPoolItem")) else clip
            if self.is_still_photo_mp_item(mpi):
                return "Camera / Phone Photo (sRGB)"
        except Exception:
            pass
        return "Standard / Non-LOG (Rec.709)"

    @staticmethod
    def _active_template_info(clip, state=None):
        if state and state.get("node_template_id"):
            return resolve_node_template_info(state["node_template_id"])
        if clip and not getattr(clip, "is_photo_album_proxy", False) and hasattr(clip, "GetNodeGraph"):
            try:
                g = clip.GetNodeGraph()
                if g and hasattr(g, "GetNumNodes"):
                    n = int(g.GetNumNodes() or 0)
                    if n >= 8:
                        return resolve_node_template_info(detect_node_template_id_by_count(n))
            except Exception:
                pass
        return resolve_node_template_info(DEFAULT_NODE_TEMPLATE_LABEL)

    @classmethod
    def _role_idx(cls, clip, state, role):
        info = cls._active_template_info(clip, state)
        return info["roles"].get(role, 0)

    def _cache_file_for_clip(self, clip):
        uid = sanitize_filename(self.get_clip_uid(clip), 64)
        return os.path.join(STATE_CACHE_DIR, f"{uid}.json")

    def load_clip_state(self, clip):
        state = make_default_clip_state()
        state["applied_node_count"] = 0
        if not clip:
            return state

        loaded = None
        cache_path = self._cache_file_for_clip(clip)
        if os.path.exists(cache_path):
            try:
                with open(cache_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
            except Exception:
                loaded = None

        if loaded is None:
            try:
                mpi = clip.GetMediaPoolItem() if hasattr(clip, "GetMediaPoolItem") else None
                if mpi and hasattr(mpi, "GetMetadata"):
                    raw = mpi.GetMetadata(METADATA_STATE_KEY)
                    if raw:
                        loaded = json.loads(raw)
            except Exception:
                loaded = None

        if isinstance(loaded, dict):
            for k in list(state.keys()) + ["applied_node_count"]:
                if k in loaded:
                    if k == "hsl" and isinstance(loaded["hsl"], dict):
                        base_hsl = make_default_hsl_dict()
                        for ch_k, ch_v in loaded["hsl"].items():
                            if ch_k in base_hsl and isinstance(ch_v, dict):
                                base_hsl[ch_k].update(ch_v)
                        state["hsl"] = base_hsl
                    else:
                        state[k] = loaded[k]
            state["camera_profile"] = resolve_camera_label(state.get("camera_profile"))
            state["node_template_id"] = resolve_node_template_info(state.get("node_template_id"))["id"]
        else:
            rec_cam = self.detect_recommended_camera_profile(clip)
            state["camera_profile"] = rec_cam
            if rec_cam == "Camera / Phone Photo (sRGB)" or getattr(clip, "is_photo_album_proxy", False):
                state["template_id"] = "photo_album_srgb"

        if not getattr(clip, "is_photo_album_proxy", False):
            lut_idx = self._role_idx(clip, state, "lut")
            live_lut = self.read_node_lut(clip, lut_idx) if lut_idx else ""
            if live_lut:
                state["lut_rel_path"] = live_lut
                if self.lut_catalog:
                    matched = self.lut_catalog.find_by_resolve_lut_value(live_lut)
                    if matched:
                        state["lut_category"] = matched["category"]

            if hasattr(clip, "GetNodeGraph"):
                try:
                    graph = clip.GetNodeGraph()
                    if graph:
                        if not loaded and hasattr(graph, "GetNumNodes"):
                            live_n = int(graph.GetNumNodes() or 0)
                            if live_n in (8, 12, 14, 20):
                                state["node_template_id"] = detect_node_template_id_by_count(live_n)
                        if self._graph_has_cutflow_cst_nodes(graph, state):
                            state["cst_ofx_ready"] = True
                except Exception:
                    pass

        return state

    def save_clip_state(self, clip, state):
        if not clip:
            return
        payload = json.dumps(state, indent=2)
        cache_path = self._cache_file_for_clip(clip)
        try:
            os.makedirs(STATE_CACHE_DIR, exist_ok=True)
            with open(cache_path, "w", encoding="utf-8") as f:
                f.write(payload)
        except Exception:
            pass

        try:
            mpi = clip.GetMediaPoolItem() if hasattr(clip, "GetMediaPoolItem") else None
            if mpi and hasattr(mpi, "SetMetadata"):
                mpi.SetMetadata(METADATA_STATE_KEY, payload)
        except Exception:
            pass

    # --------------------------------------------------------------------------
    # Multi-Template .drx Compilation & Photo Album Full-State Applicator
    # --------------------------------------------------------------------------
    def _writable_dynamic_lut_dir(self):
        for candidate in (INSTALLED_CUTFLOW_DYNAMIC_LUT_DIR, TEMP_DIR):
            try:
                os.makedirs(candidate, exist_ok=True)
                probe = os.path.join(candidate, ".wtest")
                with open(probe, "w", encoding="utf-8") as f:
                    f.write("1")
                os.remove(probe)
                return candidate
            except Exception:
                continue
        return TEMP_DIR

    def _prepare_baked_node_luts_for_drx(self, clip, state, project=None, bake_precision_tone=True):
        """Bake dynamic 17^3 HSL / Tone `.cube` files (if non-neutral) and return `{role: rel_path}`."""
        node_luts = {}
        uid = sanitize_filename(self.get_clip_uid(clip), 24)
        dyn_dir = self._writable_dynamic_lut_dir()
        wrote_dynamic = False

        if not is_hsl_neutral(state) and bool(state.get("hsl_on", True)):
            hsl_cube = os.path.join(dyn_dir, f"N_HSL_{uid}.cube")
            bake_node09_hsl_lut(hsl_cube, state, size=17)
            node_luts["hsl"] = hsl_cube
            wrote_dynamic = True

        if bake_precision_tone and not is_tone_neutral(state) and bool(state.get("tone_on", True)):
            tone_cube = os.path.join(dyn_dir, f"N_Tone_{uid}.cube")
            bake_node10_tone_lut(tone_cube, state, size=17)
            node_luts["tone"] = tone_cube
            wrote_dynamic = True

        if state.get("lut_rel_path") and bool(state.get("lut_on", True)):
            node_luts["lut"] = state["lut_rel_path"]

        if wrote_dynamic and project:
            try:
                project.RefreshLUTList()
                self._lut_list_refreshed = True
            except Exception:
                pass
        return node_luts

    def build_dynamic_drx_for_profile(
        self,
        template_label,
        camera_label,
        state=None,
        node_template_label=None,
        bake_full_state=False,
        node_luts=None,
        bypass_grade=False,
        perf_60fps=False,
    ):
        """Generate a tailored `.drx` file for any of the 4 Node Grade Templates."""
        tmpl_info = resolve_template_info(template_label)
        cam_canon = resolve_camera_label(camera_label)
        node_tmpl = resolve_node_template_info(
            node_template_label or (state.get("node_template_id") if state else DEFAULT_NODE_TEMPLATE_LABEL)
        )
        cam_slug = sanitize_filename(cam_canon, 24)
        suffix = "_live" if bake_full_state else ""
        fname = f"CutFlow_{node_tmpl['id']}_{tmpl_info['id']}__{cam_slug}{suffix}.drx"

        for target_dir in (TEMP_DIR, MASTER_TEMPLATES_DIR, tempfile.gettempdir()):
            try:
                out_path = os.path.join(target_dir, fname)
                build_cutflow_12node_drx(
                    out_path,
                    template_label=template_label,
                    camera_label=cam_canon,
                    state=state,
                    node_template_label=node_tmpl["id"],
                    bake_full_state=bake_full_state,
                    node_luts=node_luts,
                    bypass_grade=bypass_grade,
                    perf_60fps=perf_60fps,
                )
                if os.path.isfile(out_path):
                    return out_path
            except Exception:
                continue
        return os.path.join(MASTER_TEMPLATES_DIR, node_tmpl["file"])

    def _apply_full_state_drx_to_photo_album(
        self,
        project,
        clip,
        state,
        template_label=None,
        camera_label=None,
        node_template_label=None,
        bypass_grade=False,
        perf_60fps=False,
        apply_to_all=False,
        allow_fast_middle_click=True,
    ):
        """Compile a full-state `.drx` and apply it to the active Photo Album via Color Page Gallery."""
        if not project or not clip:
            return False, "No active DaVinci Resolve project or Photo Album."

        tmpl_lbl = resolve_template_label(template_label or state.get("template_id"))
        cam_lbl = resolve_camera_label(camera_label or state.get("camera_profile"))
        node_tmpl = resolve_node_template_info(node_template_label or state.get("node_template_id"))

        node_luts = self._prepare_baked_node_luts_for_drx(clip, state, project=project, bake_precision_tone=True)
        drx_path = self.build_dynamic_drx_for_profile(
            tmpl_lbl,
            cam_lbl,
            state=state,
            node_template_label=node_tmpl["id"],
            bake_full_state=True,
            node_luts=node_luts,
            bypass_grade=bypass_grade,
            perf_60fps=perf_60fps,
        )
        applied_auto, staged_ok, msg = apply_drx_via_gallery_to_photo_album(
            self.resolve,
            project,
            drx_path,
            apply_to_all=apply_to_all,
            allow_fast_middle_click=allow_fast_middle_click,
        )
        self._last_photo_album_notice = msg
        if applied_auto or staged_ok:
            state["cst_ofx_ready"] = True
            state["node_template_id"] = node_tmpl["id"]
            state["applied_node_count"] = int(node_tmpl["num_nodes"])
            self.save_clip_state(clip, state)
        return (applied_auto or staged_ok), msg

    @classmethod
    def apply_node_labels(cls, clip, state=None):
        """Apply Node Labels via `Graph.SetNodeLabel` when supported (complements embedded F6 labels in `.drx`)."""
        if not clip or getattr(clip, "is_photo_album_proxy", False) or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph or not hasattr(graph, "SetNodeLabel"):
            return False
        tmpl = cls._active_template_info(clip, state)
        labels = tmpl["labels"]
        num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else tmpl["num_nodes"]
        applied = False
        for idx, lbl in labels.items():
            if idx <= num:
                try:
                    if graph.SetNodeLabel(idx, lbl):
                        applied = True
                except Exception:
                    pass
        return applied

    def apply_or_initialize_12node_master(
        self,
        template_label,
        camera_label,
        state,
        node_template_label=None,
        apply_template_fx_defaults=True,
    ):
        """
        1-Click Node Grade Template Setup (8, 12, 14, or 20-Node PowerGrade):
        - Works seamlessly on BOTH manually created `Photo Albums` (`Sm2MpPhotoAlbumClip`) and
          `Video Timelines` (`Sm2Timeline`)!
        - Syncs the 4 PowerGrade templates into Resolve's `CutFlow PowerGrades` Gallery album.
        - Preserves and re-applies the user's current sliders & Creative LUT non-destructively.
        """
        ctx = self.inspect_media_context()
        project = ctx["project"]
        clip = ctx["clip"]

        if not project:
            return False, "ERROR", "No active DaVinci Resolve project found."

        if not clip:
            return (
                False,
                "ERROR",
                "No active Photo Album or Timeline found. Create/open a Photo Album or Timeline in Media Pool first.",
            )

        self.ensure_gallery_powergrades_populated(project)

        tmpl_canon = resolve_template_label(template_label)
        cam_canon = resolve_camera_label(camera_label)
        tmpl_info = resolve_template_info(tmpl_canon)
        node_tmpl_canon = resolve_node_template_label(node_template_label or state.get("node_template_id"))
        node_tmpl_info = resolve_node_template_info(node_tmpl_canon)

        state["node_template_id"] = node_tmpl_info["id"]
        state["template_id"] = tmpl_info["id"]
        state["camera_profile"] = cam_canon
        if apply_template_fx_defaults:
            for k, val in tmpl_info["fx_defaults"].items():
                state[k] = val

        # --- PATH A: Active Photo Album (`PhotoAlbumVirtualClipProxy`) ---
        if getattr(clip, "is_photo_album_proxy", False):
            ok_alb, alb_msg = self._apply_full_state_drx_to_photo_album(
                project,
                clip,
                state,
                template_label=tmpl_canon,
                camera_label=cam_canon,
                node_template_label=node_tmpl_canon,
                allow_fast_middle_click=False,
            )
            if not ok_alb:
                return False, "ERROR", alb_msg
            if "Middle-click" in alb_msg:
                return True, "WARNING", alb_msg
            return (
                True,
                "SUCCESS",
                f"{node_tmpl_info['num_nodes']}-Node '{node_tmpl_canon}' applied to Photo Album '{clip.GetName()}'.",
            )

        # --- PATH B: Standard Video Timeline (`Sm2Timeline`) ---
        if ctx.get("page") not in ("color", "photo"):
            try:
                self.resolve.OpenPage("color")
            except Exception:
                pass

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            try:
                self.resolve.OpenPage("color")
                graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
            except Exception:
                graph = None
        if not graph:
            return False, "ERROR", "NodeGraph unavailable. Open the clip on the Color Page first."

        drx_path = self.build_dynamic_drx_for_profile(
            tmpl_canon,
            cam_canon,
            state=state,
            node_template_label=node_tmpl_canon,
            bake_full_state=False,
        )
        applied_drx = False
        if os.path.isfile(drx_path) and hasattr(graph, "ApplyGradeFromDRX"):
            try:
                applied_drx = bool(graph.ApplyGradeFromDRX(drx_path, 0))
            except Exception:
                applied_drx = False

        if not applied_drx:
            return (
                False,
                "ERROR",
                f"Failed to apply {node_tmpl_info['num_nodes']}-Node template ({os.path.basename(drx_path)}).",
            )

        state["cst_ofx_ready"] = True
        state["applied_node_count"] = int(node_tmpl_info["num_nodes"])
        self.apply_node_labels(clip, state)
        self.apply_all_unlocked_nodes(
            clip,
            state,
            template_label=tmpl_canon,
            camera_label=cam_canon,
            project=project,
        )
        self.save_clip_state(clip, state)

        clip_title = "Clip"
        try:
            clip_title = clip.GetName() or "Clip"
        except Exception:
            pass

        return (
            True,
            "SUCCESS",
            f"{node_tmpl_info['num_nodes']}-Node labeled template + CST active on '{clip_title}'.",
        )

    # --------------------------------------------------------------------------
    # Dynamic Multi-Template Node Drivers (8, 12, 14, and 20 Nodes)
    # --------------------------------------------------------------------------
    @staticmethod
    def _node_has_ofx_or_dctl(graph, node_idx):
        if not graph or not node_idx or not hasattr(graph, "GetToolsInNode"):
            return False
        try:
            tools = graph.GetToolsInNode(node_idx) or []
            for t in tools:
                tl = str(t).lower()
                if any(k in tl for k in ("transform", "cst", "dctl", "halation", "glow", "vignette", "blur", "noise", "ofx", "resolvefx")):
                    return True
        except Exception:
            pass
        return False

    @classmethod
    def _graph_has_cutflow_cst_nodes(cls, graph, state=None):
        if not graph:
            return False
        tmpl = resolve_node_template_info(state.get("node_template_id") if state else DEFAULT_NODE_TEMPLATE_LABEL)
        in_idx = tmpl["roles"].get("cst_in", 1)
        out_idx = tmpl["roles"].get("cst_out", 11)
        try:
            num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
            if num < max(in_idx, out_idx):
                return False
            if cls._node_has_ofx_or_dctl(graph, in_idx) and cls._node_has_ofx_or_dctl(graph, out_idx):
                return True
            if hasattr(graph, "GetNodeLabel"):
                lbl_in = str(graph.GetNodeLabel(in_idx) or "").strip().upper()
                lbl_out = str(graph.GetNodeLabel(out_idx) or "").strip().upper()
                if "CST" in lbl_in and "CST" in lbl_out:
                    return True
        except Exception:
            pass
        return False

    def _set_graph_lut(self, clip, node_idx, lut_path_or_rel):
        if not clip or not node_idx or getattr(clip, "is_photo_album_proxy", False) or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        try:
            num_nodes = int(graph.GetNumNodes() or 0)
            if num_nodes > 0 and node_idx > num_nodes:
                return False
        except Exception:
            pass

        candidates = []
        if lut_path_or_rel:
            if os.path.isabs(lut_path_or_rel):
                norm_root = os.path.normcase(os.path.abspath(RESOLVE_LUT_ROOT))
                norm_in = os.path.normcase(os.path.abspath(lut_path_or_rel))
                if norm_in.startswith(norm_root + os.sep):
                    rel = os.path.relpath(lut_path_or_rel, RESOLVE_LUT_ROOT)
                    candidates.append(rel.replace("\\", "/"))
                    candidates.append(rel.replace("/", "\\"))
            candidates.append(lut_path_or_rel)
            candidates.append(lut_path_or_rel.replace("\\", "/"))
        else:
            candidates.append("")

        for cand in candidates:
            try:
                if hasattr(graph, "SetLUT") and graph.SetLUT(node_idx, cand):
                    return True
            except Exception:
                pass
            try:
                if hasattr(clip, "SetLUT") and clip.SetLUT(node_idx, cand):
                    return True
            except Exception:
                pass
        return False

    def read_node_lut(self, clip, node_idx):
        if not clip or not node_idx or getattr(clip, "is_photo_album_proxy", False):
            return ""
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if graph and hasattr(graph, "GetLUT"):
            try:
                num = int(graph.GetNumNodes() or 0)
                if num >= node_idx:
                    val = graph.GetLUT(node_idx)
                    if val:
                        return str(val)
            except Exception:
                pass
        try:
            if hasattr(clip, "GetLUT"):
                val = clip.GetLUT(node_idx)
                if val:
                    return str(val)
        except Exception:
            pass
        return ""

    def apply_node01_and_11_cst(self, clip, template_label, camera_label, state=None, project=None):
        if not clip or getattr(clip, "is_photo_album_proxy", False) or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        in_idx = self._role_idx(clip, state, "cst_in")
        out_idx = self._role_idx(clip, state, "cst_out")
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if not in_idx or not out_idx or num_nodes < max(in_idx, out_idx):
            return

        has_native_ofx_cst = (
            bool(state and state.get("cst_ofx_ready"))
            or self._graph_has_cutflow_cst_nodes(graph, state)
        )
        if has_native_ofx_cst:
            for idx in (in_idx, out_idx):
                try:
                    graph.SetNodeEnabled(idx, True)
                except Exception:
                    pass
                if self.read_node_lut(clip, idx):
                    self._set_graph_lut(clip, idx, "")
            return

        self.ensure_system_luts_ready(project)
        cam_cfg = resolve_camera_info(camera_label)
        tmpl_cfg = resolve_template_info(template_label)
        in_lut_name = cam_cfg.get("in_lut", "")
        out_lut_name = tmpl_cfg.get("out_lut", "CST_Out_DWG_to_Rec709.cube")

        if not self._node_has_ofx_or_dctl(graph, in_idx) and in_lut_name:
            self._set_graph_lut(clip, in_idx, os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, in_lut_name))
            graph.SetNodeEnabled(in_idx, True)
        if not self._node_has_ofx_or_dctl(graph, out_idx) and in_lut_name and out_lut_name:
            self._set_graph_lut(clip, out_idx, os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, out_lut_name))
            graph.SetNodeEnabled(out_idx, True)

    def apply_node03_wb(self, clip, state):
        if not clip or state.get("lock_wb"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return ok
        idx = self._role_idx(clip, state, "wb")
        if not idx or not hasattr(clip, "SetCDL"):
            return False
        temp_n = float(state.get("temp", 0.0)) / 4000.0
        tint_n = float(state.get("tint", 0.0)) / 100.0
        r_s = max(0.05, 1.0 + temp_n * 0.45 + tint_n * 0.16)
        g_s = max(0.05, 1.0 - tint_n * 0.30)
        b_s = max(0.05, 1.0 - temp_n * 0.45 + tint_n * 0.16)
        lum_preserve = 0.274 * r_s + 0.673 * g_s + 0.053 * b_s
        if lum_preserve > 0.05:
            r_s /= lum_preserve
            g_s /= lum_preserve
            b_s /= lum_preserve

        return bool(clip.SetCDL({
            "NodeIndex": str(idx),
            "Slope": f"{r_s:.5f} {g_s:.5f} {b_s:.5f}",
            "Offset": "0.00000 0.00000 0.00000",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": "1.00000",
        }))

    def apply_node04_exposure(self, clip, state):
        if not clip or state.get("lock_exp"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return ok
        idx = self._role_idx(clip, state, "exposure")
        if not idx or not hasattr(clip, "SetCDL"):
            return False
        ev = float(state.get("exposure", 0.0))
        off = float(state.get("offset", 0.0))
        gain = max(0.02, math.pow(2.0, ev * 0.38))

        return bool(clip.SetCDL({
            "NodeIndex": str(idx),
            "Slope": f"{gain:.5f} {gain:.5f} {gain:.5f}",
            "Offset": f"{off:.5f} {off:.5f} {off:.5f}",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": "1.00000",
        }))

    def apply_node05_contrast(self, clip, state):
        if not clip or state.get("lock_con"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return ok
        idx = self._role_idx(clip, state, "contrast")
        if not idx or not hasattr(clip, "SetCDL"):
            return False
        con = max(0.05, float(state.get("contrast", 1.000)))
        piv = max(0.08, min(0.90, float(state.get("pivot", 0.336))))

        pwr = max(0.25, min(3.0, 1.0 / max(0.30, con))) if con >= 1.0 else (1.0 + (1.0 - con) * 0.85)
        target_pre = math.pow(piv, 1.0 / pwr)
        slope = max(0.10, 0.5 * (con + target_pre / piv))
        offset = target_pre - piv * slope
        if abs(con - 1.0) < 1e-4:
            slope, offset, pwr = 1.0, 0.0, 1.0

        return bool(clip.SetCDL({
            "NodeIndex": str(idx),
            "Slope": f"{slope:.5f} {slope:.5f} {slope:.5f}",
            "Offset": f"{offset:.5f} {offset:.5f} {offset:.5f}",
            "Power": f"{pwr:.5f} {pwr:.5f} {pwr:.5f}",
            "Saturation": "1.00000",
        }))

    def apply_node06_saturation(self, clip, state):
        if not clip or state.get("lock_sat"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return ok
        idx = self._role_idx(clip, state, "saturation")
        if not idx or not hasattr(clip, "SetCDL"):
            return False
        sat_ui = max(0.0, min(100.0, float(state.get("saturation", 50.00))))
        cdl_sat = sat_ui / 50.0

        return bool(clip.SetCDL({
            "NodeIndex": str(idx),
            "Slope": "1.00000 1.00000 1.00000",
            "Offset": "0.00000 0.00000 0.00000",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": f"{cdl_sat:.5f}",
        }))

    def apply_node07_08_postfx_fallbacks(self, clip, state=None, project=None):
        if not clip or getattr(clip, "is_photo_album_proxy", False) or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        if (state and state.get("cst_ofx_ready")) or self._graph_has_cutflow_cst_nodes(graph, state):
            return

        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        self.ensure_system_luts_ready(project)

        hal_idx = self._role_idx(clip, state, "halation")
        glow_idx = self._role_idx(clip, state, "glow")
        if hal_idx and num_nodes >= hal_idx and not self._node_has_ofx_or_dctl(graph, hal_idx):
            hal_lut = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, "FX_07_Halation_WarmShoulder.cube")
            if os.path.exists(hal_lut) and not self.read_node_lut(clip, hal_idx):
                self._set_graph_lut(clip, hal_idx, hal_lut)
        if glow_idx and num_nodes >= glow_idx and not self._node_has_ofx_or_dctl(graph, glow_idx):
            glow_lut = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, "FX_08_SoftGlow_HighlightLift.cube")
            if os.path.exists(glow_lut) and not self.read_node_lut(clip, glow_idx):
                self._set_graph_lut(clip, glow_idx, glow_lut)

    def apply_node09_hsl(self, clip, state, project=None):
        if not clip or state.get("lock_hsl"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(project or clip.project, clip, state)
            return ok
        hsl_idx = self._role_idx(clip, state, "hsl")
        if not hsl_idx or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < hsl_idx:
            return False

        if is_hsl_neutral(state):
            self._set_graph_lut(clip, hsl_idx, "")
            return True

        uid = sanitize_filename(self.get_clip_uid(clip), 24)
        dyn_dir = self._writable_dynamic_lut_dir()
        out_cube = os.path.join(dyn_dir, f"N_HSL_{uid}.cube")
        bake_node09_hsl_lut(out_cube, state, size=17)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        graph.SetNodeEnabled(hsl_idx, bool(state.get("hsl_on", True)))
        return self._set_graph_lut(clip, hsl_idx, out_cube)

    def apply_node10_tone_live_cdl(self, clip, state):
        if not clip or state.get("lock_tone"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return ok
        tone_idx = self._role_idx(clip, state, "tone")
        if not tone_idx or not hasattr(clip, "SetCDL"):
            return False
        if self.read_node_lut(clip, tone_idx):
            self._set_graph_lut(clip, tone_idx, "")

        hi = float(state.get("highlights", 0.0)) / 100.0
        sh = float(state.get("shadows", 0.0)) / 100.0
        wh = float(state.get("whites", 0.0)) / 100.0
        bl = float(state.get("blacks", 0.0)) / 100.0
        vib = float(state.get("vibrance", 0.0)) / 100.0

        slope = max(0.25, 1.0 + wh * 0.28 + hi * 0.18)
        offset = bl * 0.055 + sh * 0.020
        power = max(0.35, min(2.40, 1.0 - sh * 0.32 + hi * 0.10))
        sat = max(0.0, 1.0 + vib * 0.45)

        return bool(clip.SetCDL({
            "NodeIndex": str(tone_idx),
            "Slope": f"{slope:.5f} {slope:.5f} {slope:.5f}",
            "Offset": f"{offset:.5f} {offset:.5f} {offset:.5f}",
            "Power": f"{power:.5f} {power:.5f} {power:.5f}",
            "Saturation": f"{sat:.5f}",
        }))

    def bake_and_apply_node10_precision_lut(self, clip, state, project=None):
        if not clip or state.get("lock_tone"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(project or clip.project, clip, state)
            return ok
        tone_idx = self._role_idx(clip, state, "tone")
        if not tone_idx or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < tone_idx:
            return False

        if hasattr(clip, "SetCDL"):
            clip.SetCDL({
                "NodeIndex": str(tone_idx),
                "Slope": "1.00000 1.00000 1.00000",
                "Offset": "0.00000 0.00000 0.00000",
                "Power": "1.00000 1.00000 1.00000",
                "Saturation": "1.00000",
            })

        if is_tone_neutral(state):
            self._set_graph_lut(clip, tone_idx, "")
            return True

        uid = sanitize_filename(self.get_clip_uid(clip), 24)
        dyn_dir = self._writable_dynamic_lut_dir()
        out_cube = os.path.join(dyn_dir, f"N_Tone_{uid}.cube")
        bake_node10_tone_lut(out_cube, state, size=17)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        graph.SetNodeEnabled(tone_idx, bool(state.get("tone_on", True)))
        return self._set_graph_lut(clip, tone_idx, out_cube)

    def apply_node_toggles(self, clip, state):
        if not clip:
            return
        if getattr(clip, "is_photo_album_proxy", False):
            self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return
        if not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        tmpl = self._active_template_info(clip, state)
        roles = tmpl["roles"]
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else tmpl["num_nodes"]

        role_enable_map = {
            "cst_in": True,
            "nr": bool(state.get("nr_on", False)),
            "wb": True,
            "exposure": True,
            "contrast": True,
            "saturation": True,
            "tone": bool(state.get("tone_on", True)),
            "hsl": bool(state.get("hsl_on", True)),
            "color_corr": True,
            "masking": True,
            "halation": bool(state.get("halation_on", False)),
            "glow": bool(state.get("glow_on", False)),
            "custom_fx": True,
            "fx_mixer_1": True,
            "vignette": bool(state.get("vignette_on", False)),
            "radial_blur": False,
            "blur": bool(state.get("blur_on", False)),
            "fx_mixer_2": True,
            "cst_out": True,
            "lut": bool(state.get("lut_on", True)),
        }
        for role_name, enabled in role_enable_map.items():
            idx = roles.get(role_name)
            if idx and idx <= num_nodes:
                try:
                    graph.SetNodeEnabled(idx, enabled)
                except Exception:
                    pass

    def set_before_after_bypass(self, clip, state, bypass_grade=False):
        """
        Before / After Live Compare Toggle:
        - `bypass_grade=True` (BEFORE): Disables grading & LUT nodes while keeping `CST IN` and `CST OUT`
          active so LOG/camera footage stays properly color-space normalized.
        - `bypass_grade=False` (AFTER): Restores all grading nodes according to `state`.
        """
        if not clip:
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            if not state.get("cst_ofx_ready"):
                return False
            ok, _ = self._apply_full_state_drx_to_photo_album(
                clip.project, clip, state, bypass_grade=bypass_grade
            )
            return ok

        if not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes <= 0:
            return False

        if not bypass_grade:
            self.apply_node_toggles(clip, state)
            return True

        in_idx = self._role_idx(clip, state, "cst_in")
        out_idx = self._role_idx(clip, state, "cst_out")
        if out_idx and num_nodes >= out_idx:
            for idx in range(1, num_nodes + 1):
                keep_on = idx in (in_idx, out_idx)
                try:
                    graph.SetNodeEnabled(idx, keep_on)
                except Exception:
                    pass
        else:
            for idx in range(1, num_nodes + 1):
                try:
                    graph.SetNodeEnabled(idx, False)
                except Exception:
                    pass
        return True

    def _record_lut_rel_path_in_state(self, state, lut_path_or_rel):
        if state is None:
            return
        if lut_path_or_rel:
            norm_root = os.path.normcase(os.path.abspath(RESOLVE_LUT_ROOT))
            norm_in = os.path.normcase(os.path.abspath(lut_path_or_rel))
            if os.path.isabs(lut_path_or_rel) and norm_in.startswith(norm_root + os.sep):
                state["lut_rel_path"] = os.path.relpath(lut_path_or_rel, RESOLVE_LUT_ROOT).replace("\\", "/")
            elif self.lut_catalog:
                matched = self.lut_catalog.find_by_resolve_lut_value(lut_path_or_rel)
                state["lut_rel_path"] = matched["resolve_rel_path"] if matched else lut_path_or_rel
            else:
                state["lut_rel_path"] = lut_path_or_rel
        else:
            state["lut_rel_path"] = ""

    def apply_node12_lut(self, clip, lut_path_or_rel, state=None, project=None):
        """Apply or clear the Creative 3D `.cube` LUT on the active template's `lut` node."""
        if not clip:
            return False
        if state and state.get("lock_lut"):
            return False

        if getattr(clip, "is_photo_album_proxy", False):
            self._record_lut_rel_path_in_state(state, lut_path_or_rel)
            ok, _ = self._apply_full_state_drx_to_photo_album(project or clip.project, clip, state)
            return ok

        lut_idx = self._role_idx(clip, state, "lut")
        if not lut_idx:
            return False

        ok = self._set_graph_lut(clip, lut_idx, lut_path_or_rel)
        if not ok and project:
            try:
                project.RefreshLUTList()
                self._lut_list_refreshed = True
            except Exception:
                pass
            ok = self._set_graph_lut(clip, lut_idx, lut_path_or_rel)

        if ok and state is not None:
            self._record_lut_rel_path_in_state(state, lut_path_or_rel)
        return ok

    def apply_all_unlocked_nodes(
        self,
        clip,
        state,
        template_label=None,
        camera_label=None,
        project=None,
        bake_precision_tone=False,
    ):
        if not clip:
            return
        if getattr(clip, "is_photo_album_proxy", False):
            self._apply_full_state_drx_to_photo_album(
                project or clip.project,
                clip,
                state,
                template_label=template_label,
                camera_label=camera_label,
            )
            return

        if template_label and camera_label:
            self.apply_node01_and_11_cst(clip, template_label, camera_label, state=state, project=project)
        self.apply_node07_08_postfx_fallbacks(clip, state=state, project=project)
        self.apply_node03_wb(clip, state)
        self.apply_node04_exposure(clip, state)
        self.apply_node05_contrast(clip, state)
        self.apply_node06_saturation(clip, state)
        self.apply_node09_hsl(clip, state, project=project)
        if bake_precision_tone and not is_tone_neutral(state):
            self.bake_and_apply_node10_precision_lut(clip, state, project=project)
        else:
            self.apply_node10_tone_live_cdl(clip, state)
        self.apply_node_toggles(clip, state)
        if not state.get("lock_lut") and state.get("lut_rel_path"):
            self.apply_node12_lut(clip, state["lut_rel_path"], state, project=project)

    def inspect_12node_diagnostics(self, clip):
        if not clip:
            return ["(No active Photo Album or Timeline clip detected)"]

        state = self.load_clip_state(clip)
        tmpl = self._active_template_info(clip, state)
        expected = int(tmpl["num_nodes"])
        labels_map = tmpl["labels"]
        idx_to_role = {idx: r_key for r_key, idx in tmpl["roles"].items()}

        if getattr(clip, "is_photo_album_proxy", False):
            applied_n = int(state.get("applied_node_count", 0)) if state.get("cst_ofx_ready") else 0
            lines = [
                f"Active Target   : Photo Album '{clip.GetName()}'",
                f"Template Status : {applied_n} / {expected} Nodes ({resolve_node_template_label(tmpl['id'])})",
            ]
            for idx in range(1, expected + 1):
                role_key = idx_to_role.get(idx, "")
                lbl = labels_map.get(idx) or "PARALLEL MIXER"
                hint = NODE_PARAM_HINTS.get(role_key, NODE_PARAM_HINTS.get("mixer", ""))
                lut_note = ""
                if role_key == "lut" and state.get("lut_rel_path"):
                    lut_note = f" | LUT: {os.path.basename(state['lut_rel_path'])}"
                lines.append(f"#{idx:02d} [{lbl}] -> {hint}{lut_note}")
            if applied_n < expected:
                lines.append("! Click 'Apply Node Template + CST' in Tab 1 to build this grade on the active photo.")
            return lines

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            return ["(NodeGraph unavailable - switch to the Color Page)"]
        num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        lines = [
            f"Active Clip     : '{clip.GetName()}' ({num} / {expected} Nodes - {resolve_node_template_label(tmpl['id'])})"
        ]
        for idx in range(1, min(num, expected) + 1):
            live_lbl = ""
            if hasattr(graph, "GetNodeLabel"):
                try:
                    live_lbl = str(graph.GetNodeLabel(idx) or "").strip()
                except Exception:
                    live_lbl = ""
            role_key = idx_to_role.get(idx, "")
            role_lbl = live_lbl or labels_map.get(idx) or "PARALLEL MIXER"
            hint = NODE_PARAM_HINTS.get(role_key, NODE_PARAM_HINTS.get("mixer", ""))
            lut = self.read_node_lut(clip, idx)
            lut_note = f" | LUT: {os.path.basename(lut)}" if lut else ""
            lines.append(f"#{idx:02d} [{role_lbl}] -> {hint}{lut_note}")
        if num < expected:
            lines.append(f"! Click 'Apply Node Template + CST' in Tab 1 to apply all {expected} labeled nodes.")
        return lines

    # --------------------------------------------------------------------------
    # Clean Base Still Capture (Timeline + Photo Album) & Permanent LUT Save
    # --------------------------------------------------------------------------
    def export_clean_source_still(self, project, clip, out_png_path):
        """
        Capture the clean camera-normalized base frame (only `CST IN` and `CST OUT` active)
        for Reference Color Match on BOTH Video Timelines and Photo Albums!
        """
        if not project or not clip:
            return False

        state = self.load_clip_state(clip)
        if os.path.exists(out_png_path):
            try:
                os.remove(out_png_path)
            except OSError:
                pass

        if getattr(clip, "is_photo_album_proxy", False):
            # Temporarily stage CST-only `.drx` (`bypass_grade=True`) so exported frame is clean camera-normalized
            if state.get("cst_ofx_ready"):
                self._apply_full_state_drx_to_photo_album(project, clip, state, bypass_grade=True)
            try:
                project.ExportCurrentFrameAsStill(out_png_path)
            except Exception:
                pass
            return os.path.exists(out_png_path)

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        num = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
        if graph and num > 0:
            self.set_before_after_bypass(clip, state, bypass_grade=True)

        try:
            project.ExportCurrentFrameAsStill(out_png_path)
        finally:
            if graph and num > 0:
                self.set_before_after_bypass(clip, state, bypass_grade=False)

        return os.path.exists(out_png_path)

    def save_permanent_lut(self, project, src_cube_path, custom_name):
        """Save a `.cube` LUT permanently using `CutFlow_xxxxxx.cube` naming in `My Custom LUTs`."""
        if not src_cube_path or not os.path.exists(src_cube_path):
            return False, "Apply a LUT or run Match Reference Color first."

        cutflow_fname = format_cutflow_lut_filename(custom_name or "Custom")
        cutflow_stem = os.path.splitext(cutflow_fname)[0]

        try:
            with open(src_cube_path, "r", encoding="utf-8", errors="ignore") as f:
                raw_lines = f.readlines()
        except Exception as exc:
            return False, f"Failed to read source LUT file: {exc}"

        out_lines = []
        replaced_title = False
        for line in raw_lines:
            if not replaced_title and line.strip().upper().startswith("TITLE"):
                out_lines.append(f'TITLE "{cutflow_stem}"\n')
                replaced_title = True
            else:
                out_lines.append(line)
        if not replaced_title:
            out_lines.insert(0, f'TITLE "{cutflow_stem}"\n')

        target_dir = INSTALLED_CUTFLOW_COPY_DIR
        dest = os.path.join(target_dir, cutflow_fname)
        try:
            os.makedirs(target_dir, exist_ok=True)
            with open(dest, "w", encoding="utf-8", newline="\n") as f:
                f.writelines(out_lines)
        except OSError:
            target_dir = USER_CUSTOM_LUTS_DIR
            os.makedirs(target_dir, exist_ok=True)
            dest = os.path.join(target_dir, cutflow_fname)
            with open(dest, "w", encoding="utf-8", newline="\n") as f:
                f.writelines(out_lines)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        if self.lut_catalog:
            try:
                self.lut_catalog.refresh()
            except Exception:
                pass

        return True, f"Saved custom LUT '{cutflow_fname}' ({target_dir})."

    # --------------------------------------------------------------------------
    # Global 60fps Performance Mode & Batch Sync (Timeline + Photo Album!)
    # --------------------------------------------------------------------------
    def _iter_container_gradeable_items(self, container, scope="All", src_uid=None, src_cam=None):
        if not container or getattr(container, "is_photo_album_proxy", False):
            return []
        targets = []
        if hasattr(container, "GetTrackCount"):
            v_tracks = int(container.GetTrackCount("video") or 0)
            for t_idx in range(1, v_tracks + 1):
                if scope == "Track 1 Only" and t_idx != 1:
                    continue
                for c in (container.GetItemListInTrack("video", t_idx) or []):
                    if src_uid and self.get_clip_uid(c) == src_uid:
                        continue
                    if scope == "Same Camera Metadata":
                        if not src_cam or self.detect_clip_camera_hint(c) != src_cam:
                            continue
                    elif scope == "Flagged Clips Only":
                        try:
                            if not (c.GetFlagList() or []):
                                continue
                        except Exception:
                            continue
                    targets.append(c)
        return targets

    def set_global_performance_mode(self, container, enable_heavy_fx, active_clip=None, active_state=None):
        if not container:
            return 0
        if getattr(container, "is_photo_album_proxy", False):
            st = active_state or self.load_clip_state(container)
            ok, _ = self._apply_full_state_drx_to_photo_album(
                container.project,
                container,
                st,
                perf_60fps=(not enable_heavy_fx),
            )
            return 1 if ok else 0

        items = self._iter_container_gradeable_items(container, scope="All")
        touched = 0
        for c in items:
            if not hasattr(c, "GetNodeGraph"):
                continue
            graph = c.GetNodeGraph()
            if not graph:
                continue
            st = self.load_clip_state(c)
            tmpl = self._active_template_info(c, st)
            num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else tmpl["num_nodes"]
            if not enable_heavy_fx:
                for n_idx in tmpl["heavy_fx"]:
                    if n_idx <= num:
                        try:
                            graph.SetNodeEnabled(n_idx, False)
                        except Exception:
                            pass
            else:
                self.apply_node_toggles(c, st)
            touched += 1
        return touched

    def selective_sync_clips(
        self,
        project,
        container,
        source_clip,
        source_state,
        template_label,
        camera_label,
        node_template_label=None,
        scope="All",
        sync_master=True,
        sync_wb=False,
        sync_exp=False,
        sync_con=True,
        sync_sat=True,
        sync_tone_hsl=True,
        sync_fx=True,
        sync_lut=True,
    ):
        if not container or not source_clip:
            return 0

        # --- PATH A: Batch Apply to All Photos in Active Photo Album ---
        if getattr(source_clip, "is_photo_album_proxy", False) or getattr(container, "is_photo_album_proxy", False):
            batch_state = json.loads(json.dumps(source_state))
            if not sync_wb:
                batch_state["temp"] = 0.0
                batch_state["tint"] = 0.0
            if not sync_exp:
                batch_state["exposure"] = 0.0
                batch_state["offset"] = 0.0
            if not sync_con:
                batch_state["contrast"] = 1.0
            if not sync_sat:
                batch_state["saturation"] = 50.0
            if not sync_tone_hsl:
                for tk in ("highlights", "shadows", "whites", "blacks", "vibrance"):
                    batch_state[tk] = 0.0
                batch_state["hsl"] = make_default_hsl_dict()
            if not sync_lut:
                batch_state["lut_rel_path"] = ""

            ok, _ = self._apply_full_state_drx_to_photo_album(
                project,
                source_clip,
                batch_state,
                template_label=template_label,
                camera_label=camera_label,
                node_template_label=node_template_label,
                apply_to_all=True,
                allow_fast_middle_click=False,
            )
            return -1 if ok else 0  # -1 signals "Applied to all photos in active Photo Album"

        # --- PATH B: Selective Sync Across Video Timeline Clips ---
        src_uid = self.get_clip_uid(source_clip)
        src_cam = self.detect_clip_camera_hint(source_clip)
        node_tmpl = resolve_node_template_info(node_template_label or source_state.get("node_template_id"))
        drx_path = self.build_dynamic_drx_for_profile(
            template_label,
            camera_label,
            state=source_state,
            node_template_label=node_tmpl["id"],
        )

        targets = self._iter_container_gradeable_items(
            container, scope=scope, src_uid=src_uid, src_cam=src_cam
        )

        synced_count = 0
        for dst in targets:
            dst_state = self.load_clip_state(dst)
            graph = dst.GetNodeGraph() if hasattr(dst, "GetNodeGraph") else None
            if sync_master and graph and os.path.isfile(drx_path):
                num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
                if (
                    num != int(node_tmpl["num_nodes"])
                    or dst_state.get("node_template_id") != node_tmpl["id"]
                    or not dst_state.get("cst_ofx_ready")
                ):
                    if hasattr(graph, "ApplyGradeFromDRX") and graph.ApplyGradeFromDRX(drx_path, 0):
                        dst_state["cst_ofx_ready"] = True
                        dst_state["node_template_id"] = node_tmpl["id"]
                        dst_state["applied_node_count"] = int(node_tmpl["num_nodes"])
                        dst_state["template_id"] = source_state.get("template_id", "full_postprod")
                        dst_state["camera_profile"] = source_state.get("camera_profile", camera_label)
                        self.apply_node_labels(dst, dst_state)
                self.apply_node01_and_11_cst(dst, template_label, camera_label, state=dst_state, project=project)
                self.apply_node07_08_postfx_fallbacks(dst, state=dst_state, project=project)

            if sync_wb and not dst_state.get("lock_wb"):
                dst_state["temp"] = source_state["temp"]
                dst_state["tint"] = source_state["tint"]
                self.apply_node03_wb(dst, dst_state)
            if sync_exp and not dst_state.get("lock_exp"):
                dst_state["exposure"] = source_state["exposure"]
                dst_state["offset"] = source_state["offset"]
                self.apply_node04_exposure(dst, dst_state)
            if sync_con and not dst_state.get("lock_con"):
                dst_state["contrast"] = source_state["contrast"]
                dst_state["pivot"] = source_state["pivot"]
                self.apply_node05_contrast(dst, dst_state)
            if sync_sat and not dst_state.get("lock_sat"):
                dst_state["saturation"] = source_state["saturation"]
                self.apply_node06_saturation(dst, dst_state)
            if sync_tone_hsl:
                if not dst_state.get("lock_tone"):
                    for tk in ("highlights", "shadows", "whites", "blacks", "vibrance"):
                        dst_state[tk] = source_state.get(tk, 0.0)
                    self.apply_node10_tone_live_cdl(dst, dst_state)
                if not dst_state.get("lock_hsl"):
                    dst_state["hsl"] = json.loads(json.dumps(source_state.get("hsl", make_default_hsl_dict())))
                    dst_state["skin_prot"] = source_state.get("skin_prot", 50.0)
                    self.apply_node09_hsl(dst, dst_state, project=project)
            if sync_fx:
                for k in ("nr_on", "halation_on", "glow_on", "vignette_on", "blur_on", "hsl_on", "tone_on", "lut_on"):
                    dst_state[k] = source_state.get(k, dst_state.get(k, False))
                self.apply_node_toggles(dst, dst_state)
            if sync_lut and source_state.get("lut_rel_path") and not dst_state.get("lock_lut"):
                dst_state["lut_category"] = source_state.get("lut_category", "")
                dst_state["lut_rel_path"] = source_state["lut_rel_path"]
                self.apply_node12_lut(dst, dst_state["lut_rel_path"], dst_state, project=project)

            self.save_clip_state(dst, dst_state)
            synced_count += 1

        return synced_count
