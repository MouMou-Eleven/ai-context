# 仓库运行与维护

这里放仓库本身的规则和工具。日常读写的核心规则在根目录 [AGENTS.md](../../AGENTS.md)，本目录是它的展开和配套工具。

## 仓库怎么分

| 入口 | 放什么 | 不放什么 |
|---|---|---|
| [personal/](../../personal/README.md) | 建委是谁：身份、经历、荣誉、业务概要 | 做事方法、项目进度 |
| [brain/](../../brain/README.md) | 建委怎么想：原则、偏好、判断方式（抽象的，起统领作用） | 具体项目、操作步骤 |
| [work/domains/](../../work/domains/README.md) | 建委会做什么：设计、开发、培训、自媒体、商业化等领域的方法 | 某个项目的事实 |
| [work/projects/](../../work/projects/README.md) | 建委在做什么：长期项目的事实、进度、决定 | 能用到别处的通用方法 |
| [system/](../README.md) | 怎么跟 AI 协作：表达标准、仓库规则、设备环境 | 建委的个人观点 |

AI 在各领域里是工具或主题，不单独成为一个大类。比如"用 AI 做 PPT"放在设计的 PPT 目录里，"讲 AI 办公"放在培训里。

## 本目录的文件

| 文件 | 作用 |
|---|---|
| [ingestion-workflow.md](./ingestion-workflow.md) | 往仓库写东西的规范：值不值得写、放哪、怎么改、怎么同步 |
| [execution-checks.md](./execution-checks.md) | 用仓库经验做成品后怎么自查，正式交付前怎么请独立审查 |
| [evolution.md](./evolution.md) | 仓库怎么越用越好用：三类失败、使用日志、观察记录、规则晋升与降级、按内容量升级 |
| [usage-log.md](./usage-log.md) | 使用日志：每次用仓库做完成品记一行，升级仓库的依据 |
| [upgrade-history.md](./upgrade-history.md) | 历次升级：每次升级仓库做了什么，一次一行；写仓库本身的文章时从这里取事实 |
| [usage-log-archive.md](./usage-log-archive.md) | 使用日志归档：处理完的日志行原样剪到这里，平时不读，只用来数哪些规则三个月没人用 |
| [observations.md](./observations.md) | 观察记录：建委纠正或认可成品时的原话和成品，待晋升成规则 |
| [observations-archive.md](./observations-archive.md) | 观察归档：已晋升、已按建委要求写入、不晋升的旧观察原样放这里，平时不读 |
| [retired-rules.md](./retired-rules.md) | 已退役的说法：被推翻或取代的规则留痕，提交检查拦住它们回到正文；平时做任务不读 |
| [versioned-knowledge-policy.md](./versioned-knowledge-policy.md) | 平台功能、价格这类会变的事实怎么管 |
| [capability-evidence.md](./capability-evidence.md) | 什么情况下能说建委"会"某项能力 |
| [templates/](./templates/README.md) | 项目、场次、方法的记录模板 |
| [navigation/](./navigation/README.md) | 方法登记、项目登记、说法回归集、完整文件结构（含桌面 HTML 的来源） |
| [maintenance/](./maintenance/README.md) | 校验、生成、改链接、桌面同步的脚本 |
| [revisions/](./revisions/README.md) | 仓库结构的重大变化记录（普通改动看 Git 历史） |

技术文件：[.gitignore](../../.gitignore)、[.gitattributes](../../.gitattributes)、[GitHub 自动校验](../../.github/workflows/context-validation.yml)、[llms.txt](../../llms.txt) 和 [CLAUDE.md](../../CLAUDE.md)（不同 AI 工具会自动读的入口文件，内容都只是"去读 AGENTS.md"，保证换什么模型都按同一套规则）。

## 桌面结构页

`navigation/STRUCTURE.html` 是可展开、可搜索的仓库结构页。每次提交后，Git hook 会把它复制到桌面上的"GitHub仓库完整结构.html"，建委平时靠它查看仓库。本地仓库需要启用 hooks：

```text
git config core.hooksPath system/repository/maintenance/git-hooks
```

手动同步：`python -B system/repository/maintenance/desktop-sync.py`。

## 以后怎么检验仓库好不好用

用真实任务检验，不看文件数量。每次大改之后，用几句建委平时的说法（比如"看我的仓库，帮我写一份给银行的 AI 办公课件"），在一个全新的对话里测：AI 有没有找到对的文件、有没有用上里面的经验、成品有没有违反红线。“有没有找到对的文件”用[说法回归抽测](./navigation/README.md#说法回归集route-casesjson)：从建委说过的话里随机抽题给全新子代理，按必读文件打分（2026-12-01 第一次抽 20 句，20 句全对）。发现漏读，就改 AGENTS.md 的任务表或对应 README；发现读了还犯错，就把这条变成交付前的检查动作。平时每次使用都记进[使用日志](./usage-log.md)，什么时候该改、怎么改见[进化机制](./evolution.md)。
