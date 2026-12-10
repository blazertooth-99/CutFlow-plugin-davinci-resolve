# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.3.2 - DaVinci Resolve 21 Studio API Bridge
Upgrades in v1.3.2:
- Genuine DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`) creation & `Add Photo(s) to Album`
  via native PhotoAlbum API + Qt Windows UI Automation driver (`photo_album_driver.py`) —
  NEVER creates a Timeline when user chooses Photo Album!
- Clean separation between `Photo Album` (stacked-photos clip type) and `Video Timeline` (`Sm2Timeline`).
- Native Pure-Python 12-Node .drx Generation (`build_cutflow_12node_drx`) with real ResolveFX
  `Color Space Transform` on Node 01 (`CST IN`) and Node 11 (`CST OUT`) + all 12 Node Labels.
"""

import os
import re
import json
import math
import shutil
import platform
import tempfile

from .constants import (
    METADATA_STATE_KEY,
    TOTAL_PIPELINE_NODES,
    NODE_CST_IN,
    NODE_NR,
    NODE_WB,
    NODE_EXPOSURE,
    NODE_CONTRAST,
    NODE_SATURATION,
    NODE_HALATION,
    NODE_GLOW,
    NODE_HSL,
    NODE_TONE,
    NODE_CST_OUT,
    NODE_LUT,
    NODE_LABELS,
    NODE_PARAM_HINTS,
    HEAVY_FX_NODES,
    STILL_PHOTO_EXTENSIONS,
    VIDEO_MEDIA_EXTENSIONS,
    MASTER_TEMPLATES,
    MASTER_TEMPLATES_DIR,
    STATE_CACHE_DIR,
    TEMP_DIR,
    INSTALLED_CUTFLOW_SYSTEM_LUT_DIR,
    INSTALLED_CUTFLOW_DYNAMIC_LUT_DIR,
    INSTALLED_CUTFLOW_COPY_DIR,
    USER_CUSTOM_LUTS_DIR,
    RESOLVE_LUT_ROOT,
    format_cutflow_lut_filename,
    make_default_clip_state,
    make_default_hsl_dict,
    resolve_camera_info,
    resolve_camera_label,
    resolve_template_info,
    resolve_template_label,
)
from ..color_engine.system_luts import (
    build_all_system_luts,
    is_tone_neutral,
    bake_node10_tone_lut,
    is_hsl_neutral,
    bake_node09_hsl_lut,
)
from ..color_engine.drx_builder import build_cutflow_12node_drx
from .photo_album_driver import (
    create_or_append_photo_album_win_uia,
    create_photo_album_macos_applescript,
    open_existing_photo_album_win_uia,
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


class ResolveBridge:
    """Controller for CutFlow's 12-Node Atomic pipeline, Photo Albums, and Video Timelines."""

    LEGACY_ALBUM_PREFIX = "CutFlow Album - "

    def __init__(self, resolve_obj, lut_catalog=None):
        self.resolve = resolve_obj
        self.lut_catalog = lut_catalog
        self._lut_list_refreshed = False
        self._known_albums_path = os.path.join(STATE_CACHE_DIR, "known_photo_albums.json")
        self._known_albums = self._load_known_album_names()

    # --------------------------------------------------------------------------
    # Known Photo Album Name Registry (Tracks user-named Photo Albums cleanly)
    # --------------------------------------------------------------------------
    def _load_known_album_names(self):
        if os.path.exists(self._known_albums_path):
            try:
                with open(self._known_albums_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return set(str(x) for x in data if x)
            except Exception:
                pass
        return set()

    def _register_known_album_name(self, album_name):
        if not album_name:
            return
        self._known_albums.add(str(album_name))
        try:
            os.makedirs(STATE_CACHE_DIR, exist_ok=True)
            with open(self._known_albums_path, "w", encoding="utf-8") as f:
                json.dump(sorted(self._known_albums), f, indent=2)
        except Exception:
            pass

    # --------------------------------------------------------------------------
    # LUT Discovery & System LUT Readiness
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

    # --------------------------------------------------------------------------
    # Media Type & Native Resolve 21 PhotoAlbum Introspection Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _get_all_sm2timeline_names(project):
        """Return set of all Timeline (`Sm2Timeline`) names in the project (excludes `Sm2MpPhotoAlbumClip`)."""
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
        """
        Return True ONLY if `mp_item` is a genuine DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`),
        NEVER a `Timeline` (`Sm2MpTimelineClip`) or raw still/video media file.
        """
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
        if any(t in ctype for t in ("timeline", "compound", "multicam", "fusion", "generator", "title", "audio", "still", "video", "image")):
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
        # Container clip in MediaPool with no external file path and not in Sm2Timeline -> Sm2MpPhotoAlbumClip
        return bool(name and not fpath and ctype == "")

    @staticmethod
    def is_still_photo_mp_item(mp_item):
        if not mp_item:
            return False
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
        if not mp_item:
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
    def _is_container_mp_item(cls, mp_item, project=None, known_timeline_names=None):
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).lower()
            if any(k in ctype for k in ("timeline", "album", "compound", "multicam", "fusion")):
                return True
        except Exception:
            pass
        return cls.is_photo_album_mp_item(mp_item, project=project, known_timeline_names=known_timeline_names)

    @staticmethod
    def _has_native_photo_album_api(project, mp):
        return any(
            hasattr(obj, fn)
            for obj, fns in (
                (project, ("GetCurrentPhotoAlbum", "GetPhotoAlbumCount", "GetPhotoAlbumList", "CreatePhotoAlbum")),
                (mp, ("CreatePhotoAlbumFromClips", "CreatePhotoAlbum", "CreateEmptyPhotoAlbum")),
            )
            for fn in fns
            if obj is not None
        )

    @staticmethod
    def _get_current_native_photo_album(project):
        if not project:
            return None
        if hasattr(project, "GetCurrentPhotoAlbum"):
            try:
                alb = project.GetCurrentPhotoAlbum()
                if alb:
                    return alb
            except Exception:
                pass
        return None

    @staticmethod
    def _list_native_photo_albums(project):
        albums = []
        if not project:
            return albums
        if hasattr(project, "GetPhotoAlbumList"):
            try:
                res = project.GetPhotoAlbumList() or []
                if res:
                    return list(res)
            except Exception:
                pass
        if hasattr(project, "GetPhotoAlbumCount") and hasattr(project, "GetPhotoAlbumByIndex"):
            try:
                cnt = int(project.GetPhotoAlbumCount() or 0)
                for idx in range(1, cnt + 1):
                    alb = project.GetPhotoAlbumByIndex(idx)
                    if alb:
                        albums.append(alb)
            except Exception:
                pass
        return albums

    def _find_native_photo_album_by_name(self, project, target_name):
        for alb in self._list_native_photo_albums(project):
            try:
                if hasattr(alb, "GetName") and alb.GetName() == target_name:
                    return alb
            except Exception:
                pass
        return None

    @staticmethod
    def _get_native_album_items(photo_album):
        if not photo_album:
            return []
        for fn_name in ("GetPhotoList", "GetPhotos", "GetItemList", "GetClipList"):
            if hasattr(photo_album, fn_name):
                try:
                    items = getattr(photo_album, fn_name)()
                    if isinstance(items, (list, tuple)):
                        return list(items)
                    if isinstance(items, dict):
                        return list(items.values())
                except Exception:
                    pass
        return []

    @staticmethod
    def _get_active_item_from_native_album(photo_album):
        if not photo_album:
            return None
        for fn_name in ("GetCurrentPhotoItem", "GetCurrentItem", "GetCurrentVideoItem"):
            if hasattr(photo_album, fn_name):
                try:
                    item = getattr(photo_album, fn_name)()
                    if item:
                        return item
                except Exception:
                    pass
        if hasattr(photo_album, "GetSelectedPhotos"):
            try:
                sel = photo_album.GetSelectedPhotos() or []
                if sel:
                    return sel[0]
            except Exception:
                pass
        items = ResolveBridge._get_native_album_items(photo_album)
        return items[0] if items else None

    def _is_photo_album_container(self, container, native_photo_album=None, project=None):
        """
        Detect whether `container` is a genuine DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`)
        as opposed to a `Timeline` (`Sm2Timeline`).
        In Resolve 21.0.4+, `GetCurrentTimeline()` wraps the active Photo Album's `Sm2Sequence`,
        while `GetTimelineByIndex(1..N)` ONLY lists `Sm2Timeline` objects!
        """
        if not container:
            return False
        if native_photo_album is not None and container == native_photo_album:
            return True
        if not hasattr(container, "GetTrackCount"):
            return True
        name = ""
        try:
            name = (container.GetName() or "").strip()
        except Exception:
            name = ""
        if not name:
            return False
        if project is not None:
            tl_names = self._get_all_sm2timeline_names(project)
            if name not in tl_names:
                return True
            alb_names = set(self.list_existing_photo_album_names(project))
            return name in alb_names
        return name in self._known_albums

    def list_existing_photo_album_names(self, project):
        """
        Return sorted list of genuine DaVinci Resolve `Photo Album` names in the project
        (strictly excludes `Timeline` objects!).
        """
        names = []
        seen = set()
        if not project:
            return names
        for alb in self._list_native_photo_albums(project):
            try:
                nm = (alb.GetName() or "").strip()
                if nm and nm not in seen:
                    seen.add(nm)
                    names.append(nm)
            except Exception:
                pass

        tl_names = self._get_all_sm2timeline_names(project)
        mp = project.GetMediaPool() if hasattr(project, "GetMediaPool") else None
        folders_to_scan = []
        if mp:
            try:
                cur_f = mp.GetCurrentFolder()
                if cur_f:
                    folders_to_scan.append(cur_f)
            except Exception:
                pass
            try:
                root_f = mp.GetRootFolder()
                if root_f and root_f not in folders_to_scan:
                    folders_to_scan.append(root_f)
                for sub_f in ((root_f.GetSubFolderList() or []) if root_f else []):
                    if sub_f and sub_f not in folders_to_scan:
                        folders_to_scan.append(sub_f)
            except Exception:
                pass

        for fld in folders_to_scan:
            try:
                clip_list = fld.GetClipList() or []
            except Exception:
                clip_list = []
            for it in clip_list:
                if self.is_photo_album_mp_item(it, project=project, known_timeline_names=tl_names):
                    try:
                        nm = (it.GetName() or "").strip()
                        if nm and nm not in seen:
                            seen.add(nm)
                            names.append(nm)
                    except Exception:
                        pass
        return names

    def suggest_next_photo_album_name(self, project):
        existing = set(self.list_existing_photo_album_names(project))
        idx = 1
        while f"Photo Album {idx}" in existing:
            idx += 1
        return f"Photo Album {idx}"

    def get_project_timeline_clip(self):
        """
        Returns (project, active_container, active_clip_or_photo_item).
        Supports both Video Timelines / Photo Album Strips AND Resolve 21.1+ native PhotoAlbums!
        """
        if not self.resolve:
            return None, None, None
        pm = self.resolve.GetProjectManager()
        if not pm:
            return None, None, None
        project = pm.GetCurrentProject()
        if not project:
            return None, None, None

        page = None
        try:
            page = self.resolve.GetCurrentPage()
        except Exception:
            pass

        native_album = self._get_current_native_photo_album(project)
        if page == "photo" and native_album:
            p_item = self._get_active_item_from_native_album(native_album)
            if p_item and hasattr(p_item, "GetNodeGraph"):
                return project, native_album, p_item

        timeline = project.GetCurrentTimeline()
        clip = None
        if timeline:
            try:
                clip = timeline.GetCurrentVideoItem()
            except Exception:
                clip = None
            if clip is None and hasattr(timeline, "GetSelectedClips"):
                try:
                    sel = timeline.GetSelectedClips() or []
                    if sel:
                        clip = sel[0]
                except Exception:
                    pass
            if clip is None and hasattr(timeline, "GetItemListInTrack"):
                try:
                    track_items = timeline.GetItemListInTrack("video", 1) or []
                    if track_items:
                        clip = track_items[0]
                except Exception:
                    pass
        if clip is not None:
            return project, timeline, clip

        if native_album:
            p_item = self._get_active_item_from_native_album(native_album)
            if p_item:
                return project, native_album, p_item

        return project, timeline, None

    def inspect_media_context(self):
        """Inspects active Timeline, Photo Album, and selected/imported Media Pool items."""
        ctx = {
            "page": None,
            "mode": "NO_MEDIA",  # TIMELINE | PHOTO_ALBUM_SYNCED | PHOTO_ALBUM_PENDING | NO_MEDIA
            "project": None,
            "timeline": None,
            "photo_album": None,
            "active_container": None,
            "active_album_name": "",
            "suggested_album_name": "Photo Album 1",
            "existing_album_names": [],
            "has_native_album_api": False,
            "clip": None,
            "clip_name": "Belum ada foto / klip aktif",
            "clip_uid": "no_clip",
            "is_photo_clip": False,
            "node_count": 0,
            "album_folder_name": "",
            "album_photo_items": [],
            "folder_video_items": [],
            "album_all_gradeable": [],
            "selected_mp_items": [],
            "selected_photo_items": [],
            "selected_video_items": [],
            "pending_new_photos": 0,
        }
        if not self.resolve:
            return ctx

        try:
            ctx["page"] = self.resolve.GetCurrentPage()
        except Exception:
            ctx["page"] = None

        project, container, clip = self.get_project_timeline_clip()
        ctx["project"] = project
        if not project:
            return ctx

        ctx["timeline"] = project.GetCurrentTimeline()
        ctx["photo_album"] = self._get_current_native_photo_album(project)
        ctx["active_container"] = container
        ctx["clip"] = clip

        mp = project.GetMediaPool()
        ctx["has_native_album_api"] = self._has_native_photo_album_api(project, mp)

        tl_names = self._get_all_sm2timeline_names(project)
        folder = mp.GetCurrentFolder() if mp else None
        if folder:
            try:
                raw_folder_name = folder.GetName() or "Master"
                if raw_folder_name.startswith(self.LEGACY_ALBUM_PREFIX):
                    raw_folder_name = raw_folder_name[len(self.LEGACY_ALBUM_PREFIX):].strip() or "Photo Album 1"
                ctx["album_folder_name"] = raw_folder_name
                raw_items = folder.GetClipList() or []
            except Exception:
                raw_items = []
            photos = [it for it in raw_items if self.is_still_photo_mp_item(it)]
            videos = [it for it in raw_items if self.is_video_mp_item(it)]
            gradeable = [
                it for it in raw_items
                if not self._is_container_mp_item(it, project=project, known_timeline_names=tl_names)
            ]
            ctx["album_photo_items"] = photos
            ctx["folder_video_items"] = videos
            ctx["album_all_gradeable"] = gradeable

        if mp and hasattr(mp, "GetSelectedClips"):
            try:
                sel_mp = [
                    it for it in (mp.GetSelectedClips() or [])
                    if not self._is_container_mp_item(it, project=project, known_timeline_names=tl_names)
                ]
                ctx["selected_mp_items"] = sel_mp
                ctx["selected_photo_items"] = [it for it in sel_mp if self.is_still_photo_mp_item(it)]
                ctx["selected_video_items"] = [it for it in sel_mp if self.is_video_mp_item(it)]
            except Exception:
                pass

        if clip:
            try:
                ctx["clip_name"] = clip.GetName() or "Active Item"
            except Exception:
                ctx["clip_name"] = "Active Item"
            ctx["clip_uid"] = self.get_clip_uid(clip)
            try:
                mpi = clip.GetMediaPoolItem() if hasattr(clip, "GetMediaPoolItem") else clip
                ctx["is_photo_clip"] = self.is_still_photo_mp_item(mpi)
            except Exception:
                ctx["is_photo_clip"] = False
            if hasattr(clip, "GetNodeGraph"):
                try:
                    graph = clip.GetNodeGraph()
                    if graph and hasattr(graph, "GetNumNodes"):
                        ctx["node_count"] = int(graph.GetNumNodes() or 0)
                except Exception:
                    ctx["node_count"] = 0

        container_name = ""
        if container and hasattr(container, "GetName"):
            try:
                container_name = container.GetName() or ""
            except Exception:
                container_name = ""

        is_album_container = self._is_photo_album_container(container, ctx["photo_album"], project=project)
        ctx["existing_album_names"] = self.list_existing_photo_album_names(project)
        ctx["suggested_album_name"] = self.suggest_next_photo_album_name(project)
        if is_album_container and container_name:
            ctx["active_album_name"] = container_name
            ctx["is_photo_clip"] = True

        has_photos_ready = len(ctx["selected_photo_items"]) > 0 or len(ctx["album_photo_items"]) > 0
        on_photo_or_media = ctx["page"] in ("photo", "media")

        if is_album_container and container:
            existing_media_ids = self._get_container_media_ids(container)
            candidate_check = ctx["selected_photo_items"] or ctx["album_photo_items"]
            missing = [
                p for p in candidate_check
                if self._get_mp_media_id(p) not in existing_media_ids
            ]
            ctx["pending_new_photos"] = len(missing)

        if clip and is_album_container:
            ctx["mode"] = "PHOTO_ALBUM_PENDING" if ctx["pending_new_photos"] > 0 else "PHOTO_ALBUM_SYNCED"
        elif on_photo_or_media and (has_photos_ready or len(ctx["selected_mp_items"]) > 0):
            ctx["mode"] = "PHOTO_ALBUM_PENDING"
        elif clip is None and (has_photos_ready or len(ctx["selected_mp_items"]) > 0):
            ctx["mode"] = "PHOTO_ALBUM_PENDING"
        elif clip is not None:
            ctx["mode"] = "TIMELINE"
        else:
            ctx["mode"] = "NO_MEDIA"

        return ctx

    @staticmethod
    def _get_mp_media_id(mp_item):
        if not mp_item:
            return ""
        for attr in ("GetMediaId", "GetUniqueId", "GetName"):
            if hasattr(mp_item, attr):
                try:
                    val = getattr(mp_item, attr)()
                    if val:
                        return str(val)
                except Exception:
                    pass
        return ""

    def _find_timeline_by_name(self, project, target_name):
        if not project or not target_name:
            return None
        try:
            count = int(project.GetTimelineCount() or 0)
        except Exception:
            count = 0
        for idx in range(1, count + 1):
            try:
                tl = project.GetTimelineByIndex(idx)
                if tl and tl.GetName() == target_name:
                    return tl
            except Exception:
                pass
        return None

    def _get_container_media_ids(self, container):
        if not container:
            return set()
        if hasattr(container, "GetTrackCount"):
            return self._get_timeline_media_ids(container)
        ids = set()
        for item in self._get_native_album_items(container):
            try:
                mpi = item.GetMediaPoolItem() if hasattr(item, "GetMediaPoolItem") else item
                mid = self._get_mp_media_id(mpi)
                if mid:
                    ids.add(mid)
            except Exception:
                pass
        return ids

    def _get_timeline_media_ids(self, timeline):
        ids = set()
        if not timeline:
            return ids
        try:
            v_tracks = int(timeline.GetTrackCount("video") or 0)
        except Exception:
            v_tracks = 0
        for t_idx in range(1, v_tracks + 1):
            for item in (timeline.GetItemListInTrack("video", t_idx) or []):
                try:
                    mpi = item.GetMediaPoolItem()
                    mid = self._get_mp_media_id(mpi)
                    if mid:
                        ids.add(mid)
                except Exception:
                    pass
        return ids

    def _iter_container_gradeable_items(self, container, scope="All", src_uid=None, src_cam=None):
        """Iterate gradeable items across either a Timeline OR a Resolve 21 native PhotoAlbum."""
        if not container:
            return []
        targets = []
        if hasattr(container, "GetTrackCount"):
            v_tracks = int(container.GetTrackCount("video") or 0)
            for t_idx in range(1, v_tracks + 1):
                if scope in ("Track 1 Only", "Track 1 Saja") and t_idx != 1:
                    continue
                for c in (container.GetItemListInTrack("video", t_idx) or []):
                    if src_uid and self.get_clip_uid(c) == src_uid:
                        continue
                    if scope in ("Same Camera Metadata", "Kamera Sama"):
                        if not src_cam or self.detect_clip_camera_hint(c) != src_cam:
                            continue
                    elif scope in ("Flagged Clips Only", "Klip Ber-Flag"):
                        try:
                            if not (c.GetFlagList() or []):
                                continue
                        except Exception:
                            continue
                    targets.append(c)
        else:
            for c in self._get_native_album_items(container):
                if src_uid and self.get_clip_uid(c) == src_uid:
                    continue
                if scope in ("Same Camera Metadata", "Kamera Sama"):
                    if not src_cam or self.detect_clip_camera_hint(c) != src_cam:
                        continue
                elif scope in ("Flagged Clips Only", "Klip Ber-Flag"):
                    try:
                        if hasattr(c, "GetFlagList") and not (c.GetFlagList() or []):
                            continue
                    except Exception:
                        continue
                targets.append(c)
        return targets

    @staticmethod
    def _frames_to_timecode(frame_num, fps_float):
        fps = max(1, int(round(fps_float)))
        total = max(0, int(frame_num))
        ff = total % fps
        total_sec = total // fps
        ss = total_sec % 60
        mm = (total_sec // 60) % 60
        hh = total_sec // 3600
        return f"{hh:02d}:{mm:02d}:{ss:02d}:{ff:02d}"

    # --------------------------------------------------------------------------
    # Selection-First Photo Album & Video Timeline Engine (ZERO Folder Generation!)
    # --------------------------------------------------------------------------
    def _try_create_or_update_native_photo_album(self, project, mp, album_name, photo_items):
        """
        Try creating or updating a native Resolve 21.1+ PhotoAlbum object if exposed.
        Never creates any Media Pool folder!
        """
        if not self._has_native_photo_album_api(project, mp):
            return None, 0, False

        alb = self._find_native_photo_album_by_name(project, album_name)
        created_new = False
        added_count = 0

        if alb is None:
            for host, fn_name, args in (
                (mp, "CreatePhotoAlbumFromClips", (album_name, photo_items)),
                (mp, "CreatePhotoAlbum", (album_name, photo_items)),
                (project, "CreatePhotoAlbum", (album_name, photo_items)),
                (mp, "CreateEmptyPhotoAlbum", (album_name,)),
                (mp, "CreatePhotoAlbum", (album_name,)),
                (project, "CreatePhotoAlbum", (album_name,)),
            ):
                if host is not None and hasattr(host, fn_name):
                    try:
                        alb = getattr(host, fn_name)(*args)
                        if alb:
                            created_new = True
                            if len(args) == 2:
                                added_count = len(photo_items)
                            break
                    except Exception:
                        continue

        if alb is None:
            return None, 0, False

        if hasattr(project, "SetCurrentPhotoAlbum"):
            try:
                project.SetCurrentPhotoAlbum(alb)
            except Exception:
                pass

        existing_ids = self._get_container_media_ids(alb)
        missing = [it for it in photo_items if self._get_mp_media_id(it) not in existing_ids]
        if missing:
            appended = False
            for host, fn_name in (
                (alb, "AddPhotos"),
                (alb, "AppendPhotos"),
                (mp, "AppendToPhotoAlbum"),
            ):
                if host is not None and hasattr(host, fn_name):
                    try:
                        if getattr(host, fn_name)(missing):
                            added_count += len(missing)
                            appended = True
                            break
                    except Exception:
                        continue
            if not appended and created_new and added_count == 0:
                added_count = len(existing_ids)

        return alb, added_count, created_new

    def create_photo_album_from_imported(
        self,
        album_name="",
        add_to_existing=False,
        require_selection=False,
        switch_page=True,
    ):
        """
        Create a genuine DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`, stacked-photos icon —
        NEVER a `Timeline`!) or append selected imported photos to an existing Photo Album:
          1. User imports photos into Media Pool
          2. User selects photos in Media Pool (falls back to imported photos in current bin if none highlighted)
          3. User inputs Photo Album name
          4. Creates genuine Photo Album (or adds selected photos via `Add Photo(s) to Album`) with ZERO folders & ZERO timelines!
        """
        ctx = self.inspect_media_context()
        project = ctx["project"]
        mp = project.GetMediaPool() if project else None
        if not project or not mp:
            return False, "Project atau Media Pool DaVinci Resolve tidak ditemukan.", None

        # Step 1: Selection-first photo lookup
        used_selection = False
        if ctx["selected_photo_items"]:
            photo_candidates = list(ctx["selected_photo_items"])
            used_selection = True
        elif ctx["selected_mp_items"] and not any(self.is_video_mp_item(x) for x in ctx["selected_mp_items"]):
            photo_candidates = list(ctx["selected_mp_items"])
            used_selection = True
        elif not require_selection and ctx["album_photo_items"]:
            photo_candidates = list(ctx["album_photo_items"])
            used_selection = False
        else:
            return (
                False,
                "Import beberapa foto ke Media Pool lalu pilih (select) foto yang ingin dibuatkan Photo Album.",
                None,
            )

        # Step 2: Resolve exact Photo Album name
        existing_albums = set(ctx.get("existing_album_names") or [])
        clean_name = str(album_name or "").strip()
        if not clean_name:
            if add_to_existing and ctx["active_album_name"] in existing_albums:
                clean_name = ctx["active_album_name"]
            else:
                clean_name = ctx["suggested_album_name"] or "Photo Album 1"

        is_existing_target = bool(add_to_existing and clean_name in existing_albums)

        # If targeting an existing Photo Album that is ALREADY the active sequence and already contains all candidate photos,
        # skip context-menu automation and simply switch to grading page so the user can grade immediately!
        if is_existing_target and ctx["timeline"]:
            try:
                cur_seq_name = (ctx["timeline"].GetName() or "").strip()
            except Exception:
                cur_seq_name = ""
            if cur_seq_name == clean_name:
                existing_ids = self._get_timeline_media_ids(ctx["timeline"])
                new_only = [it for it in photo_candidates if self._get_mp_media_id(it) not in existing_ids]
                if not new_only:
                    if switch_page:
                        target_page = "color" if ctx["page"] == "color" else "photo"
                        try:
                            if self.resolve.GetCurrentPage() != target_page:
                                self.resolve.OpenPage(target_page)
                        except Exception:
                            pass
                    _, _, active_clip = self.get_project_timeline_clip()
                    return True, f"Photo Album '{clean_name}' siap digrading.", active_clip
                photo_candidates = new_only
                used_selection = False

        # Guard: prevent name collision with an existing Video Timeline of the same name
        tl_names = self._get_all_sm2timeline_names(project)
        if clean_name in tl_names and not is_existing_target:
            return (
                False,
                f"Nama '{clean_name}' sudah dipakai oleh Video Timeline. Gunakan nama lain untuk Photo Album.",
                None,
            )

        self._register_known_album_name(clean_name)

        # Step 3A: Try Resolve 21.1.2+ native Python PhotoAlbum API if exposed
        native_alb, nat_added, nat_created = self._try_create_or_update_native_photo_album(
            project, mp, clean_name, photo_candidates
        )
        if native_alb is not None:
            if switch_page and ctx["page"] not in ("photo", "color"):
                try:
                    self.resolve.OpenPage("photo")
                except Exception:
                    pass
            _, _, active_clip = self.get_project_timeline_clip()
            sel_count = len(photo_candidates)
            if nat_created:
                return True, f"Photo Album '{clean_name}' dibuat ({sel_count} foto).", active_clip
            if nat_added > 0:
                return True, f"+{nat_added} foto ditambahkan ke Photo Album '{clean_name}'.", active_clip
            return True, f"Photo Album '{clean_name}' aktif.", active_clip

        # Step 3B: Drive DaVinci Resolve 21's native Photo Album UI (`Create New Photo Album Using Selected Clips...`
        #          / `Add Photo(s) to Album`) -> creates genuine `Sm2MpPhotoAlbumClip` (NEVER a Timeline!)
        try:
            if platform.system() == "Windows":
                ok_uia, msg_uia = create_or_append_photo_album_win_uia(
                    self.resolve,
                    project,
                    mp,
                    album_name=clean_name,
                    photo_items=photo_candidates,
                    is_existing_album=is_existing_target,
                    user_had_selection=used_selection,
                    album_checker_fn=lambda it: self.is_photo_album_mp_item(it, project=project, known_timeline_names=tl_names),
                )
            elif platform.system() == "Darwin":
                ok_uia, msg_uia = create_photo_album_macos_applescript(clean_name)
            else:
                ok_uia, msg_uia = False, "Pembuatan Photo Album otomatis belum didukung di sistem operasi ini."
        except Exception as exc:  # never let automation errors crash the CutFlow UI loop
            ok_uia, msg_uia = False, f"Automasi Photo Album gagal: {exc}"

        if not ok_uia:
            return False, msg_uia, None

        if switch_page:
            target_page = "color" if ctx["page"] == "color" else "photo"
            try:
                if self.resolve.GetCurrentPage() != target_page:
                    self.resolve.OpenPage(target_page)
            except Exception:
                pass

        _, container, active_clip = self.get_project_timeline_clip()
        container_name = ""
        try:
            container_name = (container.GetName() or "").strip() if container else ""
        except Exception:
            container_name = ""
        if (active_clip is None or container_name != clean_name) and platform.system() == "Windows":
            # Photo Album exists but is not yet the active sequence -> open it so grading works immediately
            try:
                open_existing_photo_album_win_uia(self.resolve, project, mp, clean_name)
            except Exception:
                pass
            _, _, active_clip = self.get_project_timeline_clip()

        return True, msg_uia, active_clip

    def activate_existing_photo_album(self, album_name="", switch_page=True):
        """Open/activate an existing Photo Album in Media Pool (e.g. when user created one manually and clicked 'Muat')."""
        ctx = self.inspect_media_context()
        project = ctx["project"]
        mp = project.GetMediaPool() if project else None
        if not project or not mp:
            return False
        existing = list(ctx.get("existing_album_names") or [])
        target_name = str(album_name or "").strip() or (existing[-1] if existing else "")
        if not target_name:
            return False
        if platform.system() == "Windows":
            try:
                open_existing_photo_album_win_uia(self.resolve, project, mp, target_name)
            except Exception:
                pass
        if switch_page and ctx.get("page") not in ("photo", "color"):
            try:
                self.resolve.OpenPage("photo")
            except Exception:
                pass
        _, _, clip = self.get_project_timeline_clip()
        return clip is not None

    def create_or_sync_video_timeline(self, timeline_name="", switch_page=True):
        """Create or append selected/imported video clips to a Video Timeline (no folder created)."""
        ctx = self.inspect_media_context()
        project = ctx["project"]
        mp = project.GetMediaPool() if project else None
        if not project or not mp:
            return False, "Project atau Media Pool DaVinci Resolve tidak ditemukan.", None

        candidates = (
            ctx["selected_video_items"]
            or ctx["selected_mp_items"]
            or ctx["folder_video_items"]
            or ctx["album_all_gradeable"]
        )
        if not candidates:
            if ctx["timeline"] and ctx["clip"]:
                if switch_page and ctx["page"] != "color":
                    try:
                        self.resolve.OpenPage("color")
                    except Exception:
                        pass
                return True, f"Timeline '{ctx['timeline'].GetName()}' aktif pada klip '{ctx['clip_name']}'.", ctx["clip"]
            return False, "Import lalu pilih klip video di Media Pool terlebih dahulu.", None

        clean_tl_name = str(timeline_name or "").strip()
        if not clean_tl_name:
            if ctx["timeline"] and not self._is_photo_album_container(ctx["timeline"], ctx["photo_album"], project=project):
                try:
                    clean_tl_name = ctx["timeline"].GetName() or ""
                except Exception:
                    clean_tl_name = ""
            if not clean_tl_name:
                base_folder = ctx["album_folder_name"] or "1"
                clean_tl_name = "Timeline 1" if base_folder == "Master" else f"Timeline {base_folder}"

        tl = self._find_timeline_by_name(project, clean_tl_name)
        created_new = False
        added_count = 0

        if tl is None:
            tl = mp.CreateTimelineFromClips(clean_tl_name, candidates)
            if tl is None:
                tl = mp.CreateEmptyTimeline(clean_tl_name)
                if tl:
                    project.SetCurrentTimeline(tl)
                    mp.AppendToTimeline(candidates)
            if tl is None:
                return False, f"Gagal membuat Video Timeline '{clean_tl_name}'.", None
            created_new = True
            added_count = len(candidates)
        else:
            project.SetCurrentTimeline(tl)
            existing_ids = self._get_timeline_media_ids(tl)
            new_clips = [it for it in candidates if self._get_mp_media_id(it) not in existing_ids]
            if new_clips:
                mp.AppendToTimeline(new_clips)
                added_count = len(new_clips)

        project.SetCurrentTimeline(tl)
        if ctx["selected_mp_items"]:
            sel_mid = self._get_mp_media_id(ctx["selected_mp_items"][0])
            self._jump_timeline_to_media_id(project, tl, sel_mid)

        if switch_page and ctx["page"] != "color":
            try:
                self.resolve.OpenPage("color")
            except Exception:
                pass

        _, _, active_clip = self.get_project_timeline_clip()
        total_clips = len(self._get_timeline_media_ids(tl))

        if created_new:
            msg = f"Video Timeline '{clean_tl_name}' dibuat ({added_count} klip)."
        elif added_count > 0:
            msg = f"+{added_count} klip ditambahkan ke Timeline '{clean_tl_name}' (total {total_clips} klip)."
        else:
            msg = f"Video Timeline '{clean_tl_name}' aktif ({total_clips} klip)."

        return True, msg, active_clip

    def sync_media_target(self, target_mode="photo_album", custom_name="", add_to_existing=False, switch_page=True):
        """
        Unified Media Target Dispatcher:
        - 'photo_album'    : Creates Photo Album or adds selected photos to Photo Album (no folder created)
        - 'video_timeline' : Creates or appends selected video clips to Video Timeline
        """
        mode = str(target_mode or "photo_album").lower()
        if mode == "video_timeline":
            return self.create_or_sync_video_timeline(timeline_name=custom_name, switch_page=switch_page)
        return self.create_photo_album_from_imported(
            album_name=custom_name,
            add_to_existing=add_to_existing,
            require_selection=False,
            switch_page=switch_page,
        )

    def sync_active_photo_album(self, switch_to_color_page=True):
        """Backward-compatible alias calling create_photo_album_from_imported()."""
        return self.create_photo_album_from_imported(switch_page=switch_to_color_page)

    def _jump_timeline_to_media_id(self, project, timeline, target_media_id):
        if not timeline or not target_media_id:
            return
        try:
            fps_str = str(timeline.GetSetting("timelineFrameRate") or project.GetSetting("timelineFrameRate") or "24")
            fps_val = float(fps_str.split()[0])
        except Exception:
            fps_val = 24.0

        for item in (timeline.GetItemListInTrack("video", 1) or []):
            try:
                mid = self._get_mp_media_id(item.GetMediaPoolItem())
                if mid == target_media_id:
                    start_frame = int(item.GetStart())
                    tc = self._frames_to_timecode(start_frame, fps_val)
                    timeline.SetCurrentTimecode(tc)
                    return
            except Exception:
                pass

    # --------------------------------------------------------------------------
    # Clip Identifiers & Auto Camera Profile Hint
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
        if not clip:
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
        """Suggest the best beginner-friendly Camera Profile label based on clip metadata or photo type."""
        hint = self.detect_clip_camera_hint(clip)
        if hint:
            matched = resolve_camera_label(hint)
            if matched != "Standar / Non-LOG (Rec.709)":
                return matched
        try:
            mpi = clip.GetMediaPoolItem() if (clip and hasattr(clip, "GetMediaPoolItem")) else clip
            if self.is_still_photo_mp_item(mpi):
                return "Foto Kamera / HP (sRGB)"
        except Exception:
            pass
        return "Standar / Non-LOG (Rec.709)"

    # --------------------------------------------------------------------------
    # Per-Clip State Storage
    # --------------------------------------------------------------------------
    def _cache_file_for_clip(self, clip):
        uid = sanitize_filename(self.get_clip_uid(clip), 64)
        return os.path.join(STATE_CACHE_DIR, f"{uid}.json")

    def load_clip_state(self, clip):
        state = make_default_clip_state()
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
                if mpi:
                    raw = mpi.GetMetadata(METADATA_STATE_KEY)
                    if raw:
                        loaded = json.loads(raw)
            except Exception:
                loaded = None

        if isinstance(loaded, dict):
            for k in state.keys():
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
        else:
            # Smart initial defaults for a brand-new ungraded photo or clip
            rec_cam = self.detect_recommended_camera_profile(clip)
            state["camera_profile"] = rec_cam
            if rec_cam == "Foto Kamera / HP (sRGB)":
                state["template_id"] = "photo_album_srgb"

        live_lut = self.read_node_lut(clip, NODE_LUT)
        if live_lut:
            state["lut_rel_path"] = live_lut
            if self.lut_catalog:
                matched = self.lut_catalog.find_by_resolve_lut_value(live_lut)
                if matched:
                    state["lut_category"] = matched["category"]

        # Detect if the clip already has CutFlow's 12 labeled nodes + OFX CST applied
        if not state.get("cst_ofx_ready") and hasattr(clip, "GetNodeGraph"):
            try:
                graph = clip.GetNodeGraph()
                if graph and self._graph_has_cutflow_cst_nodes(graph):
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
            if mpi:
                mpi.SetMetadata(METADATA_STATE_KEY, payload)
        except Exception:
            pass

    # --------------------------------------------------------------------------
    # Native 12-Node .drx Builder + Real OFX CST In/Out + Node Labels
    # --------------------------------------------------------------------------
    def ensure_default_master_drx_files(self):
        """Ensure the 3 default Master .drx files exist on disk with labels & OFX CST."""
        generated = []
        for tmpl_label, tmpl_info in MASTER_TEMPLATES.items():
            cam_default = (
                "Foto Kamera / HP (sRGB)"
                if tmpl_info["id"] == "photo_album_srgb"
                else "Standar / Non-LOG (Rec.709)"
            )
            dst = os.path.join(MASTER_TEMPLATES_DIR, tmpl_info["file"])
            try:
                build_cutflow_12node_drx(dst, template_label=tmpl_label, camera_label=cam_default)
                generated.append(dst)
            except Exception:
                pass
        return generated

    def get_available_drx_templates(self):
        if not os.path.isdir(MASTER_TEMPLATES_DIR):
            return []
        return sorted(f for f in os.listdir(MASTER_TEMPLATES_DIR) if f.lower().endswith(".drx"))

    def build_dynamic_drx_for_profile(self, template_label, camera_label, state=None):
        """
        Generate a tailored 12-node .drx file configured with the exact ResolveFX
        Color Space Transform (CST IN on Node 01 + CST OUT on Node 11) and all 12 Node Labels!
        """
        tmpl_info = resolve_template_info(template_label)
        cam_canon = resolve_camera_label(camera_label)
        cam_slug = sanitize_filename(cam_canon, 32)
        fname = f"CutFlow_{tmpl_info['id']}__{cam_slug}.drx"

        for target_dir in (MASTER_TEMPLATES_DIR, TEMP_DIR, tempfile.gettempdir()):
            try:
                out_path = os.path.join(target_dir, fname)
                build_cutflow_12node_drx(
                    out_path,
                    template_label=template_label,
                    camera_label=cam_canon,
                    state=state,
                )
                if os.path.isfile(out_path):
                    return out_path
            except Exception:
                continue
        return os.path.join(MASTER_TEMPLATES_DIR, tmpl_info["file"])

    @staticmethod
    def apply_node_labels(clip):
        """
        Apply all 12 Node Labels via Graph.SetNodeLabel when supported (Resolve 21.1.2+),
        complementing the F6 protobuf node labels embedded inside the .drx for Resolve 21.0.x.
        """
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph or not hasattr(graph, "SetNodeLabel"):
            return False
        num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else TOTAL_PIPELINE_NODES
        applied = False
        for idx, lbl in NODE_LABELS.items():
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
        auto_sync_album=True,
        sync_target_mode="photo_album",
        album_name="",
        apply_template_fx_defaults=True,
    ):
        """
        1-Click 12-Node Setup:
        - Builds and applies native 12-node .drx with real ResolveFX CST IN (Node 01),
          CST OUT (Node 11), NR (Node 02), Halation (Node 07), Glow (Node 08), and all 12 Node Labels!
        - Preserves and re-applies the user's current sliders & LUT non-destructively!
        """
        ctx = self.inspect_media_context()
        project = ctx["project"]
        clip = ctx["clip"]

        if not project:
            return False, "ERROR", "Tidak ada project DaVinci Resolve yang aktif."

        if clip is None and auto_sync_album:
            if ctx["selected_photo_items"] or ctx["album_photo_items"] or ctx["selected_mp_items"] or ctx["folder_video_items"]:
                ok_s, _, synced_clip = self.sync_media_target(
                    sync_target_mode,
                    custom_name=album_name,
                    switch_page=True,
                )
                if ok_s and synced_clip:
                    _, _, clip = self.get_project_timeline_clip()

        if not clip:
            return (
                False,
                "ERROR",
                "Belum ada foto/klip aktif. Buat/buka Photo Album atau Timeline terlebih dahulu.",
            )

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            try:
                self.resolve.OpenPage("color")
                graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
            except Exception:
                graph = None
        if not graph:
            return False, "ERROR", "NodeGraph belum terbaca. Buka foto/klip di Color Page."

        tmpl_canon = resolve_template_label(template_label)
        cam_canon = resolve_camera_label(camera_label)
        tmpl_info = resolve_template_info(tmpl_canon)

        state["template_id"] = tmpl_info["id"]
        state["camera_profile"] = cam_canon
        if apply_template_fx_defaults:
            for k, val in tmpl_info["fx_defaults"].items():
                state[k] = val

        drx_path = self.build_dynamic_drx_for_profile(tmpl_canon, cam_canon, state=state)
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
                f"Gagal menerapkan struktur 12-Node ({os.path.basename(drx_path)}) ke klip aktif.",
            )

        state["cst_ofx_ready"] = True
        self.apply_node_labels(clip)
        self.apply_all_unlocked_nodes(
            clip,
            state,
            template_label=tmpl_canon,
            camera_label=cam_canon,
            project=project,
        )
        self.save_clip_state(clip, state)

        clip_title = "Klip"
        try:
            clip_title = clip.GetName() or "Klip"
        except Exception:
            pass

        return (
            True,
            "SUCCESS",
            f"12-Node berlabel + CST ({cam_canon} -> {tmpl_canon}) aktif pada '{clip_title}'.",
        )

    # --------------------------------------------------------------------------
    # Complete 12-Node Drivers (N01 .. N12)
    # --------------------------------------------------------------------------
    @staticmethod
    def _node_has_ofx_or_dctl(graph, node_idx):
        if not graph or not hasattr(graph, "GetToolsInNode"):
            return False
        try:
            tools = graph.GetToolsInNode(node_idx) or []
            for t in tools:
                tl = str(t).lower()
                if any(k in tl for k in ("transform", "cst", "dctl", "halation", "glow", "noise", "ofx", "resolvefx")):
                    return True
        except Exception:
            pass
        return False

    @classmethod
    def _graph_has_cutflow_cst_nodes(cls, graph):
        if not graph:
            return False
        try:
            num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
            if num < TOTAL_PIPELINE_NODES:
                return False
            if cls._node_has_ofx_or_dctl(graph, NODE_CST_IN) and cls._node_has_ofx_or_dctl(graph, NODE_CST_OUT):
                return True
            if hasattr(graph, "GetNodeLabel"):
                lbl1 = str(graph.GetNodeLabel(NODE_CST_IN) or "").strip().upper()
                lbl11 = str(graph.GetNodeLabel(NODE_CST_OUT) or "").strip().upper()
                if "CST" in lbl1 and "CST" in lbl11:
                    return True
        except Exception:
            pass
        return False

    def _set_graph_lut(self, clip, node_idx, lut_path_or_rel):
        if not clip or not hasattr(clip, "GetNodeGraph"):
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

    def read_node_lut(self, clip, node_idx=NODE_LUT):
        if not clip:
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
        """
        Ensure Node 01 (CST IN) and Node 11 (CST OUT) are active.
        When real ResolveFX Color Space Transform is installed via CutFlow's native .drx
        (`cst_ofx_ready=True`), never attach a `.cube` LUT on Node 01/11 (prevents double CST!).
        """
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < NODE_CST_OUT:
            return

        has_native_ofx_cst = (
            bool(state and state.get("cst_ofx_ready"))
            or self._graph_has_cutflow_cst_nodes(graph)
        )
        if has_native_ofx_cst:
            for idx in (NODE_CST_IN, NODE_CST_OUT):
                try:
                    graph.SetNodeEnabled(idx, True)
                except Exception:
                    pass
                if self.read_node_lut(clip, idx):
                    self._set_graph_lut(clip, idx, "")
            return

        # Fallback only for legacy non-DRX manual node graphs lacking OFX CST
        self.ensure_system_luts_ready(project)
        cam_cfg = resolve_camera_info(camera_label)
        tmpl_cfg = resolve_template_info(template_label)

        in_lut_name = cam_cfg.get("in_lut", "")
        out_lut_name = tmpl_cfg.get("out_lut", "CST_Out_DWG_to_Rec709.cube")

        if not self._node_has_ofx_or_dctl(graph, NODE_CST_IN):
            if in_lut_name:
                in_abs = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, in_lut_name)
                self._set_graph_lut(clip, NODE_CST_IN, in_abs)
                graph.SetNodeEnabled(NODE_CST_IN, True)
            else:
                self._set_graph_lut(clip, NODE_CST_IN, "")

        if not self._node_has_ofx_or_dctl(graph, NODE_CST_OUT):
            if in_lut_name and out_lut_name:
                out_abs = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, out_lut_name)
                self._set_graph_lut(clip, NODE_CST_OUT, out_abs)
                graph.SetNodeEnabled(NODE_CST_OUT, True)
            elif not in_lut_name:
                self._set_graph_lut(clip, NODE_CST_OUT, "")

    def apply_node03_wb(self, clip, state):
        if not clip or state.get("lock_wb") or not hasattr(clip, "SetCDL"):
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
            "NodeIndex": str(NODE_WB),
            "Slope": f"{r_s:.5f} {g_s:.5f} {b_s:.5f}",
            "Offset": "0.00000 0.00000 0.00000",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": "1.00000",
        }))

    def apply_node04_exposure(self, clip, state):
        if not clip or state.get("lock_exp") or not hasattr(clip, "SetCDL"):
            return False
        ev = float(state.get("exposure", 0.0))
        off = float(state.get("offset", 0.0))
        gain = max(0.02, math.pow(2.0, ev * 0.38))

        return bool(clip.SetCDL({
            "NodeIndex": str(NODE_EXPOSURE),
            "Slope": f"{gain:.5f} {gain:.5f} {gain:.5f}",
            "Offset": f"{off:.5f} {off:.5f} {off:.5f}",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": "1.00000",
        }))

    def apply_node05_contrast(self, clip, state):
        if not clip or state.get("lock_con") or not hasattr(clip, "SetCDL"):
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
            "NodeIndex": str(NODE_CONTRAST),
            "Slope": f"{slope:.5f} {slope:.5f} {slope:.5f}",
            "Offset": f"{offset:.5f} {offset:.5f} {offset:.5f}",
            "Power": f"{pwr:.5f} {pwr:.5f} {pwr:.5f}",
            "Saturation": "1.00000",
        }))

    def apply_node06_saturation(self, clip, state):
        if not clip or state.get("lock_sat") or not hasattr(clip, "SetCDL"):
            return False
        sat_ui = max(0.0, min(100.0, float(state.get("saturation", 50.00))))
        cdl_sat = sat_ui / 50.0

        return bool(clip.SetCDL({
            "NodeIndex": str(NODE_SATURATION),
            "Slope": "1.00000 1.00000 1.00000",
            "Offset": "0.00000 0.00000 0.00000",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": f"{cdl_sat:.5f}",
        }))

    def apply_node07_08_postfx_fallbacks(self, clip, state=None, project=None):
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        if (state and state.get("cst_ofx_ready")) or self._graph_has_cutflow_cst_nodes(graph):
            return

        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        self.ensure_system_luts_ready(project)

        if num_nodes >= NODE_HALATION and not self._node_has_ofx_or_dctl(graph, NODE_HALATION):
            hal_lut = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, "FX_07_Halation_WarmShoulder.cube")
            if os.path.exists(hal_lut) and not self.read_node_lut(clip, NODE_HALATION):
                self._set_graph_lut(clip, NODE_HALATION, hal_lut)

        if num_nodes >= NODE_GLOW and not self._node_has_ofx_or_dctl(graph, NODE_GLOW):
            glow_lut = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, "FX_08_SoftGlow_HighlightLift.cube")
            if os.path.exists(glow_lut) and not self.read_node_lut(clip, NODE_GLOW):
                self._set_graph_lut(clip, NODE_GLOW, glow_lut)

    def apply_node09_hsl(self, clip, state, project=None):
        if not clip or state.get("lock_hsl") or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < NODE_HSL:
            return False

        if is_hsl_neutral(state):
            self._set_graph_lut(clip, NODE_HSL, "")
            return True

        uid = sanitize_filename(self.get_clip_uid(clip), 24)
        dyn_dir = self._writable_dynamic_lut_dir()
        out_cube = os.path.join(dyn_dir, f"N09_HSL_{uid}.cube")
        bake_node09_hsl_lut(out_cube, state, size=17)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        graph.SetNodeEnabled(NODE_HSL, bool(state.get("hsl_on", True)))
        return self._set_graph_lut(clip, NODE_HSL, out_cube)

    def apply_node10_tone_live_cdl(self, clip, state):
        if not clip or state.get("lock_tone") or not hasattr(clip, "SetCDL"):
            return False
        if self.read_node_lut(clip, NODE_TONE):
            self._set_graph_lut(clip, NODE_TONE, "")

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
            "NodeIndex": str(NODE_TONE),
            "Slope": f"{slope:.5f} {slope:.5f} {slope:.5f}",
            "Offset": f"{offset:.5f} {offset:.5f} {offset:.5f}",
            "Power": f"{power:.5f} {power:.5f} {power:.5f}",
            "Saturation": f"{sat:.5f}",
        }))

    def bake_and_apply_node10_precision_lut(self, clip, state, project=None):
        if not clip or state.get("lock_tone") or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < NODE_TONE:
            return False

        if hasattr(clip, "SetCDL"):
            clip.SetCDL({
                "NodeIndex": str(NODE_TONE),
                "Slope": "1.00000 1.00000 1.00000",
                "Offset": "0.00000 0.00000 0.00000",
                "Power": "1.00000 1.00000 1.00000",
                "Saturation": "1.00000",
            })

        if is_tone_neutral(state):
            self._set_graph_lut(clip, NODE_TONE, "")
            return True

        uid = sanitize_filename(self.get_clip_uid(clip), 24)
        dyn_dir = self._writable_dynamic_lut_dir()
        out_cube = os.path.join(dyn_dir, f"N10_Tone_{uid}.cube")
        bake_node10_tone_lut(out_cube, state, size=17)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        graph.SetNodeEnabled(NODE_TONE, bool(state.get("tone_on", True)))
        return self._set_graph_lut(clip, NODE_TONE, out_cube)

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

    def apply_node_toggles(self, clip, state):
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 12
        toggle_map = {
            NODE_CST_IN: True,
            NODE_NR: bool(state.get("nr_on", False)),
            NODE_WB: True,
            NODE_EXPOSURE: True,
            NODE_CONTRAST: True,
            NODE_SATURATION: True,
            NODE_HALATION: bool(state.get("halation_on", False)),
            NODE_GLOW: bool(state.get("glow_on", False)),
            NODE_HSL: bool(state.get("hsl_on", True)),
            NODE_TONE: bool(state.get("tone_on", True)),
            NODE_CST_OUT: True,
            NODE_LUT: bool(state.get("lut_on", True)),
        }
        for idx, enabled in toggle_map.items():
            if idx <= num_nodes:
                try:
                    graph.SetNodeEnabled(idx, enabled)
                except Exception:
                    pass

    def set_before_after_bypass(self, clip, state, bypass_grade=False):
        """
        Pocket Grade-style Before / After live toggle:
        - `bypass_grade=True` (BEFORE): Disables grading nodes N02..N10 & N12 while keeping
          N01 (CST IN) and N11 (CST OUT) active so LOG/Camera footage stays properly normalized!
        - `bypass_grade=False` (AFTER): Restores all grading nodes according to `state`.
        """
        if not clip or not hasattr(clip, "GetNodeGraph"):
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

        if num_nodes >= NODE_CST_OUT:
            for idx in range(1, num_nodes + 1):
                keep_on = idx in (NODE_CST_IN, NODE_CST_OUT)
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

    def apply_node12_lut(self, clip, lut_path_or_rel, state=None, project=None):
        if not clip:
            return False
        if state and state.get("lock_lut"):
            return False

        ok = self._set_graph_lut(clip, NODE_LUT, lut_path_or_rel)
        if not ok and project:
            try:
                project.RefreshLUTList()
                self._lut_list_refreshed = True
            except Exception:
                pass
            ok = self._set_graph_lut(clip, NODE_LUT, lut_path_or_rel)

        if ok and state is not None:
            if lut_path_or_rel:
                norm_root = os.path.normcase(os.path.abspath(RESOLVE_LUT_ROOT))
                norm_in = os.path.normcase(os.path.abspath(lut_path_or_rel))
                if os.path.isabs(lut_path_or_rel) and norm_in.startswith(norm_root + os.sep):
                    state["lut_rel_path"] = os.path.relpath(lut_path_or_rel, RESOLVE_LUT_ROOT).replace("\\", "/")
                else:
                    state["lut_rel_path"] = lut_path_or_rel
            else:
                state["lut_rel_path"] = ""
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
        if not state.get("lock_lut"):
            if state.get("lut_rel_path"):
                self.apply_node12_lut(clip, state["lut_rel_path"], state, project=project)

    def inspect_12node_diagnostics(self, clip):
        if not clip:
            return ["(Belum ada foto/klip aktif untuk dicek)"]
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            return ["(NodeGraph tidak tersedia - buka Color Page)"]
        num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        lines = [f"Jumlah Node Aktif: {num} / {TOTAL_PIPELINE_NODES}"]
        for idx in range(1, min(num, TOTAL_PIPELINE_NODES) + 1):
            live_lbl = ""
            if hasattr(graph, "GetNodeLabel"):
                try:
                    live_lbl = str(graph.GetNodeLabel(idx) or "").strip()
                except Exception:
                    live_lbl = ""
            role = live_lbl or NODE_LABELS.get(idx, f"Node {idx}")
            hint = NODE_PARAM_HINTS.get(idx, "")
            lut = self.read_node_lut(clip, idx)
            lut_note = f" | LUT: {os.path.basename(lut)}" if lut else ""
            lines.append(f"#{idx:02d} [{role}] -> {hint}{lut_note}")
        if num < TOTAL_PIPELINE_NODES:
            lines.append(f"! Klik 'Pasang 12-Node + CST' di Tab 1 untuk melengkapi {TOTAL_PIPELINE_NODES} Node.")
        return lines

    # --------------------------------------------------------------------------
    # True Clean Base Still Capture & CutFlow_xxxxxx.cube Permanent LUT Save
    # --------------------------------------------------------------------------
    def export_clean_source_still(self, project, clip, out_png_path):
        """
        Captures the TRUE ungraded camera-normalized base image by temporarily bypassing
        grading nodes N02..N10 and N12 (leaving ONLY N01 CST IN and N11 CST OUT active!).
        """
        if not project or not clip:
            return False
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        state = self.load_clip_state(clip)

        restore_states = {
            NODE_NR: bool(state.get("nr_on", False)),
            NODE_WB: True,
            NODE_EXPOSURE: True,
            NODE_CONTRAST: True,
            NODE_SATURATION: True,
            NODE_HALATION: bool(state.get("halation_on", False)),
            NODE_GLOW: bool(state.get("glow_on", False)),
            NODE_HSL: bool(state.get("hsl_on", True)),
            NODE_TONE: bool(state.get("tone_on", True)),
            NODE_LUT: bool(state.get("lut_on", True)),
        }

        num = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
        if graph and num > 0:
            if num >= NODE_CST_OUT:
                for idx in range(1, num + 1):
                    if idx in (NODE_CST_IN, NODE_CST_OUT):
                        continue
                    try:
                        graph.SetNodeEnabled(idx, False)
                    except Exception:
                        pass
            else:
                for idx in range(1, num + 1):
                    try:
                        graph.SetNodeEnabled(idx, False)
                    except Exception:
                        pass

        if os.path.exists(out_png_path):
            try:
                os.remove(out_png_path)
            except OSError:
                pass

        try:
            project.ExportCurrentFrameAsStill(out_png_path)
        finally:
            if graph and num > 0:
                if num >= NODE_CST_OUT:
                    for idx, was_on in restore_states.items():
                        if idx <= num:
                            try:
                                graph.SetNodeEnabled(idx, was_on)
                            except Exception:
                                pass
                else:
                    for idx in range(1, num + 1):
                        try:
                            graph.SetNodeEnabled(idx, True)
                        except Exception:
                            pass

        return os.path.exists(out_png_path)

    def save_permanent_lut(self, project, src_cube_path, custom_name):
        """
        Save a .cube LUT permanently using the standardized `CutFlow_xxxxxx.cube` template,
        updating its `TITLE "CutFlow_xxxxxx"` header and refreshing Resolve + LutCatalog!
        """
        if not src_cube_path or not os.path.exists(src_cube_path):
            return False, "Pasang LUT atau jalankan Copy Warna Referensi terlebih dahulu."

        cutflow_fname = format_cutflow_lut_filename(custom_name or "Custom")
        cutflow_stem = os.path.splitext(cutflow_fname)[0]

        try:
            with open(src_cube_path, "r", encoding="utf-8", errors="ignore") as f:
                raw_lines = f.readlines()
        except Exception as exc:
            return False, f"Gagal membaca file LUT sumber: {exc}"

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

        return True, f"LUT tersimpan sebagai '{cutflow_fname}' ({target_dir})."

    # --------------------------------------------------------------------------
    # Global 60fps Performance Mode & Selective Sync (Timeline + Photo Album!)
    # --------------------------------------------------------------------------
    def set_global_performance_mode(self, container, enable_heavy_fx):
        if not container:
            return 0
        items = self._iter_container_gradeable_items(container, scope="All")
        touched = 0
        for c in items:
            if not hasattr(c, "GetNodeGraph"):
                continue
            graph = c.GetNodeGraph()
            if not graph:
                continue
            num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 12
            if not enable_heavy_fx:
                for n_idx in HEAVY_FX_NODES:
                    if n_idx <= num:
                        try:
                            graph.SetNodeEnabled(n_idx, False)
                        except Exception:
                            pass
            else:
                st = self.load_clip_state(c)
                for n_idx, key, fallback in (
                    (NODE_NR, "nr_on", False),
                    (NODE_HALATION, "halation_on", False),
                    (NODE_GLOW, "glow_on", False),
                ):
                    if n_idx <= num:
                        try:
                            graph.SetNodeEnabled(n_idx, bool(st.get(key, fallback)))
                        except Exception:
                            pass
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
        scope="All",
        sync_master=False,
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

        src_uid = self.get_clip_uid(source_clip)
        src_cam = self.detect_clip_camera_hint(source_clip)
        drx_path = self.build_dynamic_drx_for_profile(template_label, camera_label, state=source_state)

        targets = self._iter_container_gradeable_items(
            container, scope=scope, src_uid=src_uid, src_cam=src_cam
        )

        synced_count = 0
        for dst in targets:
            dst_state = self.load_clip_state(dst)
            graph = dst.GetNodeGraph() if hasattr(dst, "GetNodeGraph") else None
            if sync_master and graph and os.path.isfile(drx_path):
                num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
                if num < TOTAL_PIPELINE_NODES or not dst_state.get("cst_ofx_ready"):
                    if hasattr(graph, "ApplyGradeFromDRX") and graph.ApplyGradeFromDRX(drx_path, 0):
                        dst_state["cst_ofx_ready"] = True
                        dst_state["template_id"] = source_state.get("template_id", "full_postprod")
                        dst_state["camera_profile"] = source_state.get("camera_profile", camera_label)
                        self.apply_node_labels(dst)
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
                for k in ("nr_on", "halation_on", "glow_on", "hsl_on", "tone_on", "lut_on"):
                    dst_state[k] = source_state[k]
                self.apply_node_toggles(dst, dst_state)
            if sync_lut and source_state.get("lut_rel_path") and not dst_state.get("lock_lut"):
                dst_state["lut_category"] = source_state.get("lut_category", "")
                dst_state["lut_rel_path"] = source_state["lut_rel_path"]
                self.apply_node12_lut(dst, dst_state["lut_rel_path"], dst_state, project=project)

            self.save_clip_state(dst, dst_state)
            synced_count += 1

        return synced_count
