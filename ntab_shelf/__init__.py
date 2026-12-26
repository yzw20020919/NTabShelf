# SPDX-License-Identifier: GPL-3.0-or-later
bl_info = {
    "name": "NTab Shelf",
    "description": "Organize sidebar tabs and manage installed add-ons",
    "author": "NTab Shelf contributors",
    "version": (1, 1, 1),
    "blender": (5, 1, 0),
    "location": "3D View > NTab Shelf / Ctrl Alt N",
    "category": "Interface",
}

import bpy
from bpy.props import BoolProperty, CollectionProperty, EnumProperty, StringProperty
from bpy.types import AddonPreferences, Menu, Operator, Panel, PropertyGroup

from . import i18n, manager, panels
from .i18n import CTX, T, tip, translated, tab_name

_DEFAULT = "常用"  # Persistent ID used by 1.0, independent of the interface language.


def _group_name(name):
    return T("Favorites") if name == _DEFAULT else name


_catalog = {}
_unsupported = set()
_temporary = ""
_notice = ""
_keymaps = []
_search_items = []
_jump = None
_signature = None


def _prefs():
    mod = bpy.context.preferences.addons.get(__package__)
    return mod.preferences if mod else None


def _pins(prefs):
    return {p.name for p in prefs.pins if p.group == prefs.group}


def _redraw():
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()


def _sync(*, force=True):
    global _catalog, _signature, _unsupported, _temporary
    prefs = _prefs()
    if prefs is None:
        return
    tabs, children = panels.scan()
    if bpy.context.window_manager.nts_manager_open and manager.update(tabs, force=force):
        _redraw()
    if _temporary not in tabs:
        _temporary = ""
    visible = _pins(prefs) | {_temporary}
    signature = (i18n.language_key(), prefs.compact, frozenset(visible),
                 frozenset((name, c) for name, roots in tabs.items() for c in roots),
                 frozenset((key, c) for key, items in children.items() for c in items))
    if not force and signature == _signature:
        return
    i18n.index_tabs(tabs)
    hidden = set(tabs) - visible if prefs.compact else set()
    _unsupported = panels.apply(tabs, children, hidden, retry=force,
                                restore=not prefs.compact)
    _catalog = {name: tuple((str(getattr(cls, 'bl_label', '')),
                            getattr(cls, 'bl_translation_context', None), cls.__module__)
                           for cls in roots)
                for name, roots in tabs.items()}
    _signature = signature
    _redraw()


def _search_words(name):
    words = [name, tab_name(name)]
    for label, ctx, module in _catalog[name]:
        words.extend((label, translated(label, ctx), module))
    return " ".join(words).casefold()


def _watch():
    # Runs on Blender's main thread, outside draw and add-on startup.
    try:
        _sync(force=False)
    except Exception:
        import traceback
        traceback.print_exc()
        return 10.0
    return 3.0


def _stop_jump():
    global _jump
    _jump = None
    if bpy.app.timers.is_registered(_finish_jump):
        bpy.app.timers.unregister(_finish_jump)


def _finish_jump():
    global _jump, _notice
    if not _jump:
        return None
    ptr, target, tries = _jump
    area = next((area for win in bpy.context.window_manager.windows
                 for area in win.screen.areas
                 if area.type == 'VIEW_3D' and area.as_pointer() == ptr), None)
    if not area or not area.spaces.active.show_region_ui:
        _jump = None
        return None
    region = next((r for r in area.regions if r.type == 'UI'), None)
    if region:
        try:
            region.active_panel_category = target
            if region.active_panel_category == target:
                area.tag_redraw()
                _jump = None
                return None
        except (ValueError, TypeError, RuntimeError):
            pass
    # Category names are only populated after the sidebar has redrawn.
    if tries > 0:
        _jump = (ptr, target, tries - 1)
        area.tag_redraw()
        return 0.075
    _jump = None
    if target != panels.CATEGORY:
        _notice = target
        if region:
            try:
                region.active_panel_category = panels.CATEGORY
            except (ValueError, TypeError, RuntimeError):
                pass
    area.tag_redraw()
    return None


def _open(context, name):
    global _temporary, _jump, _notice
    _stop_jump()
    _notice = ""
    prefs = _prefs()
    if prefs.compact and name in _catalog and name not in _pins(prefs):
        _temporary = name
        _sync(force=False)
    area = context.area
    area.spaces.active.show_region_ui = True
    area.tag_redraw()
    _jump = (area.as_pointer(), name, 14)
    bpy.app.timers.register(_finish_jump, first_interval=0.045)


class NTS_PG_entry(PropertyGroup):
    group: StringProperty()


class NTS_Preferences(AddonPreferences):
    bl_idname = __package__

    compact: BoolProperty(name="Compact", translation_context=CTX, default=True)
    groups: CollectionProperty(type=NTS_PG_entry)
    pins: CollectionProperty(type=NTS_PG_entry)
    group: StringProperty(default=_DEFAULT)

    def draw(self, context):
        layout = self.layout
        layout.label(text=T("Search Tabs") + "    Ctrl + Alt + N", icon='PLUGIN')
        layout.label_multiline(text=T("Keep built-in tabs, pinned tabs and one temporary tab"))
        layout.label_multiline(text=T("Restore all tabs without losing pins"))
        _draw_modes(layout, self)


class NTS_OT_control(Operator):
    bl_idname = "ntab_shelf.control"
    bl_label = "Manage Tabs"
    bl_translation_context = CTX
    bl_options = {'INTERNAL'}

    action: EnumProperty(translation_context=CTX, items=[
        ('COMPACT', "Compact", "Keep built-in tabs, pinned tabs and one temporary tab"),
        ('RESTORE', "Show All", "Restore all tabs without losing pins"),
        ('REFRESH', "Refresh", "Refresh the list"),
        ('PIN', "Pin", "Pin"),
        ('CLOSE', "Close", "Close temporary tab"),
        ('GROUP', "Switch Group", "Switch group and use compact mode"),
    ])
    target: StringProperty(options={'SKIP_SAVE'})

    @classmethod
    def description(cls, context, properties):
        if properties.action == 'PIN':
            verb = "Unpin" if properties.target in _pins(_prefs()) else "Pin"
            return tip(verb) + "  " + tab_name(properties.target)
        return tip(cls.bl_rna.properties['action'].enum_items[properties.action].description)

    def execute(self, context):
        global _temporary, _notice
        prefs = _prefs()
        action = self.action
        name = self.target
        _stop_jump()
        _notice = ""
        if action == 'PIN':
            index = next((i for i, p in enumerate(prefs.pins)
                          if p.name == name and p.group == prefs.group), None)
            if index is None:
                pin = prefs.pins.add()
                pin.name = name
                pin.group = prefs.group
            else:
                prefs.pins.remove(index)
            if _temporary == name:
                _temporary = ""
        elif action == 'GROUP':
            if name != _DEFAULT and name not in prefs.groups:
                return {'CANCELLED'}
            prefs.group = name
            prefs.compact = True
            _temporary = ""
        elif action in {'COMPACT', 'RESTORE'}:
            prefs.compact = action == 'COMPACT'
            _temporary = ""
        elif action == 'CLOSE':
            _temporary = ""
        if action in {'PIN', 'GROUP', 'COMPACT', 'RESTORE'}:
            # Operators editing an AddonPreferences collection do not mark it
            # dirty automatically. Respect Blender's own auto-save setting.
            context.preferences.is_dirty = True
        _sync()
        if action == 'REFRESH':
            if context.window_manager.nts_manager_open:
                self.report({'INFO'}, T("Add-ons refreshed"))
            else:
                self.report({'INFO'}, T("Add-on Tabs") + f"  ·  {len(_catalog)}")
        return {'FINISHED'}


class NTS_OT_new_group(Operator):
    bl_idname = "ntab_shelf.new_group"
    bl_label = "New Group"
    bl_translation_context = CTX
    bl_description = "Create a group of pinned tabs"
    bl_options = {'INTERNAL'}

    title: StringProperty(name="Group Name", translation_context=CTX, maxlen=32, options={'SKIP_SAVE'})
    copy_pins: BoolProperty(name="Copy current pins", translation_context=CTX, default=False, options={'SKIP_SAVE'})

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=320, title=T("New Group"), translate=False)

    def draw(self, context):
        col = self.layout.column()
        col.activate_init = True
        col.prop(self, 'title')
        self.layout.prop(self, 'copy_pins')

    def execute(self, context):
        prefs = _prefs()
        name = self.title.strip()
        if not name or name in {_DEFAULT, _group_name(_DEFAULT)} or name in prefs.groups:
            self.report({'WARNING'}, T("Enter a unique group name"))
            return {'CANCELLED'}
        prefs.groups.add().name = name
        if self.copy_pins:
            for tab in _pins(prefs):
                pin = prefs.pins.add()
                pin.name = tab
                pin.group = name
        return bpy.ops.ntab_shelf.control(action='GROUP', target=name)


class NTS_OT_delete_group(Operator):
    bl_idname = "ntab_shelf.delete_group"
    bl_label = "Delete Group"
    bl_translation_context = CTX
    bl_description = "Remove this group and its pins only"
    bl_options = {'INTERNAL'}

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(
            self, event, title=T("Delete Group") + " · " + _prefs().group,
            message=T("Remove this group and its pins only"))

    def execute(self, context):
        prefs = _prefs()
        group = prefs.group
        index = prefs.groups.find(group)
        if group == _DEFAULT or index < 0:
            return {'CANCELLED'}
        for i in reversed(range(len(prefs.pins))):
            if prefs.pins[i].group == group:
                prefs.pins.remove(i)
        prefs.groups.remove(index)
        return bpy.ops.ntab_shelf.control(action='GROUP', target=_DEFAULT)


def _button(layout, action, text="", icon='NONE', target="", active=False):
    op = layout.operator("ntab_shelf.control", text=text, icon=icon, depress=active,
                         translate=False)
    op.action = action
    op.target = target


class NTS_MT_groups(Menu):
    bl_idname = "NTS_MT_groups"
    bl_label = "Switch Group"
    bl_translation_context = CTX

    def draw(self, context):
        prefs = _prefs()
        for name in [_DEFAULT] + [g.name for g in prefs.groups]:
            icon = 'CHECKMARK' if name == prefs.group else 'BLANK1'
            _button(self.layout, 'GROUP', _group_name(name), icon, name)
        self.layout.separator()
        self.layout.operator("ntab_shelf.new_group", text=T("New Group"), icon='ADD')
        if prefs.group != _DEFAULT:
            self.layout.operator("ntab_shelf.delete_group", text=T("Delete Group"), icon='REMOVE')


class NTS_OT_open(Operator):
    bl_idname = "ntab_shelf.open"
    bl_label = "Open NTab Shelf"
    bl_translation_context = CTX
    bl_description = "Manage Tabs"

    target: StringProperty(options={'SKIP_SAVE', 'HIDDEN'})

    @classmethod
    def poll(cls, context):
        return context.area and context.area.type == 'VIEW_3D'

    @classmethod
    def description(cls, context, properties):
        if properties.target:
            return tip("Open original tab") + "  " + properties.target
        return tip(cls.bl_description)

    def execute(self, context):
        _sync(force=False)
        name = self.target or panels.CATEGORY
        if name != panels.CATEGORY and name not in _catalog:
            self.report({'WARNING'}, T("Tab unavailable. Refresh the list."))
            return {'CANCELLED'}
        _open(context, name)
        return {'FINISHED'}


def _choices(self, context):
    return _search_items


class NTS_OT_find(Operator):
    bl_idname = "ntab_shelf.find"
    bl_label = "Search Tabs"
    bl_translation_context = CTX
    bl_description = "Search tabs by name (Ctrl Alt N)"
    bl_property = "choice"
    choice: EnumProperty(items=_choices, options={'SKIP_SAVE', 'HIDDEN'})

    @classmethod
    def poll(cls, context):
        return context.area and context.area.type == 'VIEW_3D'

    def invoke(self, context, event):
        # Keep references to enum strings alive until the next search.
        _sync(force=False)
        pinned = _pins(_prefs())
        _search_items[:] = [(panels.CATEGORY, T("NTab Shelf"), tip("Manage Tabs"), 'PLUGIN', 0)]
        for i, name in enumerate(sorted(_catalog, key=lambda n: (n not in pinned, n.casefold())), 1):
            icon = 'PINNED' if name in pinned else 'MENU_PANEL'
            label = tab_name(name)
            if label != name:
                label += " · " + name
            _search_items.append((name, label, tip("Open original tab"), icon, i))
        context.window_manager.invoke_search_popup(self)
        return {'INTERFACE'}

    def execute(self, context):
        _open(context, self.choice)
        return {'FINISHED'}


def _draw_modes(layout, prefs):
    row = layout.row(align=True)
    row.scale_y = 1.15
    _button(row, 'COMPACT', T("Compact"), 'SOLO_ON', active=prefs.compact)
    _button(row, 'RESTORE', T("Show All"), 'HIDE_OFF', active=not prefs.compact)
    _button(row, 'REFRESH', icon='FILE_REFRESH')


def _draw_item(layout, name, *, pinned=False, temporary=False):
    row = layout.row(align=True)
    icon = 'ERROR' if name in _unsupported else ('HIDE_OFF' if temporary else 'MENU_PANEL')
    op = row.operator('ntab_shelf.open', text=tab_name(name), icon=icon, translate=False, depress=temporary)
    op.target = name
    _button(row, 'PIN', icon='PINNED' if pinned else 'UNPINNED', target=name, active=pinned)
    if temporary:
        _button(row, 'CLOSE', icon='X')


class VIEW3D_PT_ntab_shelf(Panel):
    bl_label = "NTab Shelf"
    bl_translation_context = CTX
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = panels.CATEGORY

    def draw_header(self, context):
        self.layout.label(text="", icon='PLUGIN')

    def draw_header_preset(self, context):
        row = self.layout.row(align=True)
        opened = context.window_manager.nts_manager_open
        row.operator("ntab_shelf.manager", text=T("Back to Tabs" if opened else "Add-ons"), translate=False,
                     icon='BACK' if opened else 'PREFERENCES', depress=opened)
        if not opened:
            row.operator("ntab_shelf.find", text="", icon='VIEWZOOM')

    def draw(self, context):
        layout = self.layout
        prefs = _prefs()
        if not prefs:
            return
        wm = context.window_manager
        if wm.nts_manager_open:
            manager.draw(layout, context)
            return
        pins = _pins(prefs).intersection(_catalog)
        _draw_modes(layout, prefs)
        row = layout.row(align=True)
        row.menu('NTS_MT_groups', text=f"{_group_name(prefs.group)}  ·  {len(pins)} {T('pinned')}",
                 icon='BOOKMARKS', translate=False)
        row.operator("ntab_shelf.new_group", text="", icon='ADD')
        layout.separator(factor=0.5)
        layout.prop(wm, 'nts_query', text="", icon='VIEWZOOM', placeholder=T("Search tabs or panels"))
        if _notice:
            box = layout.box()
            box.label_multiline(text=T("Unavailable") + " · " + tab_name(_notice), icon='INFO')
            box.label_multiline(text=T("Check the mode and selection"))
        if _unsupported:
            layout.label_multiline(text=T("Marked tabs are unchanged"), icon='ERROR')
        terms = wm.nts_query.casefold().split()
        names = []
        for name in _catalog:
            words = _search_words(name) if terms else ""
            if all(t in words for t in terms):
                names.append(name)
        names.sort(key=lambda n: tab_name(n).casefold())
        if not names:
            layout.label(text=T("No matching tabs" if terms else "No add-on tabs"), icon='INFO')
            return
        if _temporary in names:
            layout.label(text=T("Temporary"))
            _draw_item(layout, _temporary, temporary=True)
        fixed = [n for n in names if n in pins]
        if fixed:
            layout.label(text=T("Pinned"))
            col = layout.column(align=True)
            for name in fixed:
                _draw_item(col, name, pinned=True)
        others = [n for n in names if n not in pins and n != _temporary]
        if others:
            layout.label(text=T("Add-on Tabs") + f"  ·  {len(others)}")
            col = layout.column(align=True)
            for name in others:
                _draw_item(col, name)
        layout.separator(factor=0.5)
        layout.label_multiline(text=T("Click a name to open it. Pin to keep it."), icon='INFO')


def _header(self, context):
    row = self.layout.row(align=True)
    row.operator('ntab_shelf.open', text=T("NTab Shelf"), icon='PLUGIN', translate=False)
    row.operator('ntab_shelf.find', text="", icon='VIEWZOOM')


_CLASSES = (NTS_PG_entry, NTS_Preferences, NTS_OT_control, NTS_OT_new_group,
            NTS_OT_delete_group, NTS_MT_groups, NTS_OT_open, NTS_OT_find,
            VIEW3D_PT_ntab_shelf)


def register():
    i18n.register()
    manager.register()
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.WindowManager.nts_query = StringProperty(
        name="Search tabs or panels", translation_context=CTX, options={'SKIP_SAVE', 'TEXTEDIT_UPDATE'})
    bpy.types.VIEW3D_MT_editor_menus.append(_header)
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name='3D View', space_type='VIEW_3D')
        kmi = km.keymap_items.new('ntab_shelf.find', 'N', 'PRESS', ctrl=True, alt=True)
        _keymaps.append((km, kmi))
    bpy.app.timers.register(_watch, first_interval=0.35, persistent=True)


def unregister():
    global _temporary, _notice, _signature
    _stop_jump()
    if bpy.app.timers.is_registered(_watch):
        bpy.app.timers.unregister(_watch)
    bpy.types.VIEW3D_MT_editor_menus.remove(_header)
    for km, item in _keymaps:
        km.keymap_items.remove(item)
    _keymaps.clear()
    panels.restore_all()
    del bpy.types.WindowManager.nts_query
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
    manager.unregister()
    i18n.unregister()
    _catalog.clear()
    _unsupported.clear()
    _search_items.clear()
    _temporary = _notice = ""
    _signature = None
