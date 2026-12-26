# SPDX-License-Identifier: GPL-3.0-or-later
"""Local add-on management for Blender's 3D View sidebar."""

from dataclasses import dataclass
from pathlib import Path

import addon_utils
import bpy
from bpy.props import BoolProperty, EnumProperty, StringProperty
from bpy.types import Operator

from . import panels
from .i18n import CTX, T, tip, translated, tab_name


@dataclass(frozen=True)
class Addon:
    module: str
    name: str
    version: str
    author: str
    path: str
    enabled: bool
    source: str
    tags: tuple
    repo: str = ""
    package: str = ""

    @property
    def protected(self):
        return self.module == __package__ or self.module in _core()

    @property
    def removable(self):
        return not self.protected and self.source in {'USER', 'EXTENSION'}


_items = {}
_aliases = {}


def _core():
    return getattr(addon_utils, "_addons_hidden_core", ()) or {"bl_pkg"}


def _location(mod, roots, repos):
    """Match Blender's removal target to a direct child of a user location."""
    file = Path(mod.__file__)
    path = file.parent if file.name == "__init__.py" else file
    locked = (str(path), "OTHER", "", "")
    if not path.is_absolute() or file.suffix.lower() != ".py":
        return locked
    if mod.__name__.startswith("bl_ext."):
        parts = mod.__name__.split(".")
        if len(parts) != 3:
            return locked
        _, key, package = parts
        repo = repos.get(key)
        if (repo is not None and repo.enabled and repo.source == 'USER'
                and repo.directory and path.parent == Path(repo.directory)
                and path.name == package and package.isidentifier()
                and file.name == "__init__.py"):
            return str(path), "EXTENSION", repo.directory, package
        return locked
    if path.parent in roots and path.name == (
            mod.__name__ if file.name == "__init__.py" else mod.__name__ + ".py"):
        return str(path), "USER", "", ""
    return locked


def _inventory(tags, *, refresh):
    roots = {Path(p) / "addons" for p in
             (bpy.utils.script_path_user(), *bpy.utils.script_paths_pref()) if p}
    repos = {r.module: r for r in bpy.context.preferences.extensions.repos}
    records = {}
    for mod in addon_utils.modules(refresh=refresh):
        key = mod.__name__
        if key in _core() or not getattr(mod, "__file__", None):
            continue
        info = addon_utils.module_bl_info(mod)
        name = str(info.get("name") or key)
        version = info.get("version", ())
        if isinstance(version, (list, tuple)):
            version = ".".join(map(str, version))
        path, source, repo, package = _location(mod, roots, repos)
        records[key] = Addon(
            key, name, str(version or ""), str(info.get("author") or ""),
            path, key in bpy.context.preferences.addons, source,
            tags.get(key, ()), repo, package)
    return records


def update(tabs, *, force):
    """Use Blender's module cache on timer ticks, never scan disk while drawing."""
    global _items
    owners = {}
    for tag, classes in tabs.items():
        for cls in classes:
            owners.setdefault(panels._owner(cls), set()).add(tag)
    # A disabled add-on no longer has panels. Keep its last known tab names
    # searchable until it is uninstalled or the session ends.
    _aliases.update({key: tuple(sorted(tags)) for key, tags in owners.items()})
    current = _inventory(_aliases, refresh=force)
    for key in _aliases.keys() - current.keys():
        _aliases.pop(key)
    if current == _items:
        return False
    _items = current
    return True


def _refresh():
    from . import _sync, _redraw
    _sync()
    _redraw()


def _lookup(module):
    return _inventory(_aliases, refresh=True).get(module)


def _uninstallable(item):
    if not item or not item.removable:
        return False
    path = Path(item.path)
    try:
        if not path.exists() or path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            return False
        if path.resolve(strict=True).parent != path.parent.resolve(strict=True):
            return False
        if item.package:
            return path.is_dir() and (path / "blender_manifest.toml").is_file()
        # Compare with the exact path the native legacy operator will use.
        target, is_dir = bpy.types.PREFERENCES_OT_addon_remove.path_from_addon(item.module)
        return bool(target and Path(target) == path and path.is_dir() == is_dir)
    except (OSError, RuntimeError):
        return False


class NTS_OT_manager(Operator):
    bl_idname = "ntab_shelf.manager"
    bl_label = "Add-ons"
    bl_translation_context = CTX
    bl_description = "Switch between tabs and add-ons"
    bl_options = {'INTERNAL'}

    def execute(self, context):
        wm = context.window_manager
        wm.nts_manager_open = not wm.nts_manager_open
        _refresh()
        return {'FINISHED'}


class NTS_OT_addon_detail(Operator):
    bl_idname = "ntab_shelf.addon_detail"
    bl_label = "Add-on Details"
    bl_translation_context = CTX
    bl_description = "Show version, module and location"
    bl_options = {'INTERNAL'}

    module: StringProperty(options={'SKIP_SAVE'})

    @classmethod
    def description(cls, context, properties):
        item = _items.get(properties.module)
        return (item.name + "\n" + item.module + "\n" + tip(cls.bl_description)) if item else tip(cls.bl_description)

    def execute(self, context):
        wm = context.window_manager
        wm.nts_addon_detail = "" if wm.nts_addon_detail == self.module else self.module
        return {'FINISHED'}


class NTS_OT_addon_switch(Operator):
    bl_idname = "ntab_shelf.addon_switch"
    bl_label = "Toggle Add-on"
    bl_translation_context = CTX
    bl_options = {'INTERNAL'}

    module: StringProperty(options={'SKIP_SAVE'})
    enable: BoolProperty(options={'SKIP_SAVE'})

    @classmethod
    def description(cls, context, properties):
        item = _items.get(properties.module)
        name = item.name if item else properties.module
        return tip("Enable" if properties.enable else "Disable without deleting files") + "  " + name

    def execute(self, context):
        item = _lookup(self.module)
        if not item or item.protected:
            self.report({'WARNING'}, T("Add-on unavailable or protected"))
            return {'CANCELLED'}
        if item.enabled == self.enable:
            _refresh()
            return {'FINISHED'}
        operator = (bpy.ops.preferences.addon_enable if self.enable
                    else bpy.ops.preferences.addon_disable)
        try:
            result = operator('EXEC_DEFAULT', module=item.module)
        except RuntimeError as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        finally:
            _refresh()
        if 'FINISHED' not in result or (item.module in context.preferences.addons) != self.enable:
            self.report({'WARNING'}, T("No change. Check compatibility and dependencies."))
            return {'CANCELLED'}
        context.preferences.is_dirty = True
        self.report({'INFO'}, T("Enabled" if self.enable else "Disabled") + "  " + translated(item.name))
        return {'FINISHED'}


class NTS_OT_addon_remove(Operator):
    bl_idname = "ntab_shelf.addon_remove"
    bl_label = "Uninstall Add-on"
    bl_translation_context = CTX
    bl_description = "Review the installation path before removing files"
    bl_options = {'INTERNAL'}

    module: StringProperty(options={'SKIP_SAVE'})

    def invoke(self, context, event):
        item = _lookup(self.module)
        if not _uninstallable(item):
            self.report({'WARNING'}, T("Only verified user add-ons can be removed"))
            return {'CANCELLED'}
        self._confirmed_item = item
        return context.window_manager.invoke_props_dialog(
            self, width=475, title=T("Uninstall Add-on") + "?", confirm_text=T("Uninstall"),
            cancel_default=True, translate=False)

    def draw(self, context):
        layout = self.layout
        item = self._confirmed_item
        layout.label_multiline(text=item.name, icon='PLUGIN', translate=False)
        layout.label_multiline(text=item.module, translate=False)
        box = layout.box()
        box.label_multiline(text=item.path, translate=False)
        row = layout.row()
        row.alert = True
        row.label_multiline(text=T("The file or folder above will be permanently deleted."), icon='ERROR')
        if item.enabled:
            layout.label_multiline(text=T("To keep the files, cancel and choose Disable."))

    def execute(self, context):
        item = getattr(self, '_confirmed_item', None)
        if not item or item != _lookup(self.module) or not _uninstallable(item):
            self.report({'WARNING'}, T("Confirmation expired. Refresh and try again."))
            return {'CANCELLED'}
        self._confirmed_item = None
        try:
            if item.package:
                result = bpy.ops.extensions.package_uninstall(
                    'EXEC_DEFAULT', repo_directory=item.repo, pkg_id=item.package)
            else:
                result = bpy.ops.preferences.addon_remove('EXEC_DEFAULT', module=item.module)
        except RuntimeError as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        finally:
            _refresh()
        if 'FINISHED' not in result or _lookup(self.module) is not None:
            self.report({'WARNING'}, T("Removal incomplete. Check permissions or restart Blender."))
            return {'CANCELLED'}
        context.preferences.is_dirty = True
        if context.window_manager.nts_addon_detail == item.module:
            context.window_manager.nts_addon_detail = ""
        self.report({'INFO'}, T("Uninstalled") + "  " + translated(item.name))
        return {'FINISHED'}


def _draw_details(layout, item):
    box = layout.box()
    box.label_multiline(text=item.name, translate=False)
    source = {'USER': "Legacy Add-on", 'EXTENSION': "Extension", 'OTHER': "Built-in or other"}[item.source]
    box.label(text=f"{T(source)}   {item.version}", icon='PACKAGE', translate=False)
    if item.author:
        box.label_multiline(text=item.author, translate=False)
    box.label_multiline(text=item.module, translate=False)
    box.label_multiline(text=item.path, translate=False)
    if item.protected:
        box.label_multiline(text=T("Manage NTab Shelf in Preferences"), icon='LOCKED')
    elif not item.removable:
        box.label_multiline(text=T("Removal unavailable here"), icon='LOCKED')
    if item.enabled:
        for tag in item.tags:
            box.operator("ntab_shelf.open", text=tab_name(tag), icon='MENU_PANEL', translate=False).target = tag


def _draw_entry(layout, wm, item):
    row = layout.row(align=True)
    expanded = wm.nts_addon_detail == item.module
    left = row.row(align=True)
    show = left.operator('ntab_shelf.addon_detail', text=translated(item.name), translate=False,
                         emboss=False, icon='TRIA_DOWN' if expanded else 'TRIA_RIGHT')
    show.module = item.module
    if item.protected:
        row.label(text="", icon='LOCKED')
    else:
        sub = row.row(align=True)
        action = T("Disable" if item.enabled else "Enable")
        sub.ui_units_x = max(2.4, min(5.0, len(action) * 0.38 + 0.9))
        op = sub.operator('ntab_shelf.addon_switch', text=action, translate=False, depress=not item.enabled)
        op.enable = not item.enabled
        op.module = item.module
        if item.removable:
            row.operator('ntab_shelf.addon_remove', text="", icon='TRASH').module = item.module
        else:
            row.label(text="", icon='LOCKED')
    if expanded:
        _draw_details(layout, item)


def _filtered(wm):
    terms = wm.nts_addon_query.casefold().split()
    groups = [[], []]
    for item in _items.values():
        if wm.nts_addon_filter != 'ALL' and item.enabled != (wm.nts_addon_filter == 'ON'):
            continue
        words = " ".join((item.name, translated(item.name), item.module, item.author,
                          *item.tags, *(tab_name(t) for t in item.tags))).casefold()
        if all(t in words for t in terms):
            groups[int(item.source == "OTHER")].append(item)
    for group in groups:
        group.sort(key=lambda item: (item.protected, translated(item.name).casefold(), item.module))
    return groups


def draw(layout, context):
    wm = context.window_manager
    row = layout.row(align=True)
    row.scale_y = 1.2
    row.operator_context = 'INVOKE_DEFAULT'
    installer = ('extensions.package_install_files'
                 if hasattr(bpy.types, 'EXTENSIONS_OT_package_install_files')
                 and bpy.ops.extensions.package_install_files.poll()
                 else 'preferences.addon_install')
    op = row.operator(installer, text=T("Install from Disk"), translate=False, icon='IMPORT')
    op.enable_on_install = True
    op.overwrite = False
    row.operator("ntab_shelf.control", text="", icon='FILE_REFRESH').action = 'REFRESH'
    row.operator('screen.userpref_show', text="", icon='PREFERENCES').section = 'ADDONS'
    layout.prop(wm, "nts_addon_query", text="", icon='VIEWZOOM', placeholder=T("Name, module, tab or author"))
    layout.row(align=True).prop(wm, "nts_addon_filter", expand=True)
    groups = _filtered(wm)
    if not any(groups):
        layout.label(text=T("No matching add-ons"), icon='INFO')
        return
    for title, items in zip(("User Add-ons", "Built-in or other"), groups):
        if not items:
            continue
        layout.label(text=f"{T(title)}  ·  {len(items)}    {T('Enabled')} {sum(a.enabled for a in items)}", translate=False)
        col = layout.column()
        for item in items:
            _draw_entry(col, wm, item)
    layout.label_multiline(text=T("Click a name for details. Disabling keeps files."), icon='INFO')


_CLASSES = (NTS_OT_manager, NTS_OT_addon_detail, NTS_OT_addon_switch, NTS_OT_addon_remove)


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    wm = bpy.types.WindowManager
    wm.nts_manager_open = BoolProperty(options={'SKIP_SAVE'})
    wm.nts_addon_query = StringProperty(name="Add-ons", translation_context=CTX, options={'SKIP_SAVE', 'TEXTEDIT_UPDATE'})
    wm.nts_addon_detail = StringProperty(options={'SKIP_SAVE'})
    wm.nts_addon_filter = EnumProperty(
        name="Add-ons", translation_context=CTX, options={'SKIP_SAVE'}, default='ALL', items=[
            ('ALL', "All", "All"),
            ('ON', "Enabled", "Enabled"),
            ('OFF', "Disabled", "Disabled"),
        ])


def unregister():
    for name in ("nts_manager_open", "nts_addon_query", "nts_addon_detail", "nts_addon_filter"):
        delattr(bpy.types.WindowManager, name)
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
    _items.clear()
    _aliases.clear()
