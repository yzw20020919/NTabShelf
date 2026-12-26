# 在独立配置下测试

`check_ui.py` 会在空白场景注册示例面板，并从 `dist/` 安装当前源码构建出的插件包。它会模拟按键和鼠标输入，验证搜索、分组、临时切换、原始显示条件、嵌套面板、动态添加与移除、恢复及停用。结束后，测试窗口会自动退出。

`check_preferences.py` 在两个独立的后台进程中保存和读取测试偏好设置，验证重启后的固定组和显示模式。请先运行界面测试。

## Windows PowerShell

在仓库根目录打开新的 PowerShell 窗口。将 `$blender` 设置为自己的 Blender 可执行文件路径。下面的环境变量仅影响当前终端及其子进程，测试完成后关闭该终端即可。

```powershell
$blender = "blender.exe"
python build.py
$d = (Resolve-Path -LiteralPath ".\tests").Path
$env:BLENDER_USER_RESOURCES = "$d\sandbox"
$env:BLENDER_USER_CONFIG = "$d\sandbox\config"
$env:BLENDER_USER_SCRIPTS = "$d\sandbox\scripts"
$env:BLENDER_USER_EXTENSIONS = "$d\sandbox\extensions"
$env:TEMP = "$d\sandbox"
$env:TMP = "$d\sandbox"
New-Item -ItemType Directory -Force -Path $env:TEMP | Out-Null
& $blender --factory-startup --enable-event-simulate -p 50 50 1200 860 --python-exit-code 1 --python "$d\check_ui.py"
& $blender --background --factory-startup --python-exit-code 1 --python "$d\check_preferences.py"
& $blender --background --python-exit-code 1 --python "$d\check_preferences.py"
```

检查每个进程是否输出 `PASS`。界面测试会在 `tests/` 生成截图，依赖默认布局、缩放和固定窗口大小。如果鼠标点击未命中搜索框，请先检查 `query.png` 中的控件位置。
