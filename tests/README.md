# 在独立配置下测试

先用仓库根目录的 `python build.py` 生成安装包。测试会打开 Blender，使用独立的用户配置和空白场景。界面测试会模拟鼠标和键盘输入，完成后自动退出。请勿在工作中的 Blender 会话或日常配置下运行。

| 脚本 | 验证内容 |
| --- | --- |
| `check_manager.py` | 创建并安装示例单文件、传统 ZIP 和扩展 ZIP，检查筛选、详情、启停、取消卸载、确认卸载、受保护项目和文件选择器 |
| `check_language.py` | 切换十种语言及系统默认值，检查译名、双语搜索、跳转和固定项。使用 Blender 自带的翻译数据 |
| `check_ui.py` | 安装 ZIP，注册示例面板，检查分组、临时切换、显示条件、嵌套面板、动态增减、恢复及停用 |
| `check_preferences.py` | 复用界面测试的安装目录。第一次保存偏好设置，第二次读取并核对固定组、固定项和显示模式 |

## Windows PowerShell

在仓库根目录打开新的 PowerShell 窗口，把 `$blender` 换成 Blender 可执行文件的路径。以下变量只影响该终端和它启动的子进程。每次运行均在 `tests/sandbox/` 下新建一组测试目录。

```powershell
$blender = "blender.exe"
python build.py
if ($LASTEXITCODE -ne 0) { throw "Build failed" }
$d = (Resolve-Path -LiteralPath ".\tests").Path
$run = [guid]::NewGuid().ToString("N")
foreach ($test in "check_manager", "check_language", "check_ui") {
    $root = "$d\sandbox\$run\$test"
    New-Item -ItemType Directory -Path $root -Force | Out-Null
    $env:BLENDER_USER_RESOURCES = $root
    $env:BLENDER_USER_CONFIG = "$root\config"
    $env:BLENDER_USER_SCRIPTS = "$root\scripts"
    $env:BLENDER_USER_EXTENSIONS = "$root\extensions"
    $env:TEMP = $root
    $env:TMP = $root
    & $blender --factory-startup --enable-event-simulate -p 50 50 1200 860 --python-exit-code 1 --python "$d\$test.py"
    if ($LASTEXITCODE -ne 0) { throw "$test failed" }
}
& $blender --background --factory-startup --python-exit-code 1 --python "$d\check_preferences.py"
if ($LASTEXITCODE -ne 0) { throw "Saving preferences failed" }
& $blender --background --python-exit-code 1 --python "$d\check_preferences.py"
```

确认五个进程分别输出 `PASS`，并检查是否有异常堆栈。界面测试依赖默认布局、缩放和窗口大小。若鼠标点击未命中搜索框，请检查 `tests/query.png` 中的控件位置。

`tests/pinned.png`、`tests/management.png` 和 `tests/lang_en_US.png` 分别对应发布页的标签、中文管理和英文管理预览。测试配置、日志和截图均不参与打包。完成后关闭该终端。
