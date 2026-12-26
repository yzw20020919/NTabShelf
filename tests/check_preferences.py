# SPDX-License-Identifier: GPL-3.0-or-later
"""Run twice, first with factory defaults, using the disposable test directory."""
from pathlib import Path
import sys

import bpy
import addon_utils

path = Path(__file__).resolve().parent
assert path / 'sandbox' in Path(bpy.utils.user_resource('CONFIG')).parents
if bpy.app.factory_startup:
    addon = addon_utils.enable('ntab_shelf', default_set=True)
    assert addon
    prefs = addon._prefs()
    bpy.ops.wm.save_userpref()
    print("before", bpy.context.preferences.is_dirty)
    bpy.ops.ntab_shelf.control(action='PIN', target="RIG Setup")
    print('dirty after pin', bpy.context.preferences.is_dirty)
    assert bpy.context.preferences.is_dirty
    bpy.ops.ntab_shelf.new_group(title='角色', copy_pins=True)
    bpy.ops.ntab_shelf.control(action='PIN', target="动作库")
    bpy.ops.ntab_shelf.control(action='RESTORE')
    bpy.ops.wm.save_userpref()
    print("PASS: saved group", prefs.group, addon._pins(prefs))
else:
    addon = sys.modules['ntab_shelf']
    prefs = addon._prefs()
    assert prefs.group == '角色' and not prefs.compact
    assert addon._pins(prefs) == {'RIG Setup', '动作库'}
    bpy.ops.ntab_shelf.control(action='GROUP', target='常用')
    assert addon._pins(prefs) == {'RIG Setup'} and prefs.compact
    assert addon._temporary == ""
    print("PASS: groups, pins and mode persist after restart")
