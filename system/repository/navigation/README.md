# 方法登记、项目登记与说法回归

什么任务读什么，只由根目录 [AGENTS.md](../../../AGENTS.md) 和各 README 的正文决定；本目录不放任何关键词规则或第二套路由。

| 文件 | 用途 |
|---|---|
| [methods.json](./methods.json) | 成熟方法登记：唯一正文位置、解决什么、不适用什么、成品怎么验收、在哪些 README 生成方法短表 |
| [projects.json](./projects.json) | 项目、案例、归档入口与领域关系；状态仍回正文 |
| [route-cases.json](./route-cases.json) | 说法回归集：建委会怎么说 → 按入口读下去必须读到 / 不该读到的文件 |
| [STRUCTURE.md](./STRUCTURE.md) | 完整物理文件树与结构约定 |
| [STRUCTURE.html](./STRUCTURE.html) | 默认日常知识导航；完整文件视图位于“维护查看”内，两者来自同一真实目录 |
| [history.md](./history.md) | 按对象查个人经历、项目历史与仓库修订 |

## 接入

AI 访问仓库先核对分支或 commit，读 AGENTS.md 和 llms.txt，再按 AGENTS.md 的任务表进入对应入口。浏览器、连接器和本地 clone 都遵守同一顺序，不需要运行脚本；仓库文本不保证宿主会自动加载。换机器只安装当前任务所需工具，已收录 Skill 不等于已安装。

一个主任务可读取跨目录的必要依赖；相邻入口补双向链接。多个独立交付分别按任务表找入口。课程身份不能靠课号、标题或旧路径推定；明确项目与文档归属冲突时先记录冲突。

## 说法回归集（route-cases.json）

2026-12-01 起取代原来的关键词路由（routes.json + 路由脚本）：那套规则要拿有限的关键词去穷举建委的说法，测试全绿也只能证明关键词自洽，不能证明 AI 真读对了，还和 AGENTS.md 是两套要同步的真相。现在只存“说法 → 结果”，不存“怎么匹配”。

- **每一条**：`task` 是一句建委会说的话；`agentsRow` 写 AGENTS.md 任务表那一行的第一格，必读文件按那一行**当前**的链接算，不在这里重抄；`mustRead` / `mustNotRead` 补充那一行之外必须读到、不该读到的文件；`mustReadUnder` / `mustNotReadUnder` 写目录片段（如 `ai-generation/`），表示至少读到一个 / 一个都不读那个目录下的文件，用于“读哪一个都行，但不能跑错板块”的断言；`from` 记来源（`入口表示例`、`旧路由测试`，新加的写`建委原话 日期`）。
- **每次提交自动查**（[校验](../maintenance/validate-context.py)）：AGENTS 任务表每一行至少一句示例；示例里的行和文件都存在；每个必读文件顺着链接到得了：写了 `agentsRow` 的从那一行自己的链接起两步内，没写的从 AGENTS.md 起三步内。到得了只说明链子没断，不证明 AI 一定会走。入口改名、链接断了、新增一行没配说法，提交都会被拦下。
- **读得对不对，用全新模型抽测**（[route-eval.py](../maintenance/route-eval.py)）：`prompt` 随机抽若干句生成题目，交给一个全新的子代理按 AGENTS.md 列出会读的文件，`score answers.json --prompt prompt.txt` 对照打分（带上题目，漏答的句子算错）。升级仓库时、改了 AGENTS 任务表后各跑一次，结果记进使用日志；漏读的句子按 A 类处理。
- **A 类（没读到）的处理**：先改入口让这类任务读得到，再把建委当时的原话加进这里，写明 `agentsRow` 或 `mustRead`。

## 方法登记（methods.json）

每个成熟方法一条：`path` 指唯一方法正文，`evidence` 指来源记录，`entryPoints` 列需要生成方法短表的 README，`useWhen`、`notFor`、`acceptance` 是人和 AI 读的用途、边界与成品验收。`status` 为 active、candidate 或 retired，只有 active 进入短表；`confirmedAt` 记录当前采用范围的确认日期。登记里不写触发词：方法什么时候用，由短表里的 `useWhen` 和方法正文自己说清楚，AI 按语义判断。

相同方法跨领域只增加 `entryPoints`，正文一份。范围变更或停用时，生成器清理旧短表；AI 同步方法正文的当前状态与人工维护的引用，标清替代项。参考库较大的方法（如 Seedance 模板库）在自己的 README 或指南里写“什么场景读哪个模板”，不登记到这里。

## 更新

新项目登记 projects；新方法登记 methods 并在 `entryPoints` 列出要出现短表的 README；AGENTS 任务表新增或改名一行，同时在 route-cases 配一句建委会怎么说。运行维护命令重建 llms、项目表、方法短表和结构；派生结果不可手工另写一套。

`projects` 登记长期项目与活动容器，`cases` 登记独立实践记录，`archivedProjects` 登记已退出主线的项目。每项只维护 ID、名称、类型、路径和领域关系，不重复进度、价格与验收结果。`domainEntries` 列出应发现该资产的领域 README；生成器更新其中的 `generated-related-assets` 区块，同时刷新项目、案例与归档总表。个人概要不生成完整项目表，只在个人方向或能力证据变化时由 AI 更新。撤销关联时移除旧行，手写用途与方法放生成标记之外。

日常树和完整树来自同一真实文件清单与说明登记。README 作为目录入口，配置脚本、原始语料和 Skill 快照内部不作为日常业务节点；完整文件视图可核查实际位置。一个长期项目中的案例仍留在项目，不能为总案例表复制正文。
