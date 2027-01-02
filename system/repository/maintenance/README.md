# 仓库维护工具

导航生成和仓库内容校验使用 Python 3.10+ 标准库；Windows PowerShell 保留兼容入口。脚本分为只读检查、显式生成和非阻断桌面镜像，不在检查过程中静默修改或暂存文件。

## 常用流程

截图标注检查和全量单测还需要 Pillow（代码里导入的是 `PIL`）。首次运行时在执行测试的同一 Python 环境中运行 `python -m pip install "Pillow>=11"`。要复现 GitHub 的检查，用 Python 3.12 和[工作流](../../../.github/workflows/context-validation.yml)指定的版本。普通内容校验无需安装它。

```text
python -B system/repository/maintenance/sync-navigation.py
python -B system/repository/maintenance/sync-structure.py
python -B system/repository/maintenance/validate-context.py
python -B -m unittest discover -s system/repository/maintenance/tests -v
```

说法回归抽测：先 `route-eval.py sandbox` 在系统临时目录现拷一份不含答案的仓库，再 `route-eval.py prompt --from 建委原话 --repo 新目录` 生成题目交给全新子代理，回复存成 JSON 后用 `route-eval.py score 回复.json --prompt 题目.txt` 打分，打完用 `route-eval.py clean 那个目录` 删掉副本；做法见[说法回归集](../navigation/README.md#说法回归集route-casesjson)。日常分类由 AI 判断，交叉和易混任务见[选读核对](#选读核对默认)；开工升级提醒按 AGENTS.md 执行。

写入完成后依次生成导航与结构，复核变化，再明确暂存本次文件。检查时使用 `--check` 查看导航或结构漂移；校验器有 `--json` 供机器读取。

结构发生实际变化并完成核对时，AI 同步将 `structure-descriptions.json` 的 `confirmedDate` 更新为本次确认日期；没有结构变化时保持原日期，不因每天运行或 CI 当前时间改变生成结果。新目录用途需要更精确说明时，由 AI 在同一描述表补充，旧路径说明由生成器自动移除。

## 选读核对（默认）

先按 [AGENTS 任务表](../../../AGENTS.md) 判断一项交付的用途、受众、阶段和做法。将判断和拟读路径一次交给 [route-check.py](./route-check.py)。它只读文件，不联网，不装服务，不接收原对话。本机用 Python 3.10 以上版本即可。以下命令均在根目录运行。

```text
python -B system/repository/maintenance/route-check.py --list
python -B system/repository/maintenance/route-check.py 录播 只写稿
python -B system/repository/maintenance/route-check.py 录播 出片 视频代码 模拟操作 --plan work/domains/self-media/recorded-courses/README.md work/domains/design/video/promo/competition/README.md
python -B system/repository/maintenance/route-check.py 录播 审片 --detail
python -B system/repository/maintenance/route-check.py 出片 纯剪接
python -B system/repository/maintenance/route-check.py 仅提示 从想法写
python -B system/repository/maintenance/route-check.py 编程 无界面 改功能
python -B system/repository/maintenance/route-check.py 培训课件 --stage 制作
python -B system/repository/maintenance/route-check.py --row 个人简介 --project paid-community-course
```

- `--list` 列入口和各页可用分类。建委自己授课要写内容用“培训课件”，课件美化用“PPT”。网站或脚本开发用“编程”或“秒哒”。路演答辩稿用“路演”。不要因为出现了“创赛”就调用视频经验。录播时，交文字用“只写稿”，检查现成文稿用“审稿”，按已定成片更新学员文档用“回改”，独立审已有画面用“审片”，亲手制作或修视频用“出片”。出片自查沿用出片的交付阶段。“纯剪接”指只改时间和拼接，画面没有新增元素。代码包字幕、画指示框等用“出片 视频代码 代码叠加”。模板专属判断用“AE模板”。创赛仅指大学生创新创业比赛。只拆创赛片的稿件用“视频 创赛”。建委已经按画面配好模板，开工核对类型再带“已配模板”。动手改模板才带“AE模板”，这时按实际情况区分“已配模板”和“自选模板”。
- 不带 `--plan` 只列清单。带上它比较拟读路径，空清单按还没选算。第三例会先指出缺少创赛依据，列出可能漏选的共用设计和视频方法。选了项目只带当前事实入口，关联领域供查证。有独立交付时分别查，各自确认后共用正文只读一次，保留各自的使用范围。冲突是回查提示，不改变原文优先级。比如录播课通常不用 AI 生成视频，同时选择“录播”和“生成”会提示核对。建委本次若明确指定例外，按根入口第 3 步裁决并保留适用做法。
- 看结果先按提示核实分类、无效路径、专属条件、未关联的自选项和提前读取。路径建议只在同一任务内找尾段唯一的候选，确认后再换。`now` 是按当前分类推算的累计范围，`missing` 是和原清单的差额，均不能直接与原清单相加。前提有疑问时 `additions` 留空，AI 回到原文裁决。已证实适用的主题文件即使没有登记也应保留。拟读列表里夹在两个已选目录间、上下两段都有原文直链的中间目录记为可途经，不强加到别的清单。范围清楚后补读需要的项目，避免把已有参考和每种制作方法都加进去。
- `--row` 可重复，填写任务表首格中唯一的连续开头，没登记短名的行也能查直链。自动叠加或组合说明只有补充作用，不能单独当作完整任务。条件不全先回原句和原行，别把所有候选全读了。专属项缺依据、其他未连到的文件都要说明适用理由，程序不会替你删掉。按需看 `--detail` 来源或 `--json`。退出码 1 要复核，2 是输入或入口出错，0 只说明所给范围没报异常。程序看不到漏报的交付物，也不知道文件是否真读过。
- 自动生成的方法表只指路，不能充当手写选读关系。单张表超过仓库现有任务行的阅读提醒值时，程序额外列出正文与原表行号。先读全部手写正文，按本单用途、方法名和边界查相关表项，打开适用的原文。分不清就扩大查阅。附表未删除，不能以只读了正文为由漏掉相关方法。
- 起步、制作、交付是同一计划的三个观察时刻。分段文件列出累计行号和后续区间。连着做就一次读到所需位置，交付前补齐，改稿从实际环节开始，分段提示中需提前的原文先读。`later` 只列尚未进入本阶段的新文件。同一文件先查一节、以后再读全文时，只列一次，按 `sections` 中的 `next` 提示在最早需要全文的阶段前补齐。后续入口到该阶段再展开。内容版本、工作范围或阶段变化时按需更新。若只做实录包装，流程先从录前试演接手。需要回看讲稿立意就提前读前文。只读过标题、版本已改或上下文已丢失，重新读相关原文。项目事实、主题材料、观察里的待定条目仍按正文找。

**维护关系（默认）**。先改原入口。只有反复混淆、跨领域或能显著减少误读的关系，才在该领域入口的 `选读` 注释中标明。为避免加重每次必读的根入口，任务表的名称与关系放在本节之后的同类注释中，所有目标仍引用 AGENTS 原表和链接。每行依次写分类、关系、已有链接名或分类，空格用下划线。行取任务表唯一前缀，带上用于分类间的依赖，“选定”要求至少有一个条件成立。确实混合制作时可以多选，例如同一段画面用代码和 Blender。互相排斥的情况另标“相斥”。同一镜头要求按现成 AE 模板改，又选择代码另做，会提示核对。若一段改模板、另一段用代码，分别核两段再合并共用正文，不把单镜的条件套到全片。共用、依赖、专属指向本页现有链接，制作、交付标明首次需要的阶段。星号只表示选中本入口后共用，可免仅取消同页星号引入的那一项，不覆盖其他入口的要求。“行”给出任务别名。其余分类名在本页“可选条件”注释里各登记一次，只记名称。校验同时核对每行左侧分类和右侧引用，避免一处拼错就悄悄变成另一类。新的经验沿用已有条件时不用登记。校验查得出错误引用和断链，漏写关系或错判适用范围仍需对照原文和真实样例。原文只点名参考资料中一节时，可以用“查节”指向那个二级标题的已有链接。另有必读全文的依据时服从全文，不用它切碎方法。长文已有阶段说明才分段。按顺序推进的用“分段”和两个紧邻二级标题的“起读”标记。中途接手的用“先读”指到本页现有的起止两节链接，包含末节。“先读”本身已选中该文件，不要为同一要求再写“依赖”。本单另有全文依据时，全文优先。分阶段只给一个连续范围，定稿前补齐。正文与标记不一致时修正标记。一次加一组正反例，沿用后续的真实反馈复查漏选和误选。没有新边界的经验直接写进原文，不扩关系表。规则换了或新模型能稳定自行分清时，先比同题效果与耗时，再撤掉没有增益的标记。

## 画面证据核对（可灵活）

[review-evidence.py](./review-evidence.py) 给已有取样或图层坐标的批量工作用。没有这些数据就直接看原片，别为了跑脚本手工逐帧填表。由制作端一次导出必要信息，优先核用户指出的时刻、运动交叉和共用组件。**实际取样、候选时间表和旧片分开**。核哪件就报哪件。

```text
python -B system/repository/maintenance/review-evidence.py evidence.json
python -B system/repository/maintenance/review-evidence.py alerts.json --alerts --json
```

第一种核单版画面，例中的框碰到了别的字，没含指定对象中心。用同一时间轴，窗口按毫秒左闭右开，矩形为同一成片坐标系的左上右下。每个要看的状态单列窗口，宽窗口里有一个样本只能证明取到了一帧。可只给镜头和窗口查缺样，给 `target` 指定应见对象，`frame` 只用于矩形圈注，`safe` 按本单约定传入。只有明确需要避开的两层才用 `avoid`。比如计时字不能压到纸张，传 `target` 为计时字、`avoid` 为纸张，并带上相遇时刻两者的可见矩形。会相交的高亮框、透明层和刻意叠放不套此项。相交只是待看信号。版本用能识别本次导出的唯一标识。

```json
{"version":"cut-2","needs":[{"clip":"demo","window":[1100,1200],"target":"line2","frame":"mark","safe":[96,54,1824,1026]}],"samples":[{"version":"cut-2","clip":"demo","ms":1150,"boxes":{"mark":[100,80,300,150],"line1":[120,90,260,130],"line2":[120,200,260,240]}}]}
```

两种输入中，版本、镜头和对象标识都按原值匹配。标识有首尾空白时先更正来源，程序拒绝把它当成另一版。第二种输入已有告警数组，每条含 `clip`、`type`，有组件标识再给 `comp`。多版混合时逐条写 `version`，程序按版本、组件和现象分开。未标版本的只按同一份输入临时归组，不能据此证明同版。按输出的原记录序号从 1 起回查。同组可能同时有真问题和误报。两种输入都可用 `--json` 看明细。`singleInstantWindows` 列出只采到一个时刻的窗口编号，只核一个静帧时用一毫秒的窗口，如第 1150 毫秒用 `[1150,1151)`。缺同版样本或更宽的窗口仍只有一个时刻，列入 `insufficient`，即使坐标没有问题也返回 1。多时刻也不能证明动作已审完。退出码 1 表示有待核信号或取样证据不足，2 表示无法核对，0 仅表示所给数据未触发这些检查。JSON 的 `fullReviewProven` 始终为 `false`，即便窗口内首尾都有样本，也不证明完整复看过。版本、坐标和对象来自输入，程序不能证明其真实性。中心命中只说明一个点的位置，目标可能仍有大半露在框外。框太大、箭头指错、审美、节奏及真实播放仍看[出片检查](../../../work/domains/design/video/common/video-craft/verification.md)。

<!--可选条件
课件 代码 界面 无界面 交付测试 后端 改功能
只写稿 审稿 回改 审片 实操 技术概念 模拟操作 代码动效
比赛 创赛 非创赛 宣传片 微课 故事片 已配模板 自选模板
仅提示 视频提示 从想法写 AE模板 Blender 视频代码 代码叠加 三维 生成 纯剪接 剪辑
-->

<!--选读
录播 行 制作线上录播课
课件 选定 培训课件 PPT
培训课件 行 写培训**课件**
培训课件 分段 课件风格
设计 行 任何设计成品
PPT 行 做任何
PPT 带上 设计
视频 行 视频：
出片 行 AI_自己动手
出片 带上 视频 设计
出片 相斥 仅提示
AE 带上 出片
剪辑 带上 出片
纯剪接 带上 出片
审片 带上 视频
审片 共用 视频通用设计与验收 设计原则与审美 建委审美标尺
审片 相斥 出片
AE 行 AI_操作
AE模板 带上 AE
AE模板 专属 改_AE_模板的设计判断
AE模板 相斥 视频代码
仅提示 带上 视频提示
仅提示 相斥 审片
视频提示 带上 视频
视频提示 依赖 Seedance 设计原则与审美
项目 行 某个具体项目
代码 选定 编程 秒哒 视频代码
编程 行 其他网站
路演 行 路演、答辩
秒哒 行 用百度秒哒
界面 带上 设计
维护 行 仓库该升级了
外发 行 给外部的人
-->

## 文件索引

导航中文说明为必填：日常知识条目逐项登记具体用途，标题与说明分开，不能留空、仅重复标题或使用占位语。校验器会阻止缺少登记的新增条目；完整文件视图还检查每个目录与文件都有中文说明，快照内部和技术文件可按类型生成。桌面与窄屏均显示说明，不再按标题相同或屏幕尺寸隐藏。脚本只能查形式完整性，维护AI仍须核对说明是否准确描述正文。

| 文件 | 作用 |
|---|---|
| [route-check.py](./route-check.py) | 只读核对一项交付的拟读路径、条件、冲突和分段原文位置 |
| [review-evidence.py](./review-evidence.py) | 按版本核对画面取样窗口、目标和边界，归并已有告警供回查 |
| [route-eval.py](./route-eval.py) | 说法回归抽测：复制不含答案的仓库，从 route-cases.json 抽题给全新模型，按它列出的文件对照必读 / 不该读 / 读多了打分；不决定任务读什么 |
| [check-deliverable.py](./check-deliverable.py) | 检查实际学员稿或对外方案的受众错位；支持原生DOCX、外链和可选政企主标题居中检查，输出hash；无命中仍需语义验收；`--profile competition --layout tianjin-contest-word`检查比赛评审材料 |
| [sync-navigation.py](./sync-navigation.py) | 生成短llms、项目案例总表、领域关联，以及从 methods.json 生成各 README 的方法短表；处理停用后的旧表，支持只读漂移检查 |
| [relink.py](./relink.py) | 移动文件或目录后批量修正相对链接与路径引用；先 `git mv`，再运行 `relink.py 旧路径=新路径` |
| [sync-structure.py](./sync-structure.py) | 从同一真实文件树生成完整结构与日常知识导航，保留有效中文描述 |
| [structure-descriptions.json](./structure-descriptions.json) | 结构树中文说明与确认日期；不存放第二份项目状态 |
| [structure-viewer.template.html](./structure-viewer.template.html) | 沿用的 HTML 展开、折叠、搜索、导航与本地状态界面 |
| [validate-context.py](./validate-context.py) | 校验必需入口、旧路径、Markdown链接、最近README索引、方法与项目登记路径、Skill来源与能力、敏感线索、重复内容及全部生成漂移；AGENTS 任务表每一行在 route-cases.json 里至少有一句示例说法，示例里的文件都存在，必读文件能从 AGENTS.md 三步链接内到达（入口链断了会被拦下） |
| [validation-policy.json](./validation-policy.json) | 四主目录、必需入口、关键发现链接及废弃路径检查；每个文件允许的红线数（`redlineBudget`） |
| [context_common.py](./context_common.py) | 实际文件清单、Markdown链接、快照边界与脚本加载的共用实现 |
| [content-guards.py](./content-guards.py) | 内容规则检查（由校验调用）：领域方法里的本机路径、过长的大脑条目和入口表单元格、跨文件高度相似的规则段落、任何文件的红线数超过 validation-policy.json 里 `redlineBudget` 记的数（新红线只有建委能定）、[已退役的说法](../retired-rules.md)的检测词又出现在规则文件里、AGENTS.md 超过 24000 字节；规则的家见[写入规范](../ingestion-workflow.md#一条规则只有一个家默认) |
| [evolution-status.py](./evolution-status.py) | 读[使用日志](../usage-log.md)和[观察记录](../observations.md)，按[进化机制第六节](../evolution.md#六仓库什么时候该升级看内容量不看日期)判断仓库该不该升级；观察里的“冲突待定”单独提示等建委定；`--hook` 供 Claude Code 会话开始时提醒，不到期不输出；只读不写 |
| [pre-commit.py](./pre-commit.py) | 先确认本地没有落后 GitHub（落后就拒绝提交，防止在旧副本上按旧规则写），再导出 Git 暂存区到临时目录，在同一快照内运行校验与回归，不修改实际索引 |
| [desktop-sync.py](./desktop-sync.py) | Windows桌面镜像，仅复制已存在的仓库HTML并核对hash；其他平台或桌面不可用时不阻断 |
| [validate-context.ps1](./validate-context.ps1) | Windows旧命令的只读兼容入口 |
| [invoke-python.ps1](./invoke-python.ps1) | Windows兼容入口共用的Python版本与可执行性探测，跳过空别名 |
| [generate-structure-html.ps1](./generate-structure-html.ps1) | Windows显式生成兼容入口，内部使用同一个Python生成器 |
| [sync-desktop-structure.ps1](./sync-desktop-structure.ps1) | 手动生成并同步桌面旧命令，含目标路径、重试与严格模式 |
| [tests/](./tests/README.md) | 说法回归集检查、坏链接、漏索引、元数据、生成漂移与暂存隔离的行为回归 |
| [.gitignore](.gitignore) | 排除本目录Python字节码缓存 |
| [git-hooks/pre-commit](./git-hooks/pre-commit) | 选择可用Python，执行暂存区检查；从不git add |
| [git-hooks/run-python](./git-hooks/run-python) | 实际探测Python 3.10+，跳过Windows Store空别名，供所有Git hooks共用 |
| [git-hooks/post-commit](./git-hooks/post-commit) | 提交后非阻断复制桌面镜像 |
| [git-hooks/post-merge](./git-hooks/post-merge) | 合并后非阻断复制桌面镜像 |
| [git-hooks/post-checkout](./git-hooks/post-checkout) | 检出后非阻断复制桌面镜像 |
| [git-hooks/post-rewrite](./git-hooks/post-rewrite) | 改写后非阻断复制桌面镜像 |

## 检查边界

- 实际目录树以Git跟踪文件及未忽略的新文件为准，排除`.git`、Python字节码及被忽略的临时文件。完整文件视图包含上游快照内部层级，可折叠查看；日常知识树只显示Skill能力入口。
- 每个普通文件必须被最近一层 README 索引；子目录 README 也须被上层入口索引。原有相对链接、反引号文件清单和树状清单均可识别。
- 第三方完整快照只有 `upstream.json` 中已明确登记的 `sourcePath` 内部可豁免本仓库的README索引约定；包装层仍校验，内部相对链接仍检查。自研Skill不使用此豁免。
- 校验四个知识主目录、当前必需入口、旧路径、关键发现链接、Skill元数据、敏感线索与重复内容。独立项目、案例和归档项目必须有登记，领域关系指向真实领域README。路径检查不证明业务事实。
- 生成漂移检查比较完整生成结果，不能只把当前hash写进旧HTML就通过。文件增删、模板变化、注册表变化、描述变化和HTML内容被改都会触发检查。
- 根技术文件由`validation-policy.json`明确指定系统仓库README为索引负责人，日常首页只展示四主入口；普通正文仍遵守最近README索引。
- 校验不能证明平台功能、授课经历或商业事实真实；这类判断仍需来源、日期与明确归属。自动化结果不替代内容审查。

## 暂存区与 CI

本地启用：`git config core.hooksPath system/repository/maintenance/git-hooks`。提交前检查导出**整个暂存区**，包含暂存的规则、脚本与生成物；未暂存修复不能遮住暂存区错误，未暂存新文件也不会被顺手提交。生成内容引用了未暂存的新文件或输入时，暂存快照会缺链接或出现漂移，提交被阻止。

已审查的旧版本可以单独提交，只要它在暂存区自洽。脚本不要求用户把无关工作区改动一并提交。失败后应修复具体问题、重新生成并明确暂存相匹配的输入与输出；不使用自动 `git add`。

[GitHub CI](../../../.github/workflows/context-validation.yml)在Linux和Windows运行同一校验与回归。本地hook提供即时反馈，CI防止未安装hook的环境漏检；启用分支保护需仓库设置另行配置。

## 桌面镜像

沉淀内容直接提交并推送到当前 `main` 分支，不创建 PR。推送后核对远端 commit，并在回复中提供实际推送位置的 GitHub 链接；涉及具体文件时一并提供文件或 commit 链接。

Git hooks中的桌面同步只复制 `system/repository/navigation/STRUCTURE.html`，不重写仓库生成物；Windows桌面不可用时记录延后，后续Git操作再次尝试。手动兼容命令 `powershell -ExecutionPolicy Bypass -File system/repository/maintenance/sync-desktop-structure.ps1` 会显式生成再同步；加 `-Strict` 可将桌面不可用视为错误。
