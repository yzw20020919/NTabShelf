# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender UI translations. Never translate IDs, group data or file paths."""
import gettext
import locale
import os
import sys
from functools import lru_cache
from pathlib import Path

import bpy

CTX = "NTabShelf"
_LANGS = ("zh_HANS", "zh_HANT", "ja_JP", "ko_KR", "de_DE", "es", "fr_FR", "ru_RU", "pt_BR")

# English source followed by one column per language in _LANGS.
_MESSAGES = """
NTab Shelf|插件架|外掛架|タブシェルフ|탭 선반|NTab Shelf|NTab Shelf|NTab Shelf|NTab Shelf|NTab Shelf
Organize sidebar tabs and manage installed add-ons|整理侧栏标签，管理已安装的插件|整理側欄分頁，管理已安裝的外掛|サイドバーのタブとアドオンを管理|사이드바 탭과 애드온 관리|Seitenleisten-Tabs und Add-ons verwalten|Organizar pestañas y gestionar complementos|Gérer les onglets et les extensions|Управление вкладками и аддонами|Organizar abas e gerenciar complementos
3D View > NTab Shelf / Ctrl Alt N|3D 视图 > 插件架 / Ctrl Alt N|3D 視圖 > 外掛架 / Ctrl Alt N|3D ビュー > タブシェルフ / Ctrl Alt N|3D 뷰 > 탭 선반 / Ctrl Alt N|3D-Ansicht > NTab Shelf / Ctrl Alt N|Vista 3D > NTab Shelf / Ctrl Alt N|Vue 3D > NTab Shelf / Ctrl Alt N|3D-вид > NTab Shelf / Ctrl Alt N|Vista 3D > NTab Shelf / Ctrl Alt N
Favorites|常用|常用|お気に入り|즐겨찾기|Favoriten|Favoritos|Favoris|Избранное|Favoritos
Compact|精简|精簡|コンパクト|간단히|Kompakt|Compacto|Compact|Компактно|Compacto
Show All|全部显示|全部顯示|すべて表示|모두 표시|Alle zeigen|Ver todo|Tout voir|Все|Ver tudo
Keep built-in tabs, pinned tabs and one temporary tab|保留内置标签、固定项和一个临时标签|保留內建分頁、釘選項目和一個暫時分頁|標準タブと固定タブに加え、一時タブを1つ表示します|기본 탭, 고정 탭과 임시 탭 하나를 표시합니다|Standard-Tabs, angeheftete Tabs und einen temporären Tab anzeigen|Mostrar pestañas integradas, fijadas y una temporal|Afficher les onglets intégrés, épinglés et un onglet temporaire|Показать встроенные, закреплённые и одну временную вкладку|Mostrar abas nativas, fixadas e uma temporária
Restore all tabs without losing pins|恢复所有标签，保留固定记录|還原所有分頁，保留釘選記錄|固定を維持したまますべてのタブを復元します|고정 상태를 유지하고 모든 탭을 복원합니다|Alle Tabs einblenden und Pins behalten|Restaurar todas las pestañas y conservar las fijadas|Rétablir les onglets sans perdre les épingles|Показать все вкладки, сохранив закрепления|Restaurar todas as abas mantendo as fixadas
Manage Tabs|管理侧栏标签|管理側欄分頁|タブを管理|탭 관리|Tabs verwalten|Gestionar pestañas|Gérer les onglets|Управление вкладками|Gerenciar abas
Refresh|刷新|重新整理|更新|새로 고침|Aktualisieren|Actualizar|Actualiser|Обновить|Atualizar
Refresh the list|刷新列表|重新整理清單|一覧を更新|목록 새로 고침|Liste aktualisieren|Actualizar lista|Actualiser la liste|Обновить список|Atualizar lista
Pin|固定到当前组|釘選至目前群組|グループに固定|현재 그룹에 고정|In Gruppe anheften|Fijar al grupo|Épingler au groupe|Закрепить в группе|Fixar no grupo
Unpin|取消固定|取消釘選|固定を解除|고정 해제|Lösen|Desfijar|Détacher|Открепить|Desafixar
Close|收起|收合|閉じる|닫기|Schließen|Cerrar|Fermer|Закрыть|Fechar
Close temporary tab|收起临时标签|關閉暫時分頁|一時タブを閉じる|임시 탭 닫기|Temporären Tab schließen|Cerrar pestaña temporal|Fermer l’onglet temporaire|Закрыть временную вкладку|Fechar aba temporária
Switch Group|切换固定组|切換群組|グループ切り替え|그룹 전환|Gruppe wechseln|Cambiar grupo|Changer de groupe|Смена группы|Trocar grupo
Switch group and use compact mode|切换到该组并进入精简模式|切換群組並進入精簡模式|グループを切り替えコンパクト表示にします|그룹을 바꾸고 간단히 표시합니다|Gruppe wechseln und Kompaktmodus verwenden|Cambiar grupo y activar modo compacto|Changer de groupe et passer en mode compact|Сменить группу и включить компактный режим|Trocar grupo e usar modo compacto
Add-ons refreshed|已刷新插件列表|已重新整理外掛清單|アドオン一覧を更新しました|애드온 목록 새로 고침 완료|Add-ons aktualisiert|Complementos actualizados|Extensions actualisées|Список аддонов обновлён|Complementos atualizados
Add-on Tabs|插件标签|外掛分頁|アドオンのタブ|애드온 탭|Add-on-Tabs|Pestañas de complementos|Onglets des extensions|Вкладки аддонов|Abas de complementos
New Group|新建固定组|新增群組|新規グループ|새 그룹|Neue Gruppe|Nuevo grupo|Nouveau groupe|Новая группа|Novo grupo
Create a group of pinned tabs|新建一组固定标签|建立釘選分頁群組|固定タブのグループを作成|고정 탭 그룹 만들기|Gruppe für angeheftete Tabs erstellen|Crear grupo de pestañas fijadas|Créer un groupe d’onglets épinglés|Создать группу закреплённых вкладок|Criar grupo de abas fixadas
Group Name|组名|群組名稱|グループ名|그룹 이름|Gruppenname|Nombre del grupo|Nom du groupe|Имя группы|Nome do grupo
Copy current pins|复制当前组的固定项|複製目前群組的釘選項目|現在の固定タブをコピー|현재 고정 탭 복사|Aktuelle Pins kopieren|Copiar pestañas fijadas|Copier les épingles|Скопировать закрепления|Copiar abas fixadas
Enter a unique group name|请输入不重复的组名|請輸入未使用的群組名稱|別のグループ名を入力してください|다른 그룹 이름을 입력하세요|Freien Gruppennamen eingeben|Escribe un nombre único|Saisissez un nom unique|Введите уникальное имя группы|Digite um nome exclusivo
Delete Group|删除当前固定组|刪除群組|グループを削除|그룹 삭제|Gruppe löschen|Eliminar grupo|Supprimer le groupe|Удалить группу|Excluir grupo
Remove this group and its pins only|只删除此组和组内固定记录，保留插件|僅刪除此群組及釘選紀錄，保留外掛|このグループと固定設定のみを削除|그룹과 고정 기록만 삭제합니다|Nur diese Gruppe und ihre Pins löschen|Eliminar solo el grupo y sus fijaciones|Supprimer seulement ce groupe et ses épingles|Удалить только группу и её закрепления|Excluir apenas o grupo e suas fixações
Open NTab Shelf|打开插件架|開啟外掛架|タブシェルフを開く|탭 선반 열기|NTab Shelf öffnen|Abrir NTab Shelf|Ouvrir NTab Shelf|Открыть NTab Shelf|Abrir NTab Shelf
Open original tab|打开原始标签|開啟原始分頁|元のタブを開く|원래 탭 열기|Original-Tab öffnen|Abrir pestaña original|Ouvrir l’onglet d’origine|Открыть исходную вкладку|Abrir aba original
Tab unavailable. Refresh the list.|此标签不可用，请刷新|此分頁無法使用，請重新整理|タブがありません。一覧を更新してください|탭이 없습니다. 목록을 새로 고치세요|Tab nicht verfügbar. Liste aktualisieren.|Pestaña no disponible. Actualiza la lista.|Onglet indisponible. Actualisez la liste.|Вкладка недоступна. Обновите список.|Aba indisponível. Atualize a lista.
Search Tabs|搜索插件标签|搜尋外掛分頁|タブを検索|탭 검색|Tabs suchen|Buscar pestañas|Rechercher un onglet|Поиск вкладок|Buscar abas
Search tabs by name (Ctrl Alt N)|按名称搜索插件标签（Ctrl Alt N）|依名稱搜尋分頁（Ctrl Alt N）|タブ名で検索（Ctrl Alt N）|탭 이름 검색 (Ctrl Alt N)|Nach Tab-Namen suchen (Strg Alt N)|Buscar pestañas por nombre (Ctrl Alt N)|Chercher par nom (Ctrl Alt N)|Поиск по имени (Ctrl Alt N)|Buscar pelo nome (Ctrl Alt N)
Back to Tabs|返回标签|返回分頁|タブに戻る|탭으로|Zurück|Volver|Retour|Назад|Voltar
pinned|个固定|個已釘選|個固定|개 고정됨|fixiert|fijadas|épinglés|закреплено|fixadas
Search tabs or panels|搜索标签或面板|搜尋分頁或面板|タブ・パネルを検索|탭 또는 패널 검색|Tabs oder Panels suchen|Buscar pestañas o paneles|Chercher onglets ou panneaux|Поиск вкладок и панелей|Buscar abas ou painéis
Unavailable|暂不可见|暫時無法顯示|表示できません|표시할 수 없음|Nicht verfügbar|No disponible|Indisponible|Недоступно|Indisponível
Check the mode and selection|请检查当前模式和选中对象|請檢查目前模式和選取的物件|モードと選択を確認してください|모드와 선택 항목을 확인하세요|Modus und Auswahl prüfen|Comprueba el modo y la selección|Vérifiez le mode et la sélection|Проверьте режим и выделение|Confira o modo e a seleção
Marked tabs are unchanged|警告标记的标签保留原样|有警告標記的分頁保持原樣|印のあるタブは変更されません|표시된 탭은 변경되지 않습니다|Markierte Tabs bleiben unverändert|Las pestañas marcadas no cambian|Onglets marqués inchangés|Отмеченные вкладки не изменены|Abas marcadas sem alteração
No matching tabs|没有匹配的标签|找不到相符的分頁|一致するタブなし|일치하는 탭 없음|Keine passenden Tabs|Sin coincidencias|Aucun résultat|Вкладки не найдены|Nenhuma aba encontrada
No add-on tabs|暂无独立插件标签|目前沒有外掛分頁|アドオンタブなし|애드온 탭 없음|Keine Add-on-Tabs|No hay pestañas|Aucun onglet|Нет вкладок аддонов|Nenhuma aba
Temporary|临时打开|暫時開啟|一時表示|임시 탭|Temporär|Temporal|Temporaire|Временная|Temporária
Pinned|已固定|已釘選|固定済み|고정됨|Angeheftet|Fijadas|Épinglés|Закреплённые|Fixadas
Click a name to open it. Pin to keep it.|点名称打开，点图钉固定|點名稱開啟，點圖釘釘選|名前で開く、ピンで固定|이름을 눌러 열고 핀으로 고정하세요|Zum Öffnen Namen anklicken. Mit Pin anheften.|Pulsa un nombre para abrirlo y la chincheta para fijarlo.|Cliquez sur le nom pour ouvrir, sur l’épingle pour garder.|Нажмите на имя, чтобы открыть, или на булавку, чтобы закрепить.|Clique no nome para abrir e no alfinete para fixar.
Add-ons|插件管理|外掛管理|アドオン|애드온|Add-ons|Complementos|Extensions|Аддоны|Add-ons
Switch between tabs and add-ons|在插件管理和标签整理之间切换|切換分頁與外掛管理|タブとアドオン管理を切り替える|탭과 애드온 관리 전환|Zwischen Tabs und Add-ons wechseln|Cambiar entre pestañas y complementos|Basculer entre onglets et extensions|Переключить вкладки и аддоны|Alternar entre abas e complementos
Add-on Details|插件详情|外掛詳細資訊|アドオン詳細|애드온 정보|Add-on-Details|Detalles del complemento|Détails de l’extension|Сведения об аддоне|Detalhes do complemento
Show version, module and location|查看版本、模块名和安装位置|檢視版本、模組名稱與安裝位置|バージョン、モジュール、パスを表示|버전, 모듈, 경로 보기|Version, Modul und Pfad anzeigen|Ver versión, módulo y ubicación|Afficher version, module et emplacement|Показать версию, модуль и путь|Mostrar versão, módulo e local
Toggle Add-on|切换插件状态|切換外掛狀態|アドオンを切り替える|애드온 전환|Add-on umschalten|Alternar complemento|Activer ou désactiver|Переключить аддон|Alternar complemento
Enable|启用|啟用|有効化|켜기|Aktivieren|Activar|Activer|Включить|Ativar
Disable|停用|停用|無効化|끄기|Deaktivieren|Desactivar|Désactiver|Выключить|Desativar
Disable without deleting files|停用整个插件，保留安装文件|停用外掛但保留安裝檔案|ファイルを残して無効化|파일을 유지하고 비활성화|Deaktivieren und Dateien behalten|Desactivar sin borrar archivos|Désactiver sans effacer les fichiers|Отключить без удаления файлов|Desativar sem excluir arquivos
Add-on unavailable or protected|插件不可用或受到保护|外掛無法使用或受到保護|アドオンが利用不可または保護されています|사용 불가 또는 보호된 애드온|Add-on nicht verfügbar oder geschützt|Complemento no disponible o protegido|Extension indisponible ou protégée|Аддон недоступен или защищён|Complemento indisponível ou protegido
No change. Check compatibility and dependencies.|插件状态未改变，请检查兼容性和依赖|狀態未變更，請檢查相容性和相依項目|変更なし。互換性と依存関係を確認してください|호환성과 종속성을 확인하세요|Keine Änderung. Kompatibilität und Abhängigkeiten prüfen.|Sin cambios. Revisa la compatibilidad y las dependencias.|Aucun changement. Vérifiez la compatibilité et les dépendances.|Без изменений. Проверьте совместимость и зависимости.|Sem alterações. Verifique compatibilidade e dependências.
All|全部|全部|すべて|전체|Alle|Todos|Tout|Все|Todos
Enabled|已启用|已啟用|有効|켜짐|Aktiv|Activos|Actives|Вкл.|Ativos
Disabled|已停用|已停用|無効|꺼짐|Inaktiv|Inactivos|Inactives|Выкл.|Inativos
Uninstall Add-on|卸载插件|解除安裝外掛|アドオンを削除|애드온 제거|Add-on deinstallieren|Desinstalar complemento|Désinstaller l’extension|Удалить аддон|Desinstalar complemento
Review the installation path before removing files|卸载前确认插件名称和安装位置|解除安裝前確認名稱及位置|削除前にインストール先を確認|제거 전 설치 경로 확인|Vor dem Entfernen den Pfad prüfen|Revisar ubicación antes de eliminar|Vérifier l’emplacement avant suppression|Проверить путь перед удалением|Verificar local antes de remover
Only verified user add-ons can be removed|只能卸载位置已确认的用户插件|僅能移除已確認位置的使用者外掛|場所を確認できるユーザーアドオンのみ削除可能です|위치가 확인된 사용자 애드온만 삭제할 수 있습니다|Nur Benutzer-Add-ons mit geprüftem Pfad können entfernt werden|Solo se pueden quitar complementos de usuario con ruta verificada|Seules les extensions utilisateur au chemin vérifié peuvent être supprimées|Можно удалить только пользовательские аддоны с проверенным путём|Só é possível remover complementos do usuário com caminho verificado
Uninstall|卸载|解除安裝|削除|제거|Deinstallieren|Desinstalar|Désinstaller|Удалить|Desinstalar
The file or folder above will be permanently deleted.|将永久删除上面的文件或整个插件目录，无法撤销。|將永久刪除上方檔案或整個資料夾，無法復原。|上記のファイルまたはフォルダーを完全に削除します。元に戻せません。|위 파일 또는 폴더 전체가 영구 삭제됩니다.|Die Datei oder der Ordner oben wird endgültig gelöscht.|El archivo o la carpeta se eliminará de forma permanente.|Le fichier ou dossier ci-dessus sera supprimé définitivement.|Указанный файл или папка будут удалены безвозвратно.|O arquivo ou a pasta acima será excluído permanentemente.
To keep the files, cancel and choose Disable.|只想暂时关闭？请取消并选择「停用」。|若要保留檔案，請取消並選擇「停用」。|ファイルを残すにはキャンセルして「無効化」を選んでください。|파일을 유지하려면 취소하고 끄기를 선택하세요.|Um Dateien zu behalten, abbrechen und „Deaktivieren“ wählen.|Para conservar los archivos, cancela y elige Desactivar.|Pour conserver les fichiers, annulez et choisissez Désactiver.|Чтобы сохранить файлы, отмените и выберите «Выключить».|Para manter os arquivos, cancele e escolha Desativar.
Confirmation expired. Refresh and try again.|确认已失效，请刷新后重试|確認已失效，請重新整理後再試|確認が無効です。更新して再試行してください|확인이 만료되었습니다. 새로 고친 후 다시 시도하세요.|Bestätigung abgelaufen. Aktualisieren und erneut versuchen.|Confirmación caducada. Actualiza y vuelve a intentarlo.|Confirmation expirée. Actualisez et réessayez.|Подтверждение устарело. Обновите список и повторите.|Confirmação expirada. Atualize e tente novamente.
Removal incomplete. Check permissions or restart Blender.|卸载未完成，请检查权限或重启 Blender|移除未完成，請檢查權限或重新啟動 Blender|削除未完了。権限を確認するか Blender を再起動してください|제거 미완료. 권한을 확인하거나 Blender를 다시 시작하세요.|Entfernung unvollständig. Rechte prüfen oder Blender neu starten.|No se completó la eliminación. Revisa los permisos o reinicia Blender.|Suppression incomplète. Vérifiez les droits ou redémarrez Blender.|Удаление не завершено. Проверьте права или перезапустите Blender.|Remoção incompleta. Verifique as permissões ou reinicie o Blender.
Uninstalled|已卸载|已移除|削除済み|제거됨|Deinstalliert|Desinstalado|Désinstallée|Удалено|Desinstalado
Legacy Add-on|传统插件|傳統外掛|従来のアドオン|기존 애드온|Klassisches Add-on|Complemento clásico|Extension classique|Старый формат|Complemento clássico
Extension|扩展插件|擴充套件|拡張機能|확장|Erweiterung|Extensión|Extension|Расширение|Extensão
Built-in or other|内置及其他|內建及其他|標準・その他|기본 및 기타|Integriert und andere|Integrados y otros|Intégrées et autres|Встроенные и другие|Nativos e outros
Manage NTab Shelf in Preferences|请在偏好设置中管理插件架|請在偏好設定中管理外掛架|タブシェルフはプリファレンスから管理します|환경 설정에서 탭 선반을 관리하세요|NTab Shelf in Einstellungen verwalten|Gestiona NTab Shelf en Preferencias|Gérez NTab Shelf dans les préférences|Управление NTab Shelf в настройках|Gerencie o NTab Shelf nas preferências
Removal unavailable here|此位置不支持快速卸载|此位置無法快速移除|ここでは削除できません|여기서 제거할 수 없습니다|Hier nicht entfernbar|No se puede quitar aquí|Suppression indisponible ici|Здесь удалить нельзя|Não é possível remover aqui
Install from Disk|从磁盘安装|從磁碟安裝|ディスクからインストール|디스크에서 설치|Von Festplatte installieren|Instalar desde disco|Installer depuis le disque|Установить с диска|Instalar do disco
Name, module, tab or author|插件名、模块、标签或作者|外掛名稱、模組、分頁或作者|名前・モジュール・タブ・作者|이름, 모듈, 탭 또는 작성자|Name, Modul, Tab oder Autor|Nombre, módulo, pestaña o autor|Nom, module, onglet ou auteur|Имя, модуль, вкладка, автор|Nome, módulo, aba ou autor
No matching add-ons|没有符合条件的插件|沒有符合條件的外掛|該当するアドオンなし|일치하는 애드온 없음|Keine passenden Add-ons|Sin resultados|Aucun résultat|Аддоны не найдены|Nenhum resultado
User Add-ons|用户插件|使用者外掛|ユーザー|사용자 애드온|Eigene Add-ons|Del usuario|Personnelles|Пользовательские|Do usuário
Click a name for details. Disabling keeps files.|点名称看详情，停用保留文件|點名稱看詳細資訊，停用保留檔案|名前で詳細を表示。無効化してもファイルは残ります。|이름을 눌러 정보를 확인하세요. 꺼도 파일은 유지됩니다.|Klick auf den Namen zeigt Details. Deaktivieren behält Dateien.|Pulsa el nombre para ver detalles. Desactivar conserva archivos.|Cliquez sur le nom pour les détails. Désactiver conserve les fichiers.|Нажмите на имя для сведений. Отключение сохраняет файлы.|Clique no nome para detalhes. Desativar mantém os arquivos.
"""


def _system_language():
    """Blender can report the untranslated C locale even in automatic mode."""
    code = ""
    if sys.platform == "win32":
        try:
            import ctypes
            code = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), "")
        except (AttributeError, OSError):
            pass
    code = code or locale.getlocale()[0] or os.environ.get("LANG", "")
    code = code.split(".")[0].replace("-", "_")
    if code.startswith("zh"):
        return "zh_HANT" if code.split("_")[-1].upper() in {"TW", "HK", "MO", "HANT"} else "zh_HANS"
    lang = code.split("_")[0]
    return next((loc for loc in _LANGS if loc.split("_")[0] == lang), code)


def _catalogs():
    result = {language: {} for language in _LANGS}
    for line in _MESSAGES.strip().splitlines():
        key, *labels = line.split("|")
        for language, value in zip(_LANGS, labels, strict=True):
            data = result[language]
            data[CTX, key] = value
            # Tab category and add-on metadata do not use the panel context.
            if "NTab Shelf" in key or key == "Organize sidebar tabs and manage installed add-ons":
                data["*", key] = value
    result["pt_PT"] = result["pt_BR"]
    system = _system_language()
    if system in result:
        result["C"] = result[system]
    return result


def language_key():
    view = bpy.context.preferences.view
    return bpy.app.translations.locale, view.use_translate_interface


@lru_cache(maxsize=1)
def _system_messages():
    # Read Blender's own compiled translations only for the fallback case.
    code = _system_language()
    for folder in (code, code.split("_")[0]):
        if not folder or not folder.replace("_", "").isalnum():
            continue
        for resource in ('LOCAL', 'SYSTEM'):
            root = bpy.utils.resource_path(resource)
            if not root:
                continue
            path = Path(root) / "datafiles" / "locale" / folder / "LC_MESSAGES" / "blender.mo"
            try:
                with path.open("rb") as stream:
                    return gettext.GNUTranslations(stream)
            except (OSError, ValueError):
                continue
    return gettext.NullTranslations()


def T(message):
    tr = bpy.app.translations.pgettext_iface
    value = tr(message, CTX)
    return value if value != message else tr(message)


def tip(message):
    tr = bpy.app.translations.pgettext_tip
    value = tr(message, CTX)
    return value if value != message else tr(message)


def translated(name, context=None):
    """Use translations registered by Blender or the add-on, never guess names."""
    if not name:
        return name
    tr = bpy.app.translations.pgettext_iface
    custom = context if isinstance(context, tuple) else (context,)
    contexts = (*custom, "*", "Preferences", "Operator", "View3D")
    for ctx in contexts:
        if ctx:
            value = tr(name, ctx)
            if value and value != name:
                return value
    if language_key() == ("C", True):
        messages = _system_messages()
        for ctx in contexts:
            if ctx:
                value = messages.gettext(name) if ctx == "*" else messages.pgettext(ctx, name)
                if value and value != name:
                    return value
    return name


def tab_name(name):
    return translated(name, _tab_contexts.get(name))


_tab_contexts = {}


def index_tabs(tabs):
    # Save context IDs even when the current language has no translation.
    # A new locale may supply a translation on the very next redraw.
    _tab_contexts.clear()
    for name, roots in tabs.items():
        contexts = (getattr(cls, 'bl_translation_context', None) for cls in roots)
        _tab_contexts[name] = tuple(dict.fromkeys(c for c in contexts if c and c != "*"))


def register():
    bpy.app.translations.register(__name__, _catalogs())


def unregister():
    _tab_contexts.clear()
    _system_messages.cache_clear()
    bpy.app.translations.unregister(__name__)
