# SPDX-License-Identifier: GPL-3.0-or-later
"""Launch with factory defaults and a disposable BLENDER_USER_RESOURCES."""
from pathlib import Path
import sys
import traceback

import bpy

base = Path(__file__).resolve().parent
assert (base / "sandbox") in Path(bpy.utils.user_resource('SCRIPTS')).parents
bpy.context.preferences.view.language = 'zh_HANS'
bpy.context.preferences.view.use_translate_interface = True
bpy.context.preferences.view.show_splash = False
bpy.context.preferences.use_preferences_save = False


def dummy(self, context):
    self.layout.label(text="原始插件面板", icon='PLUGIN')


def create(key, category, **kwargs):
    cls = type("NTSTEST_PT_" + key, (bpy.types.Panel,), dict(
        bl_space_type='VIEW_3D', bl_region_type='UI', bl_label=key,
        bl_category=category, draw=dummy, **kwargs))
    bpy.utils.register_class(cls)
    return cls


plain = create("Plain", "UV 工具")
main = create("RigMain", "RIG Setup")
child = create("RigChild", "RIG Setup", bl_parent_id=main.__name__)
sub = create("RigDetail", "RIG Setup", bl_parent_id=child.__name__)
second = create("RigOther", "RIG Setup")
normal = create("Normal", "网格工具", poll=classmethod(lambda cls, ctx: ctx.mode == 'OBJECT'))
orig_poll = vars(normal)["poll"]
context_only = create("EditOnly", "编辑工具", poll=classmethod(lambda cls, ctx: ctx.mode == 'EDIT_MESH'))
builtin = create("ItemExtra", "Item")
for i, tab in enumerate(["RIG Pose", "Mesh Cleanup", "Export Tools", "Quick Align",
                         "Geometry Tools", "Bake Tools", "快捷键", "资产浏览", "批量重命名",
                         "动作库", "灯光管理", "法线工具", "视图书签", "Texture Tools"]):
    create('Addon' + str(i), tab)

area = next(a for a in bpy.context.screen.areas if a.type == 'VIEW_3D')
area.spaces.active.show_region_ui = True
region = next(r for r in area.regions if r.type == 'UI')


def listed(tab):
    old = region.active_panel_category
    try:
        region.active_panel_category = tab
        region.active_panel_category = old
        return True
    except (ValueError, TypeError):
        return False


def call(op, **kw):
    with bpy.context.temp_override(area=area, region=region):
        assert op(**kw) == {'FINISHED'}


def capture(name):
    with bpy.context.temp_override(area=area):
        bpy.ops.screen.screenshot_area(filepath=str(base / (name + ".png")), hide_props_region=False)


def steps():
    path = base.parent / "dist" / "ntab_shelf-1.1.1-GPL.zip"
    assert bpy.ops.preferences.addon_install(filepath=str(path), overwrite=True) == {'FINISHED'}
    assert bpy.ops.preferences.addon_enable(module="ntab_shelf") == {'FINISHED'}
    addon = sys.modules['ntab_shelf']
    ops = bpy.ops.ntab_shelf
    yield 0.85
    print("found", list(addon._catalog), "unsupported", addon._unsupported,flush=True)
    assert not addon._unsupported and len(addon._catalog) == 18
    assert not listed("UV 工具") and not listed("网格工具") and not listed("RIG Setup")
    assert listed('Item') and listed(addon.panels.CATEGORY)
    assert 'poll' not in vars(builtin)
    call(ops.open)
    yield 0.4
    print("active", region.active_panel_category, flush=True)
    assert region.active_panel_category == addon.panels.CATEGORY
    capture('shelf')
    call(ops.control, action='PIN', target='UV 工具')
    call(ops.control, action='PIN', target='网格工具')
    yield 0.25
    assert listed('UV 工具') and listed('网格工具') and not listed('RIG Setup')
    call(ops.open, target="RIG Setup")
    yield 0.35
    assert region.active_panel_category == "RIG Setup" and listed("UV 工具")
    assert child.is_registered and sub.is_registered and second.is_registered
    capture('opened')
    call(ops.open, target="动作库")
    yield 0.35
    assert region.active_panel_category == "动作库" and not listed("RIG Setup")
    area.spaces.active.show_region_ui = False
    yield 0.3
    call(ops.open)
    yield 0.45
    assert area.spaces.active.show_region_ui and region.active_panel_category == addon.panels.CATEGORY
    capture('pinned')
    win = bpy.context.window
    field = dict(x=region.x + region.width // 2, y=area.y + area.height - 158)
    win.event_simulate(type='MOUSEMOVE', value='NOTHING', **field)
    yield 0.1
    win.event_simulate(type='LEFTMOUSE', value='PRESS', **field)
    win.event_simulate(type='LEFTMOUSE', value='RELEASE', **field)
    yield 0.1
    for key in 'RIG':
        win.event_simulate(type=key, value='PRESS', unicode=key.lower(), **field)
        win.event_simulate(type=key, value='RELEASE', **field)
    yield 0.3
    capture('query')
    assert bpy.context.window_manager.nts_query.casefold() == 'rig'
    win.event_simulate(type='RET', value='PRESS', **field)
    win.event_simulate(type='RET', value='RELEASE', **field)
    yield 0.15
    bpy.context.window_manager.nts_query = ''
    area.tag_redraw()
    call(ops.new_group, title='动作', copy_pins=True)
    assert addon._pins(addon._prefs()) == {'UV 工具', '网格工具'}
    call(ops.control, action='PIN', target='UV 工具')
    yield 0.2
    assert listed('网格工具') and not listed("UV 工具")
    call(ops.delete_group)
    assert addon._pins(addon._prefs()) == {'UV 工具', '网格工具'}
    call(ops.open, target="编辑工具")
    yield 1.55
    assert addon._notice == '编辑工具' and region.active_panel_category == addon.panels.CATEGORY
    call(ops.control, action='RESTORE')
    yield 0.35
    assert listed("UV 工具") and listed("RIG Setup") and listed('网格工具')
    assert not listed('编辑工具')
    assert vars(normal)['poll'] is orig_poll
    assert 'poll' not in vars(main) and 'poll' not in vars(child)
    assert sub.is_registered and not addon.panels._hooks
    call(ops.control, action='COMPACT')
    xy = dict(x=area.x + area.width // 2, y=area.y + area.height // 2)
    win.event_simulate(type='MOUSEMOVE', value='NOTHING', **xy)
    yield 0.1
    win.event_simulate(type='N', value='PRESS', ctrl=True, alt=True, **xy)
    win.event_simulate(type='N', value='RELEASE', ctrl=True, alt=True, **xy)
    yield 0.25
    capture('quick')
    assert {item[0] for item in addon._search_items} == set(addon._catalog) | {addon.panels.CATEGORY}
    for key in 'RIG':
        win.event_simulate(type=key, value='PRESS', unicode=key.lower(), **xy)
        win.event_simulate(type=key, value='RELEASE', **xy)
    yield 0.2
    win.event_simulate(type='RET', value='PRESS', **xy)
    win.event_simulate(type='RET', value='RELEASE', **xy)
    yield 0.25
    assert region.active_panel_category.startswith('RIG '), region.active_panel_category
    late = create("Late", "Late")
    yield 3.5  # Rely on automatic discovery; do not force a refresh.
    yield 0.25
    assert 'Late' in addon._catalog and not listed('Late')
    bpy.utils.unregister_class(late)
    yield 3.5  # Rely on automatic discovery; do not force a refresh.
    assert 'Late' not in addon._catalog and 'poll' not in vars(late)
    assert bpy.ops.preferences.addon_disable(module="ntab_shelf") == {'FINISHED'}
    yield 0.3
    assert not listed(addon.panels.CATEGORY) and listed("RIG Setup") and listed("网格工具")
    assert child.is_registered and sub.is_registered and vars(normal)['poll'] is orig_poll
    assert 'poll' not in vars(main) and 'poll' not in vars(plain)
    assert not hasattr(bpy.context.window_manager, 'nts_query')
    assert not bpy.app.timers.is_registered(addon._watch)
    print("PASS: Zip installation, live visibility, navigation, native poll, subpanels, groups, restore, disable",flush=True)


runner = steps()


def run():
    try:
        return next(runner)
    except StopIteration:
        pass
    except Exception:
        traceback.print_exc()
        print("FAIL: Blender UI checks", flush=True)
    bpy.ops.wm.quit_blender()


bpy.app.timers.register(run, first_interval=0.55)
