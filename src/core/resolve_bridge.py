# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.2.0 - DaVinci Resolve 21 Studio API Bridge
Upgrades in v1.2.0:
- Dual Sync Engine with explicit user choice: Photo Album (native Resolve 21 PhotoAlbum API +
  Photo Bin + 1-Frame Still Strip), Video Timeline, or Both
- True Clean Base Frame Capture (bypasses N02..N10 & N12, keeping only N01/N11 CST active)
  so Copy Preset never double-applies previous grades
- Full 12-Node Parameter Application (N01 CST_IN .. N12 CREATIVE_LUT) + Auto 5-Template .drx Builder
- Active Clip UID Change Guard (prevents cross-clip state overwrite)
"""

import os
import re
import glob
import json
import math
import shutil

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
    make_default_clip_state,
    make_default_hsl_dict,
    resolve_template_info,
    resolve_camera_info,
)
from ..color_engine.system_luts import (
    build_all_system_luts,
    is_tone_neutral,
    bake_node10_tone_lut,
    is_hsl_neutral,
    bake_node09_hsl_lut,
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

    ALBUM_PREFIX = "CutFlow Album - "
    TIMELINE_PREFIX = "CutFlow Timeline - "

    def __init__(self, resolve_obj, lut_catalog=None):
        self.resolve = resolve_obj
        self.lut_catalog = lut_catalog
        self._lut_list_refreshed = False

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
    def is_still_photo_mp_item(mp_item):
        if not mp_item:
            return False
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).lower()
            fpath = str(props.get("File Path", "") or mp_item.GetName() or "").lower()
            if "still" in ctype or "image" in ctype or "photo" in ctype:
                return True
            if any(fpath.endswith(ext) for ext in STILL_PHOTO_EXTENSIONS):
                return True
            frames = str(props.get("Frames", "")).strip()
            if frames == "1" and "audio" not in ctype and "timeline" not in ctype and "album" not in ctype:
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
            if "video" in ctype:
                return True
            if any(fpath.endswith(ext) for ext in VIDEO_MEDIA_EXTENSIONS):
                return True
        except Exception:
            pass
        return False

    @staticmethod
    def _is_container_mp_item(mp_item):
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).lower()
            return ("timeline" in ctype) or ("album" in ctype)
        except Exception:
            return False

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
        for fn_name in ("GetCurrentPhotoAlbum",):
            if hasattr(project, fn_name):
                try:
                    alb = getattr(project, fn_name)()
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

    def get_project_timeline_clip(self):
        """
        Returns (project, active_container, active_clip_or_photo_item).
        Supports both Video Timelines / Still Album Strips AND Resolve 21.1+ native PhotoAlbums!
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

        # 1. If on Photo Page and a native Resolve 21 PhotoAlbum is active, inspect it first
        native_album = self._get_current_native_photo_album(project)
        if page == "photo" and native_album:
            p_item = self._get_active_item_from_native_album(native_album)
            if p_item and hasattr(p_item, "GetNodeGraph"):
                return project, native_album, p_item

        # 2. Standard Timeline / Still Album Strip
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
        if clip is not None:
            return project, timeline, clip

        # 3. Fallback to native PhotoAlbum even on non-photo page if no timeline clip active
        if native_album:
            p_item = self._get_active_item_from_native_album(native_album)
            if p_item:
                return project, native_album, p_item

        return project, timeline, None

    def inspect_media_context(self):
        """
        Inspects active Timeline, Native Photo Album, and Media Pool folder/selection.
        """
        ctx = {
            "page": None,
            "mode": "NO_MEDIA",  # TIMELINE | PHOTO_ALBUM_SYNCED | PHOTO_ALBUM_PENDING | NO_MEDIA
            "project": None,
            "timeline": None,
            "photo_album": None,
            "has_native_album_api": False,
            "clip": None,
            "clip_name": "Belum ada klip / foto aktif",
            "clip_uid": "no_clip",
            "node_count": 0,
            "album_folder_name": "",
            "album_photo_items": [],
            "folder_video_items": [],
            "album_all_gradeable": [],
            "selected_mp_items": [],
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
        ctx["clip"] = clip

        mp = project.GetMediaPool()
        ctx["has_native_album_api"] = self._has_native_photo_album_api(project, mp)

        folder = mp.GetCurrentFolder() if mp else None
        if folder:
            try:
                raw_folder_name = folder.GetName() or "Master"
                if raw_folder_name.startswith(self.ALBUM_PREFIX):
                    raw_folder_name = raw_folder_name[len(self.ALBUM_PREFIX):].strip() or "PhotoAlbum"
                ctx["album_folder_name"] = raw_folder_name
                raw_items = folder.GetClipList() or []
            except Exception:
                raw_items = []
            photos = [it for it in raw_items if self.is_still_photo_mp_item(it)]
            videos = [it for it in raw_items if self.is_video_mp_item(it)]
            gradeable = [it for it in raw_items if not self._is_container_mp_item(it)]
            ctx["album_photo_items"] = photos
            ctx["folder_video_items"] = videos
            ctx["album_all_gradeable"] = gradeable

        if mp and hasattr(mp, "GetSelectedClips"):
            try:
                sel_mp = [it for it in (mp.GetSelectedClips() or []) if not self._is_container_mp_item(it)]
                ctx["selected_mp_items"] = sel_mp
            except Exception:
                pass

        if clip:
            try:
                ctx["clip_name"] = clip.GetName() or "Active Item"
            except Exception:
                ctx["clip_name"] = "Active Item"
            ctx["clip_uid"] = self.get_clip_uid(clip)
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

        is_native_alb = (ctx["photo_album"] is not None) and (container == ctx["photo_album"])
        is_album_container = is_native_alb or container_name.startswith(self.ALBUM_PREFIX)
        has_photos_in_bin = len(ctx["album_photo_items"]) > 0
        on_photo_or_media = ctx["page"] in ("photo", "media")

        if has_photos_in_bin:
            album_name = f"{self.ALBUM_PREFIX}{ctx['album_folder_name']}"
            existing_media_ids = set()
            nat_alb = ctx["photo_album"] if is_native_alb else self._find_native_photo_album_by_name(project, album_name)
            if nat_alb:
                existing_media_ids.update(self._get_container_media_ids(nat_alb))
            target_tl = ctx["timeline"] if container_name.startswith(self.ALBUM_PREFIX) else self._find_timeline_by_name(project, album_name)
            if target_tl:
                existing_media_ids.update(self._get_timeline_media_ids(target_tl))
            missing = [
                p for p in ctx["album_photo_items"]
                if self._get_mp_media_id(p) not in existing_media_ids
            ]
            ctx["pending_new_photos"] = len(missing)

        if clip and is_album_container:
            ctx["mode"] = "PHOTO_ALBUM_PENDING" if ctx["pending_new_photos"] > 0 else "PHOTO_ALBUM_SYNCED"
        elif on_photo_or_media and (has_photos_in_bin or len(ctx["selected_mp_items"]) > 0):
            ctx["mode"] = "PHOTO_ALBUM_PENDING"
        elif clip is None and (has_photos_in_bin or len(ctx["selected_mp_items"]) > 0):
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
        if not project:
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

    def _find_or_create_photo_bin(self, mp, parent_folder, bin_name):
        """Ensure a dedicated Photo Album Bin exists in Media Pool so Photo Page displays it cleanly."""
        if not mp or not parent_folder:
            return None
        try:
            cur_name = parent_folder.GetName() or ""
            if cur_name == bin_name:
                return parent_folder
            for sub in (parent_folder.GetSubFolderList() or []):
                if (sub.GetName() or "") == bin_name:
                    return sub
            root = mp.GetRootFolder()
            if root:
                for sub in (root.GetSubFolderList() or []):
                    if (sub.GetName() or "") == bin_name:
                        return sub
                return mp.AddSubFolder(root, bin_name)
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
        else:
            for c in self._get_native_album_items(container):
                if src_uid and self.get_clip_uid(c) == src_uid:
                    continue
                if scope == "Same Camera Metadata":
                    if not src_cam or self.detect_clip_camera_hint(c) != src_cam:
                        continue
                elif scope == "Flagged Clips Only":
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
    # Dual Sync Engine: Photo Album vs Video Timeline vs Both (Solves Bug #1!)
    # --------------------------------------------------------------------------
    def _try_create_or_update_native_photo_album(self, project, mp, album_name, photo_items):
        """
        Try creating or updating a native Resolve 21.1+ PhotoAlbum object if the running Resolve build exposes it.
        Returns (native_album_or_None, added_count, created_new).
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

    def _append_1frame_stills_to_strip(self, mp, photo_items):
        """
        Appends still photos as 1-frame discrete items (instead of Resolve's default 5-second video duration!)
        so Left/Right arrow navigation steps photo-by-photo like a true Photo Album filmstrip.
        """
        clip_infos = [
            {"mediaPoolItem": it, "startFrame": 0, "endFrame": 0}
            for it in photo_items
        ]
        try:
            res = mp.AppendToTimeline(clip_infos)
            if res:
                return True
        except Exception:
            pass
        try:
            return bool(mp.AppendToTimeline(photo_items))
        except Exception:
            return False

    def _sync_photo_album_target(self, ctx, switch_page=True):
        project = ctx["project"]
        mp = project.GetMediaPool() if project else None
        if not project or not mp:
            return False, "Project atau Media Pool DaVinci Resolve tidak ditemukan.", None

        sel_photos = [it for it in ctx["selected_mp_items"] if self.is_still_photo_mp_item(it)]
        photo_candidates = ctx["album_photo_items"] or sel_photos
        if not photo_candidates:
            # If user selected non-container clips explicitly, allow them if no pure stills detected
            if ctx["selected_mp_items"]:
                photo_candidates = ctx["selected_mp_items"]
            else:
                return (
                    False,
                    "Tidak ada foto (JPG/PNG/RAW/HEIC/TIF) di folder Media Pool aktif. Impor foto terlebih dahulu atau pilih mode 'Video Timeline'.",
                    None,
                )

        folder_name = ctx["album_folder_name"] or "PhotoAlbum"
        album_name = f"{self.ALBUM_PREFIX}{folder_name}"

        # 1. Try native Resolve 21.1+ PhotoAlbum API first
        cur_folder = mp.GetCurrentFolder()
        native_alb, nat_added, nat_created = self._try_create_or_update_native_photo_album(
            project, mp, album_name, photo_candidates
        )

        # 2. Ensure dedicated Photo Album Bin exists in Media Pool (visible on Resolve 21 Photo Page)
        photo_bin = self._find_or_create_photo_bin(mp, cur_folder, album_name)
        if cur_folder and photo_bin and photo_bin != cur_folder:
            # Restore user's current folder selection after ensuring album bin exists
            try:
                mp.SetCurrentFolder(cur_folder)
            except Exception:
                pass

        # 3. Also maintain 1-frame-per-photo Still Grading Strip so 12-Node Graph & ExportCurrentFrameAsStill
        #    work deterministically across both Resolve 21.0 Beta and Resolve 21.1+
        album_strip = self._find_timeline_by_name(project, album_name)
        strip_created = False
        strip_added = 0

        if album_strip is None:
            album_strip = mp.CreateEmptyTimeline(album_name)
            if album_strip:
                project.SetCurrentTimeline(album_strip)
                if self._append_1frame_stills_to_strip(mp, photo_candidates):
                    strip_created = True
                    strip_added = len(photo_candidates)
            if album_strip is None:
                album_strip = mp.CreateTimelineFromClips(album_name, photo_candidates)
                if album_strip:
                    strip_created = True
                    strip_added = len(photo_candidates)
        else:
            project.SetCurrentTimeline(album_strip)
            existing_ids = self._get_timeline_media_ids(album_strip)
            new_stills = [it for it in photo_candidates if self._get_mp_media_id(it) not in existing_ids]
            if new_stills:
                if self._append_1frame_stills_to_strip(mp, new_stills):
                    strip_added = len(new_stills)

        if album_strip:
            project.SetCurrentTimeline(album_strip)
            if ctx["selected_mp_items"]:
                sel_mid = self._get_mp_media_id(ctx["selected_mp_items"][0])
                self._jump_timeline_to_media_id(project, album_strip, sel_mid)

        if native_alb is None and album_strip is None:
            return False, "Gagal membuat Photo Album di project ini.", None

        # Page navigation: if native PhotoAlbum exists, open Photo Page; otherwise if on media/cut/edit, open Photo or Color appropriately
        if switch_page:
            target_page = "photo" if native_alb is not None else ("color" if ctx["page"] not in ("photo", "color") else ctx["page"])
            try:
                if ctx["page"] != target_page:
                    self.resolve.OpenPage(target_page)
            except Exception:
                pass

        _, _, active_clip = self.get_project_timeline_clip()
        total_photos = len(photo_candidates)
        added = max(nat_added, strip_added)
        kind_label = "Native Photo Album" if native_alb is not None else "Photo Album (1-Frame Still Strip)"

        if nat_created or strip_created:
            msg = f"{kind_label} '{album_name}' dibuat ({total_photos} foto, output sRGB siap)."
        elif added > 0:
            msg = f"{kind_label} diperbarui: +{added} foto baru (total {total_photos} foto)."
        else:
            msg = f"{kind_label} '{album_name}' tersinkron ({total_photos} foto siap)."

        return True, msg, active_clip

    def _sync_video_timeline_target(self, ctx, switch_page=True):
        project = ctx["project"]
        mp = project.GetMediaPool() if project else None
        if not project or not mp:
            return False, "Project atau Media Pool DaVinci Resolve tidak ditemukan.", None

        # Prefer selected clips, then video items, then all gradeable clips in folder
        candidates = ctx["selected_mp_items"] or ctx["folder_video_items"] or ctx["album_all_gradeable"]
        if not candidates:
            # If a timeline is already open with clips, just sync to current timeline clip
            if ctx["timeline"] and ctx["clip"]:
                if switch_page and ctx["page"] != "color":
                    try:
                        self.resolve.OpenPage("color")
                    except Exception:
                        pass
                return True, f"Timeline '{ctx['timeline'].GetName()}' aktif pada klip '{ctx['clip_name']}'.", ctx["clip"]
            return False, "Tidak ada klip media di folder Media Pool saat ini untuk dibuatkan Video Timeline.", None

        folder_name = ctx["album_folder_name"] or "Main"
        tl_name = f"{self.TIMELINE_PREFIX}{folder_name}"
        tl = self._find_timeline_by_name(project, tl_name)

        created_new = False
        added_count = 0

        if tl is None:
            tl = mp.CreateTimelineFromClips(tl_name, candidates)
            if tl is None:
                tl = mp.CreateEmptyTimeline(tl_name)
                if tl:
                    project.SetCurrentTimeline(tl)
                    mp.AppendToTimeline(candidates)
            if tl is None:
                return False, "Gagal membuat Video Timeline dari klip Media Pool.", None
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
            msg = f"Video Timeline '{tl_name}' dibuat ({added_count} klip)."
        elif added_count > 0:
            msg = f"Video Timeline diperbarui: +{added_count} klip baru (total {total_clips} klip)."
        else:
            msg = f"Video Timeline '{tl_name}' tersinkron ({total_clips} klip)."

        return True, msg, active_clip

    def sync_media_target(self, target_mode="photo_album", switch_page=True):
        """
        Explicit Dual Sync Dispatcher:
        - 'photo_album'    : Generates/updates Photo Album (native PhotoAlbum + 1-Frame Still Strip)
        - 'video_timeline' : Generates/updates Video Timeline (standard clip durations)
        - 'both'           : Generates/updates both Photo Album (stills) and Video Timeline (clips)
        """
        ctx = self.inspect_media_context()
        if not ctx["project"]:
            return False, "Tidak ada project DaVinci Resolve yang terbuka.", None

        mode = str(target_mode or "photo_album").lower()
        if mode == "video_timeline":
            return self._sync_video_timeline_target(ctx, switch_page=switch_page)
        if mode == "both":
            ok_a, msg_a, clip_a = self._sync_photo_album_target(ctx, switch_page=False)
            ctx2 = self.inspect_media_context()
            ok_t, msg_t, clip_t = self._sync_video_timeline_target(ctx2, switch_page=switch_page)
            if ok_a and ok_t:
                return True, f"Album & Timeline siap: {msg_a} | {msg_t}", (clip_t or clip_a)
            if ok_a:
                return True, msg_a, clip_a
            return ok_t, msg_t, clip_t
        return self._sync_photo_album_target(ctx, switch_page=switch_page)

    def sync_active_photo_album(self, switch_to_color_page=True):
        """Backward-compatible alias calling sync_media_target('photo_album')."""
        return self.sync_media_target("photo_album", switch_page=switch_to_color_page)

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
    # Clip Identifiers & Metadata Camera Hint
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

        live_lut = self.read_node_lut(clip, NODE_LUT)
        if live_lut:
            state["lut_rel_path"] = live_lut
            if self.lut_catalog:
                matched = self.lut_catalog.find_by_resolve_lut_value(live_lut)
                if matched:
                    state["lut_category"] = matched["category"]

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
    # Automatic 5-Template Master .drx Capture & Base 12-Node Application
    # --------------------------------------------------------------------------
    def get_available_drx_templates(self):
        if not os.path.isdir(MASTER_TEMPLATES_DIR):
            return []
        return sorted(f for f in os.listdir(MASTER_TEMPLATES_DIR) if f.lower().endswith(".drx"))

    def resolve_drx_path(self, template_label, camera_label):
        cam_info = resolve_camera_info(camera_label)
        cam_override = cam_info.get("drx_override", "")
        if cam_override:
            cam_path = os.path.join(MASTER_TEMPLATES_DIR, cam_override)
            if os.path.exists(cam_path):
                return cam_path

        tmpl_info = resolve_template_info(template_label)
        exact_path = os.path.join(MASTER_TEMPLATES_DIR, tmpl_info["file"])
        if os.path.exists(exact_path):
            return exact_path

        existing = self.get_available_drx_templates()
        if existing:
            return os.path.join(MASTER_TEMPLATES_DIR, existing[0])
        return exact_path

    def capture_12node_base_to_all_templates(self, project, timeline, clip):
        if not project or not clip:
            return False, "Buka klip aktif di Color Page terlebih dahulu."

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        num_nodes = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
        if num_nodes < TOTAL_PIPELINE_NODES:
            missing = TOTAL_PIPELINE_NODES - num_nodes
            return (
                False,
                f"Klip baru memiliki {num_nodes}/12 Node. Tekan Alt+S {missing}x di Color Page hingga 12 Node, lalu klik Simpan .drx lagi.",
            )

        tl = timeline if (timeline and hasattr(timeline, "GrabStill")) else project.GetCurrentTimeline()
        if not tl or not hasattr(tl, "GrabStill"):
            return False, "Buka klip di Timeline pada Color Page untuk menyimpan template .drx."

        gallery = project.GetGallery()
        if not gallery:
            return False, "Gagal mengakses Gallery Resolve untuk mengekspor .drx."

        album = gallery.GetCurrentStillAlbum()
        if not album:
            albums = gallery.GetGalleryStillAlbums() or []
            album = albums[0] if albums else gallery.CreateGalleryStillAlbum()
        if not album:
            return False, "Tidak dapat membuka Still Album di Gallery."

        os.makedirs(MASTER_TEMPLATES_DIR, exist_ok=True)
        temp_prefix = "_cutflow_capture_tmp"
        for old_tmp in glob.glob(os.path.join(MASTER_TEMPLATES_DIR, f"{temp_prefix}*")):
            try:
                os.remove(old_tmp)
            except OSError:
                pass

        still = tl.GrabStill()
        if not still:
            return False, "GrabStill() gagal. Pastikan viewer Color Page sedang aktif."

        try:
            ok = album.ExportStills([still], MASTER_TEMPLATES_DIR, temp_prefix, "drx")
        finally:
            try:
                album.DeleteStills([still])
            except Exception:
                pass

        exported_drxs = sorted(glob.glob(os.path.join(MASTER_TEMPLATES_DIR, f"{temp_prefix}*.drx")))
        if not ok or not exported_drxs:
            return False, "ExportStills ke format .drx gagal dijalankan oleh Resolve."

        seed_drx = exported_drxs[0]
        for tmpl_info in MASTER_TEMPLATES.values():
            dst = os.path.join(MASTER_TEMPLATES_DIR, tmpl_info["file"])
            shutil.copy2(seed_drx, dst)

        for tmp_f in glob.glob(os.path.join(MASTER_TEMPLATES_DIR, f"{temp_prefix}*")):
            try:
                os.remove(tmp_f)
            except OSError:
                pass

        return (
            True,
            "5 Template 12-Node (.drx) tersimpan permanen. Klip/foto berikutnya cukup 1 klik tanpa Alt+S.",
        )

    def apply_or_initialize_12node_master(
        self,
        template_label,
        camera_label,
        state,
        auto_sync_album=True,
        sync_target_mode="photo_album",
    ):
        ctx = self.inspect_media_context()
        project = ctx["project"]
        timeline = ctx["timeline"]
        clip = ctx["clip"]

        if not project:
            return False, "ERROR", "Tidak ada project DaVinci Resolve yang aktif."

        if (clip is None or ctx["mode"] == "PHOTO_ALBUM_PENDING") and auto_sync_album:
            if ctx["album_photo_items"] or ctx["selected_mp_items"] or ctx["folder_video_items"]:
                ok_s, _, synced_clip = self.sync_media_target(sync_target_mode, switch_page=True)
                if ok_s and synced_clip:
                    _, timeline, clip = self.get_project_timeline_clip()

        if not clip:
            return (
                False,
                "ERROR",
                "Belum ada klip/foto aktif. Pilih mode Sync di atas lalu klik Sync.",
            )

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            try:
                self.resolve.OpenPage("color")
                graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
            except Exception:
                graph = None
        if not graph:
            return False, "ERROR", "NodeGraph belum terbaca. Buka klip di Color Page."

        self.ensure_system_luts_ready(project, force_refresh=True)

        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        drx_path = self.resolve_drx_path(template_label, camera_label)

        if os.path.exists(drx_path):
            if not graph.ApplyGradeFromDRX(drx_path, 0):
                return False, "ERROR", f"Gagal menerapkan template {os.path.basename(drx_path)}."
            graph = clip.GetNodeGraph()
            num_nodes = int(graph.GetNumNodes() or 12)
        elif num_nodes < TOTAL_PIPELINE_NODES:
            missing = TOTAL_PIPELINE_NODES - num_nodes
            return (
                False,
                "WARNING",
                f"Setup awal 1x: Klip baru {num_nodes}/12 Node. Tekan Alt+S {missing}x di Color Page, lalu klik Terapkan 12-Node lagi.",
            )

        tmpl_info = resolve_template_info(template_label)
        state["template_id"] = tmpl_info["id"]
        state["camera_profile"] = camera_label
        for k, val in tmpl_info["fx_defaults"].items():
            state[k] = val

        self.apply_all_unlocked_nodes(clip, state, template_label=template_label, camera_label=camera_label, project=project)
        self.save_clip_state(clip, state)

        auto_saved_note = ""
        tl_for_grab = timeline if (timeline and hasattr(timeline, "GrabStill")) else project.GetCurrentTimeline()
        if not self.get_available_drx_templates() and tl_for_grab and num_nodes >= TOTAL_PIPELINE_NODES:
            ok_cap, _ = self.capture_12node_base_to_all_templates(project, tl_for_grab, clip)
            if ok_cap:
                auto_saved_note = " (5 file .drx otomatis disimpan)"

        return (
            True,
            "SUCCESS",
            f"12-Node '{tmpl_info['id']}' aktif pada '{clip.GetName()}'.{auto_saved_note}",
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

    def apply_node01_and_11_cst(self, clip, template_label, camera_label, project=None):
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < NODE_CST_OUT:
            return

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

    def apply_node07_08_postfx_fallbacks(self, clip, project=None):
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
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
        # Clear any previously baked precision LUT on N10 so CDL doesn't stack on top of a baked LUT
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
                with open(probe, "w") as f:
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
        for idx, enabled in toggle_map.items():
            if idx <= num_nodes:
                try:
                    graph.SetNodeEnabled(idx, enabled)
                except Exception:
                    pass

    def apply_node12_lut(self, clip, lut_path_or_rel, state=None, project=None):
        if not clip:
            return False
        if state and state.get("lock_lut"):
            return False
        if project:
            self.ensure_system_luts_ready(project)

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
            self.apply_node01_and_11_cst(clip, template_label, camera_label, project=project)
        self.apply_node07_08_postfx_fallbacks(clip, project=project)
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
            elif not state.get("lut_on", True):
                pass

    def inspect_12node_diagnostics(self, clip):
        if not clip:
            return ["(Belum ada klip/foto aktif untuk diinspeksi)"]
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            return ["(NodeGraph tidak tersedia - buka Color Page)"]
        num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        lines = [f"Active Node Count: {num} / {TOTAL_PIPELINE_NODES}"]
        for idx in range(1, min(num, TOTAL_PIPELINE_NODES) + 1):
            role = NODE_LABELS.get(idx, f"Node {idx}")
            tools = []
            try:
                if hasattr(graph, "GetToolsInNode"):
                    tools = graph.GetToolsInNode(idx) or []
            except Exception:
                pass
            lut = self.read_node_lut(clip, idx)
            lut_short = os.path.basename(lut) if lut else "-"
            tools_str = ", ".join(tools) if tools else "CDL/Base"
            lines.append(f"N{idx:02d} [{role:<15}] {tools_str:<16} | LUT: {lut_short}")
        if num < TOTAL_PIPELINE_NODES:
            lines.append(f"! Kurang {TOTAL_PIPELINE_NODES - num} node menuju struktur 12-Node.")
        return lines

    # --------------------------------------------------------------------------
    # True Clean Base Still Capture & Permanent LUT Save (Fixes Copy Preset Bug #2!)
    # --------------------------------------------------------------------------
    def export_clean_source_still(self, project, clip, out_png_path):
        """
        Captures the TRUE ungraded camera-normalized base image by temporarily bypassing ALL
        grading nodes N02..N10 and N12 (leaving ONLY N01 CST_IN and N11 CST_OUT active!).
        Prevents Copy Preset from ever double-applying previous WB, Exposure, Contrast, Tone, or LUTs!
        """
        if not project or not clip:
            return False
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        state = self.load_clip_state(clip)

        # Map expected restore states for every grading node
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
                # Keep N01 (CST_IN) and N11 (CST_OUT) enabled; disable N02..N10 and N12..num
                for idx in range(1, num + 1):
                    if idx in (NODE_CST_IN, NODE_CST_OUT):
                        continue
                    try:
                        graph.SetNodeEnabled(idx, False)
                    except Exception:
                        pass
            else:
                # Non-12-node clip: temporarily bypass all existing nodes for raw base capture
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
        if not src_cube_path or not os.path.exists(src_cube_path):
            return False, "Jalankan Copy Preset dengan mode Residual .cube terlebih dahulu."
        clean = sanitize_filename(custom_name, 56)
        if not clean.lower().endswith(".cube"):
            clean += ".cube"

        target_dir = INSTALLED_CUTFLOW_COPY_DIR
        try:
            os.makedirs(target_dir, exist_ok=True)
            dest = os.path.join(target_dir, clean)
            shutil.copy2(src_cube_path, dest)
        except PermissionError:
            target_dir = USER_CUSTOM_LUTS_DIR
            os.makedirs(target_dir, exist_ok=True)
            dest = os.path.join(target_dir, clean)
            shutil.copy2(src_cube_path, dest)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        return True, f"LUT disimpan ke: {dest}"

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
                    (NODE_HALATION, "halation_on", True),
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
        drx_path = self.resolve_drx_path(template_label, camera_label)

        targets = self._iter_container_gradeable_items(
            container, scope=scope, src_uid=src_uid, src_cam=src_cam
        )

        synced_count = 0
        for dst in targets:
            graph = dst.GetNodeGraph() if hasattr(dst, "GetNodeGraph") else None
            if sync_master and graph and os.path.exists(drx_path):
                num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
                if num < TOTAL_PIPELINE_NODES:
                    graph.ApplyGradeFromDRX(drx_path, 0)
                self.apply_node01_and_11_cst(dst, template_label, camera_label, project=project)
                self.apply_node07_08_postfx_fallbacks(dst, project=project)

            dst_state = self.load_clip_state(dst)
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
