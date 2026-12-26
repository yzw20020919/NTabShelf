# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender 5.3 UI test using only disposable user resources and sample add-ons."""
from pathlib import Path
import sys
import traceback
from zipfile import ZipFile

import bpy

base = Path(__file__).resolve().parent
sandbox = (base / "sandbox").resolve()
for resource in ("SCRIPTS", "EXTENSIONS", "CONFIG"):
    assert sandbox in Path(bpy.utils.user_resource(resource)).resolve().parents
prefs = bpy.context.preferences
prefs.view.language = 'zh_HANS'
prefs.view.use_translate_interface = True
prefs.view.show_splash = False
prefs.use_preferences_save = False
wm = bpy.context.window_manager
win = bpy.context.window
area = next(a for a in bpy.context.screen.areas if a.type == 'VIEW_3D')
area.spaces.active.show_region_ui = True
region = next(r for r in area.regions if r.type == 'UI')
ops = bpy.ops.ntab_shelf
legacy = 'nts_demo_brush'
bundle = 'nts_demo_tool'
ext = 'bl_ext.user_default.nts_demo_uv'
fixtures = sandbox / 'fixtures'
fixtures.mkdir(exist_ok=True)
sample = """
import bpy

class NTSDEMO_PT_paint(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = '笔刷库'
    bl_label = '笔刷预设'
    def draw(self,context):
        self.layout.label(text='示例')

def register():
    bpy.utils.register_class(NTSDEMO_PT_paint)

def unregister():
    bpy.utils.unregister_class(NTSDEMO_PT_paint)
"""
header = """bl_info = {
    "name": "笔刷管理",
    "version": (1,2,0),
    "blender": (5,1,0),
    "author": "Example",
    "category": "3D View",
}
"""
empty = 'def register(): pass\ndef unregister(): pass\n'
(fixtures / (legacy+'.py')).write_text(header + sample, encoding='utf8')
with ZipFile(fixtures/'bundle.zip', 'w') as z:
    z.writestr(bundle+'/__init__.py', header.replace("笔刷管理", "Mesh Toolkit / Geometry Assist") + empty)
with ZipFile(fixtures/'extension.zip', 'w') as z:
    z.writestr('blender_manifest.toml', """schema_version = "1.0.0"
id = "nts_demo_uv"
version = "1.0.0"
name = "UV 快速展开"
tagline = "Test UV extension"
maintainer = "Test"
type = "add-on"
blender_version_min = "5.1.0"
license = ["SPDX:GPL-3.0-or-later"]
""")
    z.writestr('__init__.py', empty)


def call(op, mode='EXEC_DEFAULT', **kw):
    with bpy.context.temp_override(area=area, region=region):
        return op(mode, **kw)


def capture(name):
    with bpy.context.temp_override(area=area):
        bpy.ops.screen.screenshot_area(filepath=str(base/(name+'.png')), hide_props_region=False)


def send(key, dx=0, dy=0):
    xy = dict(x=area.x+area.width//2+dx, y=area.y+area.height//2+dy)
    win.event_simulate(type='MOUSEMOVE', value='NOTHING', **xy)
    if key:
        for value in ('PRESS','RELEASE'):
            win.event_simulate(type=key, value=value, **xy)


def steps():
    path = base.parent / "dist" / "ntab_shelf-1.1.1-GPL.zip"
    assert bpy.ops.preferences.addon_install(filepath=str(path), overwrite=True) == {'FINISHED'}
    assert bpy.ops.preferences.addon_enable(module="ntab_shelf") == {'FINISHED'}
    addon = sys.modules['ntab_shelf']
    manager = addon.manager
    yield .75
    assert call(ops.open) == {'FINISHED'}
    yield .35
    capture('new_tabs')
    send('LEFTMOUSE', 380, 308)
    yield .35
    assert wm.nts_manager_open
    for name, enable in [(legacy+'.py', True), ('bundle.zip', False), ('extension.zip', True)]:
        print("installing", name, flush=True)
        print(call(bpy.ops.extensions.package_install_files, filepath=str(fixtures/name),
                   repo="user_default", enable_on_install=enable, overwrite=False), flush=True)
        yield .25
    yield 3.25
    print('Installed', list(manager._items), flush=True)
    assert manager._items[legacy].enabled and not manager._items[bundle].enabled
    assert manager._items[ext].enabled and manager._items[ext].source == 'EXTENSION'
    assert manager._items[legacy].tags == ('笔刷库',)
    assert '笔刷库' in addon._catalog
    assert manager._items['ntab_shelf'].protected
    assert not manager._items['node_wrangler'].removable
    assert 'bl_pkg' not in manager._items
    capture('management')
    send(None, 295, 174)
    yield .15
    send('LEFTMOUSE', 295, 174)
    yield .35
    capture('detail')
    assert wm.nts_addon_detail == bundle, wm.nts_addon_detail
    call(ops.addon_detail,module=bundle)
    for key in (bundle, legacy, ext):
        new = not manager._items[key].enabled
        assert call(ops.addon_switch,module=key,enable=new) == {'FINISHED'}
        assert manager._items[key].enabled == new
    assert '笔刷库' not in addon._catalog
    wm.nts_addon_query = "笔刷库"
    wm.nts_addon_filter = 'OFF'
    assert [a.module for a in manager._filtered(wm)[0]] == [legacy]
    area.tag_redraw()
    yield .35
    capture('disabled')
    wm.nts_addon_query = ""
    wm.nts_addon_filter = 'ALL'
    for key in (legacy,ext):
        assert call(ops.addon_switch,module=key,enable=True) == {'FINISHED'}
    assert '笔刷库' in addon._catalog
    assert call(ops.addon_switch,module='ntab_shelf',enable=False) == {'CANCELLED'}
    for key in ('ntab_shelf','node_wrangler'):
        assert call(ops.addon_remove,'INVOKE_DEFAULT',module=key) == {'CANCELLED'}
    assert call(ops.addon_remove,module=legacy) == {'CANCELLED'}
    send(None)
    yield .2
    assert call(ops.addon_remove,'INVOKE_DEFAULT',module=legacy) == {'RUNNING_MODAL'}
    yield .4
    capture('confirm')
    send('ESC')
    yield .35
    assert manager._items[legacy].enabled and Path(manager._items[legacy].path).is_file()
    for key in (legacy,bundle,ext):
        old = Path(manager._items[key].path)
        assert sandbox in old.resolve().parents
        send(None)
        yield .25
        assert call(ops.addon_remove,'INVOKE_DEFAULT',module=key) == {'RUNNING_MODAL'}
        yield .35
        send(None, -235, 0)
        yield .15
        send("LEFTMOUSE", -235, 0)
        yield .6
        print('Remove',key, 'exists',old.exists(), flush=True)
        assert not old.exists() and key not in manager._items and key not in prefs.addons
        assert '笔刷库' not in addon._catalog
    send(None, 300, 275)
    yield .15
    send('LEFTMOUSE', 300, 275)
    yield .85
    pickers = [(w, a) for w in wm.windows for a in w.screen.areas
               if a.type == 'FILE_BROWSER' and a.spaces.active.active_operator]
    assert pickers, "File chooser did not open"
    browser, file_area = pickers[0]
    installer = file_area.spaces.active.active_operator
    print("Picker:", installer.bl_idname, flush=True)
    assert installer.bl_idname == 'EXTENSIONS_OT_package_install_files'
    assert installer.enable_on_install and not installer.overwrite
    browser.event_simulate(type="ESC", value="PRESS", x=100, y=100)
    browser.event_simulate(type="ESC", value="RELEASE", x=100, y=100)
    yield .6
    assert call(ops.manager) == {'FINISHED'}
    assert not wm.nts_manager_open
    assert bpy.ops.preferences.addon_disable(module="ntab_shelf") == {'FINISHED'}
    assert not hasattr(wm, 'nts_manager_open')
    print('PASS: 3 formats, active/disabled, filter, details, confirmation, protected add-ons and cleanup',flush=True)


runner = steps()


def run():
    try:
        return next(runner)
    except StopIteration:
        pass
    except Exception:
        traceback.print_exc()
    bpy.ops.wm.quit_blender()


bpy.app.timers.register(run, first_interval=.55)
