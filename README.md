# 插件架 · NTab Shelf

在 Blender 的 3D 视图里，固定常用的 N 面板标签，其他插件用 **Ctrl + Alt + N** 搜索打开。切换工作时，可以把整组标签一起换掉。

**[下载安装包 v1.0.0](https://github.com/yzw20020919/NTabShelf/releases/download/v1.0.0/ntab_shelf-1.0.0-GPL.zip)** · [版本说明](https://github.com/yzw20020919/NTabShelf/releases/tag/v1.0.0) · [反馈问题](https://github.com/yzw20020919/NTabShelf/issues)

![Blender 中的插件架界面，展示固定组、临时标签和搜索框](https://github.com/yzw20020919/NTabShelf/releases/download/v1.0.0/preview.png)

*截图使用示例面板。插件架会根据你已启用的插件生成列表。*

## 安装与第一次使用

1. 下载上方的 `ntab_shelf-1.0.0-GPL.zip`，保持 ZIP 格式。GitHub 的 `Source code` 压缩包供开发使用。
2. 在 Blender 的「编辑 → 偏好设置 → 插件」中，打开右上角菜单，选择「从磁盘安装」，选中 ZIP 并启用「插件架 · NTab Shelf」。
3. 在 3D 视图顶部点击「插件架」，或按 **N** 后在右侧选择「插件架」。默认启用精简模式，原插件仍保持启用。
4. 点击名称打开原面板，点击图钉让它常驻。想恢复全部标签时，点击「全部显示」。

## 日常操作

| 想做的事 | 操作 |
| --- | --- |
| 找到一个插件 | 在 3D 视图按 **Ctrl + Alt + N**，输入标签名并回车。侧栏里的搜索框还支持面板名 |
| 临时用一下工具 | 打开未固定的标签。再打开另一个未固定标签时，上一个会自动收起 |
| 区分建模、绑定和动画工具 | 点组名旁的 **＋** 创建固定组，点组名切换，也可以复制当前组的固定项 |
| 管理新装的插件 | 启用后通常约 3 秒自动识别，也可点击刷新图标 |
| 保留设置 | 组和固定项跟随 Blender 偏好设置保存。关闭自动保存时请手动保存偏好设置 |

## 兼容性和限制

- 传统 Python 插件，声明的最低版本为 Blender 5.1.0。已在 Windows 上的 Blender **5.1.2** 和 **5.3.0** 测试，其他版本和平台尚未验证。界面为中文。
- 只管理 3D 视图 N 侧栏中独立的第三方标签。同名标签合并管理，内置标签及共用内置标签的工具保持原样。
- 工具仍受原插件的对象类型和模式限制。若某个标签打不开，请先检查当前选择和模式。
- 为了隐藏部分面板，插件架会在当前会话中重新注册它们及其子面板。个别面板的顺序或折叠状态可能变化。带自定义注册逻辑的面板可能保留原样。遇到冲突时，先切回「全部显示」，必要时停用插件架并重启 Blender。

## 从源码打包

在仓库根目录用 Python 3 运行 `python build.py`。安装包会写入 `dist/`，内容包括两个 Python 源文件、许可全文和[使用说明](docs/usage.md)。[测试说明](tests/README.md)介绍了独立配置下的界面和重启测试。

## English

NTab Shelf organizes third-party tabs in Blender’s 3D Viewport sidebar. Pin tabs in named groups and open one extra tab at a time with **Ctrl + Alt + N**. The add-on uses a Chinese interface. Install the [release ZIP](https://github.com/yzw20020919/NTabShelf/releases/download/v1.0.0/ntab_shelf-1.0.0-GPL.zip) via **Edit → Preferences → Add-ons → Install from Disk**. Choose **全部显示** to restore all tabs.

## 开源许可

[GNU GPL v3.0 or later](LICENSE) · SPDX `GPL-3.0-or-later`
