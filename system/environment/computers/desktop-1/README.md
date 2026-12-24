# 台式电脑1

> 当前设备名称：**台式电脑1**。这是本机电脑问题的首读入口。网络、VPN、Codex、CC Switch、Codex++、插件和 Windows 环境相关任务都应先读本文件。

## 当前有效状态

| 项目 | 已核验状态 |
|---|---|
| 操作系统 | Windows 11 Pro，x64，build 26200 |
| 处理器 | Intel Core i5-12600KF |
| 内存 | 约 32 GB |
| 主网络 | 有线网卡；局域网地址不入库 |
| Codex CLI | 0.142.5 |
| Codex 桌面应用 | 26.715.9757.0 x64 |
| CC Switch | 4.0.12；2026-10-16 实机核验 |
| iKuuuVPN | 0.17.5+1；2026-09-07 实测本地代理可访问 GitHub 网页和 API |
| Clash for Windows | 0.20.16.3-ikuuu；持久配置为规则模式，国内域名和中国大陆 IP 直连，GitHub 走主选择组 |
| Clash Verge Rev | 2.5.2；已从 2.3.2 更新，持久运行配置统一为规则模式，活动配置同步为当前可用的 iKuuu 配置 |
| GitHub 推送 | `ai-context` 使用专用 SSH 443 别名、独立密钥和本地代理自动选择；fetch、dry-run push、真实 push 均已验证 |
| Codex++ | 1.2.41；供应商自动切换当前关闭 |
| After Effects | 可脚本操控的是 AE 2023（23.5），在 `F:\AE2023\Adobe After Effects 2023\Support Files\`：`AfterFX.exe -r 脚本.jsx` 带界面执行脚本，`aerender.exe` 命令行渲染；2026-10-31 实测新建工程、导入、改倍速、文字、关键帧、保存、渲染均可用，`-noui` 不执行脚本。E 盘 `Ae2020`、`Ae2024` 只有插件、预设和缓存，不是可执行安装；C 盘另有一个 After Effects 2021（surehand 安装时识别到的是它），平时用的是 F 盘 AE 2023。装了两个 AE MCP，AI 优先用它们，不自己写命令行脚本：① **AE MCP Bridge**（2026-11-04 起）：源码在 `F:\tools\aftereffects-mcp`（链接式安装，2026-11-23 与 GitHub 一致，提交 2ed4265），面板在窗口 → 扩展，监听 `127.0.0.1:7788`，带沙箱，只允许改面板“Use current”指定的那个 aep；Claude Code 注册名 after-effects；2026-11-23 同样接进 Codex（`~/.codex/config.toml` 的 `[mcp_servers.after-effects]`）和 Claude Desktop（`%APPDATA%\Claude\claude_desktop_config.json`），用 `E:\Nodejs\node.exe` 启动；面板显示在监听但连不上时点 Restart；更新：在源码目录走代理 `git fetch` 后 `git pull --ff-only`。② **surehand**（2026-11-23 装，v1.4.1）：程序在 `~/.surehand/ae`（自带 node 在 `~/.surehand/node`），AE 扩展 `%APPDATA%\Adobe\CEP\extensions\com.aemcp`，随 AE 启动，桥接端口 `127.0.0.1:8765`；Claude Code 注册名 surehand-ae（安装器自动注册失败，是手动 `claude mcp add -s user` 加的），Codex、Claude Desktop 由安装器接好；命令行是 `~/.surehand/node/node.exe ~/.surehand/ae/server/surehand-ae.mjs <子命令>`：`update --check` 查新版、`update` 更新、`selftest` 自检、`activity` 看调用记录；扩展声明支持 AE 22 以上，**2026-11-24 重启 AE 后在界面 AE 里连通**（8765 由界面 AE 的 CEP 进程监听）：装完要重启一次 AE 扩展才加载，重启前 `selftest` 报 bridge not reachable、8765 没在监听；重启后跑一次 `selftest` 并把结果改到这里。两个怎么挑、怎么用见[AI 与 AE 协作](../../../../work/domains/design/video/common/ae/ai-ae-collaboration.md) |
| 磁盘状态 | 2026-11-14 新一轮 C/E 保留迁移、F 缓存清理和根目录整理已完成文件与路径复核，C 盘本轮再释放目标已达到，并部署每日只读使用日志；详细净变化、保留项与 GUI 验收边界见[磁盘专文](./disk-cleanup-and-codex-storage.md#2026-11-14-已完成的增长来源处理)。CC Switch 三处主目录及全部工作根的整体离线迁移仍未完成 |
| Codex 会话存储 | 2026-08-31 已完成迁移，2026-09-15 实测 `sessions` 与 `archived_sessions` 均为指向 F 盘的 Junction；会话约 6.29 GiB，数据库留 C 盘。不要再次安排迁移或重启 |

截至 2026-07-23，本机 Codex 活动请求链路为：

```text
Codex -> CC Switch 本地端口 127.0.0.1:15721 -> 当前外部供应商
                  |
                  +-> 外部 HTTPS 按 Clash 规则决定代理路径
```

本地 `127.0.0.1` 已绕过系统代理，Codex 到 CC Switch 的本地通信不经过 Clash。WinHTTP 为直连；Windows 用户代理由 Clash 使用 `127.0.0.1:7890`。

## PPTBox 本地素材库

2026-12-25 核对。台式电脑1 当前使用“十一的PPT素材库”，源文件在 `E:\PPT插件\PPTBox安装包\资源库\十一的PPT素材库\data`。每份素材在独立子目录中，可按文件名找到 PPTX 和同目录的封面预览。F 盘另有同名位置，库切换后以软件当前选中的库和实际文件为准。检索与使用见[模板与组件](../../../../work/domains/design/graphic/ppt/ai-assisted-design/workflow.md#按内容找模板和组件默认)。

## 浏览器调用约定（2026-11-05建委明确要求）

本机所有访问网页、查看在线对话、上传下载和网站验收的浏览器操作，统一通过 `ego-browser` 调用；不再另用Chrome扩展、侧边栏浏览器、Computer Use或独立Playwright/Chromium会话。每次先读已安装技能并运行 `ego-browser skill`，按当前工具指南执行。当前建委指定的技能入口是 `C:/Program Files/Citro Labs/ego lite/Application/0.6.2.7/ego-skills/ego-browser/SKILL.md`；版本目录变化时重新定位当前入口，不机械沿用旧版本路径。

做网站开发、上传、发布和验收，默认给这项工作新建独立 Ego 窗口，后续轮次继续同一个任务窗口。秒哒使用建委已登录的账号配置，先核对项目名、正式域名和任务窗口归属。账号已登录只说明能访问项目，个人窗口是否交给 AI 操作要看当次授权。只有建委明确指向某个已有窗口并要求在那里继续，才接回那个窗口。窗口的数字 ID 可能变化，按名称、归属和项目复核。

2026-11-30 十一创和 2026-12-09 作品集验收都要求另开任务窗口。反向对照 2026-11-05 的登录交接，当时建委点名“秒哒登录”空间并要求在那里继续，适用明确交接已有窗口的例外。收到“已登录”“交还”时，接回本单已创建并交给建委登录的窗口。保持个人标签和登录资料，遇到接管或连接中断按 Ego 技能交接。

此约定只管浏览器通道。普通本地文件校验、无UI的类型检查和纯HTTP接口诊断仍按任务正常执行；一旦需要真实网页操作与可视验收，就回到上述Ego空间。来源为建委本次明确要求与标注截图；已实际接管其指定空间并读到建委网站项目。

## 仓库升级提醒

2026-11-13 起，本机按[进化机制第六节](../../../repository/evolution.md#六仓库什么时候该升级看内容量不看日期)提醒建委升级仓库：

| 工具 | 怎么提醒 |
|---|---|
| Claude Code（VS Code 插件） | `~/.claude/settings.json` 的 `hooks.SessionStart` 在每次开新对话时运行 `python -B "C:/Users/Administrator/Documents/ai-context/system/repository/maintenance/evolution-status.py" --hook 2>/dev/null \|\| true`。不到期时没有任何输出；到期时把原因放进对话上下文，AI 在每次回复末尾提醒建委，直到升级完成 |
| Codex（ChatGPT 桌面版） | 没有配会话开始钩子。`~/.codex/AGENTS.md` 写了：处理建委的仓库任务时，读完 AGENTS 后运行同一个脚本（不带 `--hook`） |
| 其他工具 | 按根目录 AGENTS 第 4 步自己运行脚本，不能运行就按第六节自己数 |

改设置前的备份是 `~/.claude/settings.json.bak-20261113`。换供应商、重装插件之后，在 Claude Code 里打开 `/hooks` 看这一条还在不在；不在就照上表补回，补完用 `echo '{}' | 上面的命令` 试一次，退出码为 0 即可。

## 言剪 AI 项目工作位置

2026-10-01 建委指定唯一根目录 `F:\桌面文件\言剪AI归档版`，后续源码、增量包、测试和临时文件全部在其内，先读根 AGENTS 与开始查看。本机 Codex 全局规则已经固定此入口；旧对话路径只保留兼容导航，不能在其旁边重建一套代码。版本和同步边界以[项目入口](../../../../work/projects/yancut-ai/README.md#本机源码与交接入口)为准；Codex 会话数据库与软件环境不随项目迁移。

## 2026-07-23 已修复

- 找到 Codex 频繁压缩的直接原因：自定义插件持久化脚本每 3 秒强制写入 `model_context_window = 128000` 和 `model_auto_compact_token_limit = 64000`。
- 已从 `%USERPROFILE%/.codex/plugin-persistence-guard.ps1` 删除这两个强制项，并重启该脚本自身；没有重启 Codex、CC Switch 或 Clash。
- 连续跨过多个脚本循环后，活动 `config.toml` 未再出现 `64K/128K` 数值，现由 Codex 模型目录决定上下文与自动压缩阈值。
- 火绒阻止的是 Codex 重写“启动”目录中的插件守护 VBS，不是项目文件写入。现有 VBS 和守护进程仍可工作，不需要关闭火绒。
- 当前已安装并由守护脚本维护的插件共 8 个：Browser、Chrome、Computer Use、Visualize、GitHub、Build Web Apps、Creative Production、Product Design。

详见 [`network-and-codex.md`](./network-and-codex.md)。

## 操作禁区

1. Codex 正在执行任务时，不要重启 Codex、CC Switch、Clash，不要切换节点或重载 Clash 配置。
2. 不要再次向插件持久化脚本加入 `model_context_window` 或 `model_auto_compact_token_limit`。
3. 不要同时开启 Codex++ 的供应商自动切换与 CC Switch 的供应商管理，避免多个工具争抢 `config.toml` 和 `auth.json`。
4. 不要因火绒拦截一条启动项写入就关闭整体防护；先核对被拦截的具体目标。
5. 修改 Clash 后必须同时检查“持久配置文件”和“当前内核运行规则”；文件存在不代表运行内核已加载。
6. 不要把供应商密钥、Token、Cookie 或完整认证文件写入本仓库。
7. 统计 C 盘目录时必须跳过 Junction 和其他 ReparsePoint；微信 `xwechat` 当前真实数据在 F 盘，不能重复算作 C 盘占用。
8. 不要从正在执行的 Codex 任务中迁移 `.codex\sessions` 或反复安排注销触发。会话迁移只能在 Codex 完全退出后的独立 Windows 维护窗口执行。

## 后续排障顺序

1. 确认 Codex、CC Switch、Clash 进程和监听端口是否仍在。
2. 查看 CC Switch 日志中的上游状态码，区分本地代理故障、供应商故障和请求体过大。
3. 查看活动 `%USERPROFILE%/.codex/config.toml` 是否被外部工具写入异常上下文限制。
4. 查看 Clash 当前运行模式、当前节点、规则命中和实际 `/rules` 运行态。
5. 只有在安全窗口才重载 Clash 或重启相关工具，并在操作后验证 Codex 会话可继续。

## 文件索引

- [`network-and-codex.md`](./network-and-codex.md)：本次网络与 Codex 稳定性排查、官方上下文核验、Clash 规则和插件持久化。
- [`disk-cleanup-and-codex-storage.md`](./disk-cleanup-and-codex-storage.md)：磁盘清理固定路径、Junction 统计陷阱、Codex 空间增长原因及会话迁移方案。
- [`history.md`](./history.md)：关键修复、失效故障与配置变化摘要。

## 存储清理入口

- Codex 会话 Junction 仍指向 F 盘。任务工作产物与会话独立，部分旧任务目录也已迁至 F 盘并保留 C 盘入口。删除聊天不代表代码不再被后续聊天复用；除数据库外须核对全局工作目录映射。需要保留的网站、源码和成果优先迁移，不因旧聊天被删而批删。
- E 盘 AE `.aecache` 再次增长到约 22.39 GiB，360 离线缓存约 1.94 GiB；均已按停进程、固定路径、逐文件验证处理。C 盘剪映固定缓存约 1.18 GiB 已在关闭后清理，锁定项留存。微信、剪映草稿和用户资料不做自动批删。
- 下次请求清盘，直接从 [`disk-cleanup-and-codex-storage.md`](./disk-cleanup-and-codex-storage.md) 顶部的清理复用入口开始，先量当前值、再按 A/B/C 闸门执行；不要重复无差别全盘检索，也不要把当次空间数字当永恒值。

## 2026-09-15 存储复核

- 上次迁移实际已在 2026-08-31 18:32:21 完成，`C:\ProgramData\CodexSessionMigration\success.json`、迁移日志和两处实际 Junction 相互印证。仓库遗漏了成功验收，旧的“等待重启”描述已经失效。
- C 盘再次增长不能归因于会话还在 C 盘。优先核查 `.codex-session-delete\backups`（删除对话工具的恢复备份）、npm 下载缓存、剪映缓存；Claude 虚拟机、Codex 工作产物、PowerPoint 恢复文件须另行区分。
- E 盘本轮主要占用为微信约 72.99 GiB、360 浏览器约 41.85 GiB、剪映约 41.46 GiB、AE 约 24.53 GiB。可重建大项是 360 的 `Service Worker\CacheStorage` 约 32.62 GiB 和 AE `.aecache` 约 21.63 GiB。
- “缓存”目录里可能有真实草稿：`E:\剪映\缓存\JianyingPro Drafts` 约 26.80 GiB，不能整目录删。微信 `msg\file` 的 PDF 也不能仅凭文件名判定自动下载。
- 迁移启动闸门的旧注册表项和快捷方式备份仍有残留；它们不代表迁移失败。本次不改自启动配置，不删除仍被启动项引用的迁移脚本。
- 详细清理账目、保留项、权限盲区和下次定位规则见 [`disk-cleanup-and-codex-storage.md`](./disk-cleanup-and-codex-storage.md)。

## 2026-08-30 磁盘清理与 Codex 存储核验

以下为当日历史状态；其中迁移等待状态已由上面的 2026-09-15 实机复核替代，不再据此安排重启。

- C 盘在线验收阶段从约 39.38 GiB 可用增加到约 54.99 GiB，真实净增约 15.61 GiB；剪映、Edge、AE、npm、显卡和临时缓存均按进程与路径边界清理。
- 删除 22 份数据库中已经不存在的 Codex 备份，释放约 1.892 GiB；仍被索引的聊天、归档聊天和 2 份备份完整保留。
- 2026-08-30 核验时，221 个被索引的 Codex 会话文件约 25.40 GiB。长会话快速增长的主要原因是上下文压缩记录反复携带截图和 base64 图片数据。
- 微信 `%APPDATA%\Tencent\xwechat` 已是指向 `F:\AppData_Migrated\XWeChat` 的 Junction。扫描显示的约 16.58 GiB 不占 C 盘。
- Codex 可以使用 Junction 实现“C 盘保留数据库和入口，F 盘保存会话文件”；本次失败的是活动任务退出后的执行生命周期，不是 Junction 原理。当前没有部分迁移，数据安全。
- 已注册 `CodexSessionMigration-ToF-Boot` 系统级开机任务，并以 `NT AUTHORITY\SYSTEM` 身份完成一次安全干运行：权限、C/F 盘访问、日志和 Codex 运行阻断均已验证。下次正常重新启动后自动执行；成功或硬失败都会留下 JSON 状态并停用任务，不会形成反复开机循环。
- 上次真实重启中，Codex++ 的登录自动启动在哈希校验末段拉起了 ChatGPT，迁移因此安全延迟而非失败。现已临时安装 `CodexPlusPlusMigrationGate.ps1`，等待迁移结果后恢复原 `CodexPlusPlusWatcher` 启动命令，专门消除这个启动竞态。
- 另外确认启动文件夹中还有同名 `CodexPlusPlusWatcher.lnk` 直接启动 Codex++；该快捷方式已临时隔离并登记，迁移后原样恢复，避免第二条启动链绕过闸门。

完整路径、保留项、失败路线和下一次迁移步骤见 [`disk-cleanup-and-codex-storage.md`](./disk-cleanup-and-codex-storage.md)。

## 2026-07-24 最新网络核验

- `chatgptshare.com` 当前解析为 `154.26.186.65`，本机直连和 Clash 代理到该地址的 80/443 均失败；GitHub、Google 等对照站点正常。当前结论是目标站源服务器不可用，不再把它当成本机 Clash 故障反复切节点。
- 运行时规则尾部为“漏网之鱼 -> 主选择组”，不是直连；持久配置里的专用域名规则尚未进入当前内核，需等无活动任务的安全窗口再重载验证。

## 2026-08-01 Codex 配置修复

- 已为 `new-chat` 项目补回 `trust_level = "trusted"`，解决 Codex 不加载项目级 config、hooks 和 exec policies 的提示。
- 已将该信任段纳入插件持久化守护脚本，防止供应商/配置同步重写 `config.toml` 后再次丢失。
- `codex doctor` 确认配置解析正常，`codex plugin list` 确认当前插件均为已安装并启用；本次不是网络故障或插件包丢失。
- 变化摘要见 [`history.md`](./history.md)。

## 本人克隆配音

2026-12-14 核验。按[克隆口播方法](../../../../work/domains/self-media/video-scripts/voice-cloning.md)选表达状态。本机工作目录为 `F:\声音克隆`，使用本人第二次录音的参考片段。本地克隆权重为 VoxCPM 2 原版约 4.96 GB，独立 Python 3.12 和 CUDA 运行。转写检查也在本地进行。

- AI 在该目录执行 `E:\Python\python.exe -B voice.py --script "稿件绝对路径" --output-dir "输出目录绝对路径" --style explain`。按任务把 `explain` 换成 `live` 或 `promo`。默认、`--engine auto` 和 `--engine local` 均在本机运行。显式指定 `--engine mimo` 才会检查限免并尝试云端配音。
- 自己使用时把正文写入 `配音稿.txt`，双击 `一键配音.cmd` 或 `仅本地配音.cmd`，按文稿推断语气。核对时间目录里的 `生成信息.txt` 和 `完整配音.wav`。2026-12-14 已取消小米每日限免提醒。

## 待处理

- 新增的部分站点规则已经写入 Clash 持久配置，但在 2026-07-23 检查时，当前运行内核尚未全部加载。为避免中断正在执行的 Codex 任务，当时未强制重载；应在无活动任务的安全窗口重载后逐条验证。
- 如果插件再次在重启后消失，先检查守护脚本与启动 VBS 是否在运行，再查火绒日志；不要直接重复安装全部插件。
- Clash Verge 2.5.2 安装和配置语法已经验证，但为避免中断当前 Codex 任务，本次没有启动 Verge 接管系统代理或 TUN。下次实际使用 Verge 时，应在无活动任务窗口启动后核对运行模式、端口、活动配置与国内站点规则命中。
- Windows 当前用户范围仍残留一条 Clash Verge 2.3.2 的卸载登记；实际程序文件和系统范围登记均为 2.5.2。该条目不影响当前程序版本，后续只在独立维护窗口清理，不能因此卸载现有 `E:\Clash`。

*文件最后整理：2026-09-29；存储事实最后核验：2026-10-16；其余软件与网络事实按各节原核验日期理解。*
