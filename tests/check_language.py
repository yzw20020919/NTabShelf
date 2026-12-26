# SPDX-License-Identifier: GPL-3.0-or-later
"""Switch Blender UI languages, exercise translated labels without altering identifiers."""

from pathlib import Path
import sys
import traceback

import bpy

base = Path(__file__).resolve().parent
assert base / "sandbox" in Path(bpy.utils.user_resource("SCRIPTS")).parents
view = bpy.context.preferences.view
view.show_splash = False
view.use_translate_interface = True
view.use_translate_tooltips = True
bpy.context.preferences.use_preferences_save = False
area = next(a for a in bpy.context.screen.areas if a.type == 'VIEW_3D')
area.spaces.active.show_region_ui = True
region = next(r for r in area.regions if r.type == 'UI')


class TEST_PT_demo(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Brush Demos'
    bl_label = 'Brush Assets'
    bl_translation_context = 'NtsTestOnly'

    def draw(self, context):
        self.layout.label(text='Testing')


bpy.utils.register_class(TEST_PT_demo)
bpy.app.translations.register("sample_test_only", {
    'zh_HANS': {('NtsTestOnly','Brush Demos'): '笔刷示例', ('NtsTestOnly','Brush Assets'): '笔刷资产'},
    'ja_JP': {('NtsTestOnly','Brush Demos'): 'ブラシの例'},
})


def grab(name):
    print(name, region.active_panel_category, flush=True)
    with bpy.context.temp_override(area=area):
        bpy.ops.screen.screenshot_area(filepath=str(base/("lang_"+name+".png")), hide_props_region=False)


def steps():
    view.language='zh_HANS'
    path = base.parent / 'dist' / 'ntab_shelf-1.1.1-GPL.zip'
    assert bpy.ops.preferences.addon_install(filepath=str(path),overwrite=True)=={'FINISHED'}
    assert bpy.ops.preferences.addon_enable(module='ntab_shelf')=={'FINISHED'}
    addon = sys.modules['ntab_shelf']
    i = addon.i18n
    ops=bpy.ops.ntab_shelf
    wm=bpy.context.window_manager
    yield .7
    with bpy.context.temp_override(area=area,region=region):
        assert ops.open()=={'FINISHED'}
    yield .35
    grab('cn')
    assert region.active_panel_category==addon.panels.CATEGORY
    assert i.T('Add-ons')=='插件管理'
    assert i.translated('Node Wrangler')=='节点牧人'
    assert i.tab_name('Brush Demos')=='笔刷示例'
    assert '笔刷资产' in addon._search_words('Brush Demos')
    assert i.translated('Custom XYZ')=='Custom XYZ'
    assert ops.new_group(title='My 建模')=={'FINISHED'}
    assert ops.control(action='PIN',target='Brush Demos')=={'FINISHED'}
    with bpy.context.temp_override(area=area,region=region):
        assert ops.open(target='Brush Demos')=={'FINISHED'}
    yield .35
    print("jump",region.active_panel_category, flush=True)
    assert region.active_panel_category=='Brush Demos'
    with bpy.context.temp_override(area=area,region=region):
        ops.open()
    yield .35
    ops.manager()
    yield .25
    grab('manager_cn')
    for word in ('节点牧人', 'Node Wrangler'):
        wm.nts_addon_query=word
        assert 'node_wrangler' in [item.module for group in addon.manager._filtered(wm) for item in group]
    wm.nts_addon_query=""
    for language in ('en_US','ja_JP','de_DE','zh_HANT','ko_KR','es','ru_RU','pt_BR','fr_FR','DEFAULT'):
        view.language=language
        yield .32
        print('Locale',language,i.language_key(),i.T("Add-ons"),flush=True)
        assert addon._prefs().group=='My 建模' and addon._pins(addon._prefs())=={'Brush Demos'}
        assert i.T('Show All')==i._catalogs().get(i.language_key()[0],{}).get((i.CTX,'Show All'),'Show All')
        grab(language)
    ops.manager()
    for language in ('en_US','ja_JP','zh_HANS'):
        view.language=language
        yield .35
        expected = {'en_US':'Brush Demos','ja_JP':'ブラシの例','zh_HANS':'笔刷示例'}[language]
        assert i.tab_name("Brush Demos") == expected
        assert expected.casefold() in addon._search_words("Brush Demos")
        assert 'brush demos' in addon._search_words("Brush Demos")
        grab('tabs_'+language)
    assert bpy.ops.preferences.addon_disable(module="ntab_shelf")=={'FINISHED'}
    assert bpy.app.translations.pgettext_iface("NTab Shelf")=="NTab Shelf"
    print("PASS: locale switching, custom translated tab and panel, native add-on translation, aliases, pins, jump, unload",flush=True)


runner=steps()


def run():
    try:
        return next(runner)
    except StopIteration:
        pass
    except Exception:
        traceback.print_exc()
    bpy.app.translations.unregister("sample_test_only")
    bpy.utils.unregister_class(TEST_PT_demo)
    bpy.ops.wm.quit_blender()


bpy.app.timers.register(run,first_interval=.55)
