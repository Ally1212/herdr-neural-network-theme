# 神经网络主题 关于herdr的

**Herdr Neural Network Theme · 作者 ziheng**

这套原生 Herdr 主题基于作者正在使用的 `main-workspace-top` 布局。顶部工作区切换器控制任务范围，侧栏按优先级或项目分组。任务、标签页和终端标题栏用同一套神经信号图显示状态，窗口沿用 Tokyo Night Storm 配色和玻璃背景。

| 运行中 | 待处理 | 已完成 | 就绪 | 未知 |
| --- | --- | --- | --- | --- |
| ![运行中](current/mods/ziheng-current-status/media/dark-working.webp) | ![待处理](current/mods/ziheng-current-status/media/dark-blocked.webp) | ![已完成](current/mods/ziheng-current-status/media/dark-done.png) | ![就绪](current/mods/ziheng-current-status/media/dark-idle.png) | ![未知](current/mods/ziheng-current-status/media/dark-unknown.png) |

## 安装

需要 Herdr App **0.1.18** 和 Python 3。已在 macOS 验证，其他平台的原生窗口效果待实测。

```sh
git clone https://github.com/Ally1212/herdr-neural-network-theme.git
cd herdr-neural-network-theme
./install.sh --switch
```

`./install.sh` 仅安装。`--switch` 会切换到 `ziheng-current`，并等待 Herdr 报告加载成功。安装器支持 `HERDR_APP_HOME`，覆盖同名文件前会备份到配置目录的 `backups/neural-network-theme-*`。

## 功能

- **工作区选择**支持搜索、键盘导航与新建。选择全部时，任务范围扩大到所有工作区，终端保持当前工作区。
- **任务侧栏**支持折叠分组、固定、跳转和子智能体。运行与待处理状态带动画，排序菜单可暂停。
- **终端工作区**保留标签、分屏标题、Files/Changes 面板和状态栏。Codex 待回答提示根据当前屏幕识别，依赖 Codex 的屏幕格式。

主题包包含 7 个原生模块和亮暗两套状态资源，使用 Herdr 的标准终端菜单。私人工作区映射、聊天扩展、会话及机器数据留在本机。

## 更新与回退

从作者本机更新主题包，或检测已导出文件与当前配置的差异。

```sh
python3 scripts/sync-current.py
python3 scripts/sync-current.py --check
python3 scripts/check-package.py
```

同步器从 `main-workspace-top` 和指定模块读取视觉配置。它改写模块名和本机绝对路径，保留实际侧栏宽度、主题和字体设置。使用 `--home` 指定其他源目录。

切回 Herdr 默认布局。

```sh
herdr-app do layout.switch '{"name":"main"}'
```

界面模块派生自 Herdr App。许可见 [LICENSE](LICENSE) 与 [NOTICE](NOTICE)。
