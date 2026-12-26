# 插件架 · NTab Shelf

把常用的 Blender 侧栏标签固定在手边，偶尔才用的按 **Ctrl + Alt + N** 搜索打开。需要安装、启用、停用或卸载插件时，直接在同一个面板切换到「插件管理」。

**[下载 Blender 安装包 v1.1.1](https://github.com/yzw20020919/NTabShelf/releases/download/v1.1.1/ntab_shelf-1.1.1-GPL.zip)** · [更新说明](https://github.com/yzw20020919/NTabShelf/releases/tag/v1.1.1) · [使用指南](docs/usage.md) · [English](#english) · [反馈问题](https://github.com/yzw20020919/NTabShelf/issues)

| 固定和搜索标签 | 管理已安装的插件 |
| --- | --- |
| [![标签列表中固定 UV 和网格工具，临时打开动作库](https://github.com/yzw20020919/NTabShelf/releases/download/v1.1.1/preview-tabs.png)](https://github.com/yzw20020919/NTabShelf/releases/download/v1.1.1/preview-tabs.png) | [![在侧栏搜索插件、筛选状态和切换启用状态](https://github.com/yzw20020919/NTabShelf/releases/download/v1.1.1/preview-zh.png)](https://github.com/yzw20020919/NTabShelf/releases/download/v1.1.1/preview-zh.png) |

*点击截图查看大图。截图使用示例插件。*

## 安装和升级

1. 下载 [ntab_shelf-1.1.1-GPL.zip](https://github.com/yzw20020919/NTabShelf/releases/download/v1.1.1/ntab_shelf-1.1.1-GPL.zip)，无需解压。GitHub 自动生成的 `Source code` 压缩包供开发使用。
2. 打开 Blender 的「编辑 → 偏好设置 → 插件」，在右上角菜单选择「从磁盘安装」，选中 ZIP 并启用 **NTab Shelf**。升级时先保存偏好设置，允许覆盖旧版同名插件，安装后重启 Blender。
3. 在 3D 视图顶部点「插件架」，或按 **N** 后选择右侧的「插件架」。默认使用精简模式。点「全部显示」可恢复原有标签。

## 常用操作

| 目标 | 操作 |
| --- | --- |
| 打开一个工具 | 按 **Ctrl + Alt + N** 搜索标签并回车，或在侧栏搜索标签名和面板名 |
| 保留常用标签 | 点图钉固定。未固定的标签共用一个临时位置，打开下一个时上一个会自动收起 |
| 切换工作内容 | 点组名旁的 **＋** 新建固定组。组和固定项保存在 Blender 偏好设置中 |
| 管理插件 | 点「插件管理」，按名称、模块、作者或本次会话识别过的标签搜索。点击名称查看版本和位置 |
| 安装或移除 | 「从磁盘安装」支持传统插件的 `.py`、`.zip` 和扩展 ZIP。停用会保留文件，确认卸载会删除文件或插件目录 |
| 找到新装的工具 | 启用后通常约 3 秒自动识别，也可以点刷新。没有独立标签的插件仍可在「插件管理」中查看 |

## 界面语言

插件架跟随 Blender 的界面语言。「自动」随系统语言变化。支持简体中文、繁体中文、英语、日语、韩语、德语、西班牙语、法语、俄语和葡萄牙语。请在「偏好设置 → 界面 → 翻译」中开启相应的界面和工具提示翻译。

标签和插件名称使用 Blender 或插件已注册的译名，原名和译名都能搜索。缺少译名时显示原名。自建组名、模块名、路径和第三方插件内部界面保持原样。翻译在本地完成。

## 兼容性和限制

- 声明的最低版本为 Blender **5.1.0**。v1.1.1 已在 Windows 的 Blender **5.3.0** 测试，其他版本和平台尚未验证。
- 只整理 3D 视图 N 侧栏的独立第三方标签。同名标签合并管理。原插件对选择对象和模式的要求仍然生效。
- 精简模式可能重新注册部分面板和子面板，影响排序或折叠状态。若遇到冲突，先切回「全部显示」，必要时停用插件架并重启 Blender。
- 只安装可信来源的插件。卸载前请核对目标路径，场景撤销无法恢复文件。插件架自身、系统插件和无法核实路径的项目不提供快速卸载。

## 从源码构建

在仓库根目录运行 `python build.py`，即可在 `dist/` 生成安装包。构建只依赖 Python 3 标准库，包含四个 Python 模块、许可全文和使用指南。参见[测试说明](tests/README.md)和[版本记录](RELEASES.md)。

## English

NTab Shelf organizes third-party tabs in the 3D Viewport sidebar. Pin tabs in groups, press **Ctrl + Alt + N** to open a tab, or switch to **Add-ons** to install, enable, disable and uninstall add-ons. It follows Blender’s interface language and searches both original and translated names.

Install the [add-on ZIP](https://github.com/yzw20020919/NTabShelf/releases/download/v1.1.1/ntab_shelf-1.1.1-GPL.zip) via **Edit → Preferences → Add-ons → Install from Disk**, then enable **NTab Shelf**. Choose **Show All** to restore the original tabs. Disabling keeps files. Confirming an uninstall deletes them. Requires Blender 5.1 or later. This release was tested on Windows with Blender 5.3.0.

[English interface preview](https://github.com/yzw20020919/NTabShelf/releases/download/v1.1.1/preview-en.png) · [Release files and checksums](https://github.com/yzw20020919/NTabShelf/releases/tag/v1.1.1)

## 开源许可

[GNU GPL v3.0 or later](LICENSE) · SPDX `GPL-3.0-or-later`
