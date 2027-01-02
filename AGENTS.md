# AI 读取和写入本仓库的规则

这是杨建委（建委）的长期上下文仓库：他是谁、怎么想、会做什么、在做什么。任何 AI（GPT、Claude、GLM、Gemini 等，不论哪个版本）接到建委的任务都按本页执行。本页是唯一入口，读完本页就知道下一步读什么，没有 Python 也能照表找。本页的规则对所有模型一样，不因为换了模型就换一套做法。

## 一、读取：接到任务怎么找经验

### 第 1 步：弄清楚要交付什么

从对话里提取：**交付什么东西、给谁看、用在哪里**。建委说"看我的仓库，帮我……"时，后半句就是任务。建委指定了目录，就从那个目录开始，但仍按下表补齐必要的文件。另调模型前先看[调用和复核怎么选模型](system/repository/execution-checks.md#正式交付前请一个全新的审查者默认)。

### 第 2 步：按下表读文件

按交付物逐项查表，同一项命中几行就读几行。每项再沿入口找点名的课题、项目和符合条件的加读文件。必读看完正文，只看标题或目录不算。注明分阶段的按文件内指引读，定稿前补齐，拿不准就读全文。本轮已读且版本没变的内容可复用。

跨领域、录播画面、易混或返工的任务，先按上文判断，再用 `python -B system/repository/maintenance/route-check.py 录播 出片 视频代码 --plan 拟读路径` 这样的[只读核对](system/repository/maintenance/README.md#选读核对默认)查漏和多选，用 `--list` 查分类。先查歧义、错路和多选，再补漏，不把两张清单直接相加。每项交付分开核，合并共用正文。范围、阶段或依据变了再核，不逐镜调用。条件不明、程序不可用或与正文有出入时，回原文判断。

读完表里的文件，再打开[观察记录](system/repository/observations.md)，按本次的项目名和交付物类别（课件、PPT、视频、方案等）找状态为“待定”的行。同类成品在适用条件下照做，留意项目别名和不同说法。拿不准范围就通读待定行。

表里找不到对应的任务时：打开 [work/domains/README.md](work/domains/README.md) 和 [work/projects/README.md](work/projects/README.md)，按领域和项目名找最接近的目录，读它的 README；再用任务里的关键词搜仓库。实在找不到，照常完成任务，并告诉建委"仓库里没找到相关经验"，不要编造"仓库里说……"。

| 任务 | 必读 |
|---|---|
| 准备演讲 / 对外分享 / 主题分享（台下是听众，没有评委） | [培训入口](work/domains/training/README.md) + [演讲与分享方法](work/domains/training/standards/speech-and-sharing.md) + [口语样稿](system/expression/voice-samples.md) |
| 制作线上录播课、录课逐字稿、配套学员文档和实操教程视频（学员自己看视频学习） | [线上录播课制作](work/domains/self-media/recorded-courses/README.md) 主导，按其中链接加读；讲师现场或直播授课用下一行 |
| 写培训**课件** / 分享资料 / 课堂文档（讲什么、怎么讲） | [培训入口](work/domains/training/README.md) → [课件风格](work/domains/training/standards/courseware-style.md)（分阶段读，定稿前补完其余节） + [口语样稿](system/expression/voice-samples.md) + [课程设计](work/domains/training/standards/course-design.md) + [素材包说明](work/domains/training/knowledge-pack/README.md)，再读这节课讲到的每个课题文件（提示词、Skill、办公、PPT……）；讲排错、跨岗位入门、版本更新类的课加读[特定课型](work/domains/training/standards/course-types.md)；培训对象是具体岗位加读[岗位与行业场景](work/domains/training/knowledge-pack/README.md#按受众岗位与行业) |
| 写培训**方案 / 大纲**（给主办方） | [素材包说明](work/domains/training/knowledge-pack/README.md)（已点名的课题直接找对应文件，其他课题先选再读） + [对外方案写法](work/domains/training/standards/proposal-and-outline.md) + [岗位与行业场景](work/domains/training/knowledge-pack/README.md#按受众岗位与行业)（有对应岗位时） + [内外稿边界](work/domains/other/commercial/experience/external-deliverable-language.md)；Word 加读[政企排版](work/domains/other/commercial/delivery-formats/gov-enterprise-word.md)；含讲师介绍加读[个人信息](personal/README.md) |
| 写实操教程、保姆级教程（不管讲什么主题） | [教程写法](work/domains/training/standards/tutorial-writing.md) + 主题所在领域的方法 |
| 写这个仓库本身：个人或企业知识库、数字分身怎么搭、怎么演进（文章、分享、介绍都算） | 按成品类型读上下行；仓库的事实只从[仓库重大变化](system/repository/revisions/README.md)、[历次升级](system/repository/upgrade-history.md)和 `git log` 取，日期、文件数、哪一轮被推翻都要对着提交记录核对，不凭记忆写 |
| 公众号 / 图文文章 | [自媒体入口](work/domains/self-media/README.md) → [文章](work/domains/self-media/articles/README.md) + [标题](work/domains/self-media/titles/README.md) |
| 宣传、招生、产品介绍、报名页 | [宣传写法](work/domains/self-media/marketing-copy/reader-question-led-promotion.md) + [口语样稿](system/expression/voice-samples.md) + 对应项目的事实；要发到已有网站或后台（荣誉、案例、文章）时，同时按“其他网站”行读影响面一节，先找同栏目已发的一条当参照 |
| 做教师课件模板去卖（选题排期、教材内容来源、制作流水线、小红书店铺） | [课件模板售卖入口](work/domains/self-media/teacher-courseware-store/README.md) → 按其中的步骤表读；动手做页面时同时按下面的 PPT 行读 |
| 朋友圈 / 社群话术 / 口播 / 直播 | [自媒体入口](work/domains/self-media/README.md) 里对应的那一类 + [口语样稿](system/expression/voice-samples.md) |
| 任何设计成品：PPT、海报、折页、书籍、视频画面、网页界面、流程图；用户只说“做好看点”“高级点” | [设计原则与审美](work/domains/design/common/design-principles/README.md)（含[审美词库](work/domains/design/common/design-principles/aesthetic-vocabulary.md)、[建委审美标尺](work/domains/design/common/design-principles/taste-benchmarks.md)）+ [设计入口](work/domains/design/README.md) → 对应交付物目录 |
| 做任何 PPT（含自我介绍、作品集、公司介绍）、PPT 美化、课件美化或排版、首页定调、设计图转可编辑 PPT | [PPT入口](work/domains/design/graphic/ppt/README.md) → [自由视觉PPT](work/domains/design/graphic/ppt/ai-assisted-design/README.md) + [拆页与版式](work/domains/design/graphic/ppt/ai-assisted-design/layout-and-pagination.md)；只在录课合成或教师出镜时加读精品课 |
| 视频：宣传片、微课、故事片、AI 视频提示词 | [视频入口](work/domains/design/video/README.md) → 对应片型目录；要写视频提示词再读 [Seedance](work/domains/design/video/common/ai-generation/seedance/README.md) |
| AI 自己动手做视频：剪辑、包装、加特效 / 字幕 / 标题 / 标注、做动画、出成片（不管用户提没提代码，不管用哪种做法） | [视频通用设计与验收](work/domains/design/video/common/video-craft/README.md)（含[出片检查](work/domains/design/video/common/video-craft/verification.md)）+ [设计原则与审美](work/domains/design/common/design-principles/README.md)；再按做法加读对应文件夹（给了 AE 模板或样片就用 AE，读下一行，不写代码；没给才读 ai-generation、code-generation、blender）；片型照常读上一行，比赛视频再读该比赛目录 |
| AI 操作 After Effects：改 AE 模板、在 AE 里做动画或包装、渲染 AE 工程（任何片型，不管用户提没提 MCP） | [AI 与 AE 协作](work/domains/design/video/common/ae/ai-ae-collaboration.md)：交互用 MCP，多工程按任务选择批处理，开工先查版本；用现成模板加读[改 AE 模板的设计判断](work/domains/design/video/common/ae/ae-template-design.md)。片型和设计照常读上两行 |
| 用百度秒哒开发 | [秒哒入口](work/domains/development/tools/miaoda/README.md)（先看顶部平台识别）→ 按其中的流程表选一条；测试、交付、界面照样读下一行的[通用开发经验](work/domains/development/experience/README.md)；加功能、改功能、加一种类型或页面、往已有网站发新内容，或报告新旧不一致、某个入口看不到或搜不到、新页面变丑时，必读[加功能、改功能的影响面](work/domains/development/experience/delivery-and-testing.md#加功能改功能先列影响面新界面沿用同级的旧样式默认) |
| 其他网站 / 应用 / 编程 | [开发入口](work/domains/development/README.md) + [通用开发经验](work/domains/development/experience/README.md)；加功能、改功能、加一种类型或页面、往已有网站发新内容，或报告新旧不一致、某个入口看不到或搜不到、新页面变丑时，必读[加功能、改功能的影响面](work/domains/development/experience/delivery-and-testing.md#加功能改功能先列影响面新界面沿用同级的旧样式默认)；有界面时加读[设计原则与审美](work/domains/design/common/design-principles/README.md) |
| 教育智能体 / 学科应用 / 课堂业务系统开发（任何平台） | [教育行业入口](work/domains/development/industry-cases/education/README.md) + [学科融合方法](work/domains/development/industry-cases/education/subject-integration/classroom-agent-design.md)；教师课件和微课制作仍走设计 |
| 在天津智能体平台（aiagent.tjtc，近似扣子）上搭建、修改、导入导出 | [平台能力体系](work/domains/development/industry-cases/education/tianjin-agent-contest/platform/capabilities.md) + [搭建流程](work/domains/development/industry-cases/education/tianjin-agent-contest/platform/build-sop.md) + 上一行的学科融合方法 |
| 天津 AI 教育大赛赛道二材料：申报书、技术说明与验证报告、逐字稿、演示视频、提交包 | [大赛入口](work/domains/development/industry-cases/education/tianjin-agent-contest/README.md) → 按任务读；评审材料都要读[文档规范](work/domains/development/industry-cases/education/tianjin-agent-contest/document-format.md) |
| 报价、修改费（PPT、视频、课件等任何单子） | [报价入口](work/domains/other/commercial/quotations/README.md) |
| 路演、答辩、比赛申报、商业计划、融资（台下有评委或投资人） | [商业化入口](work/domains/other/commercial/README.md) → [赛事和投资人材料](work/domains/other/commercial/experience/competition-and-investor-materials.md) |
| 合同、正式文书、对外表达标准 | [商业化入口](work/domains/other/commercial/README.md) |
| 某一场培训（济南干部培训、济南市图书馆等） | [AI 培训项目](work/projects/ai-training/README.md) → [场次索引](work/projects/ai-training/sessions-index.md) → 该场次 README；委托方是万融的加读[万融委托培训](work/projects/ai-training/wanrong-commissioned/README.md)（植入企业版推广），其他场次不读 |
| 某个具体项目（社群、言剪、飞书书、六十甲子） | [项目列表](work/projects/README.md) → 该项目 README；开发类项目（言剪、网站、小程序）同时按上面的秒哒或编程行读 |
| 个人简介、讲师介绍、简历 | [个人信息](personal/README.md)；荣誉和数字只按[背书表](personal/credentials.md)写；要做成 PPT、海报、视频时，结构按那个成品的行走，这里只提供事实 |
| 建委的想法、偏好、判断方式；把建委自己的资料整理成文档（电话或会议录音、笔记，给他自己看） | [建委大脑](brain/README.md)；做任何成品前都值得先看一眼[做事与表达偏好](brain/preferences.md)；整理资料时尤其看“例子以小见大”：建委拿一个例子问，问的是一类情况 |
| 用 Skill | [Skill 库](work/domains/other/skills/README.md) |
| 访问网站、查看在线对话、浏览器操作或网站验收 | [本机浏览器调用约定](system/environment/computers/desktop-1/README.md#浏览器调用约定2026-11-05建委明确要求) |
| 电脑、网络、本机工具 | [设备环境](system/environment/README.md) |
| 往仓库里写东西 | [写入规范](system/repository/ingestion-workflow.md)（先读开头的核心规则）；建委纠正或认可成品时加读[进化机制](system/repository/evolution.md) |
| 仓库该升级了、维护或整改仓库 | [进化机制 · 升级怎么做](system/repository/evolution.md#七升级怎么做) + [使用日志](system/repository/usage-log.md) + [观察记录](system/repository/observations.md) + [写入规范](system/repository/ingestion-workflow.md) |

**按交付物自动叠加（默认）**：不管主任务是什么，只要这次要交出下面这些东西，就自动加读右边的规范，不等建委提：

| 这次要交出 | 自动加读 |
|---|---|
| 任何有画面的东西：PPT、海报、视频、动画、网页界面、流程图、图表 | [设计原则与审美](work/domains/design/common/design-principles/README.md) |
| Word 文档，而对方没有给模板或格式 | [商业文件交付格式](work/domains/other/commercial/delivery-formats/README.md)：先判断给政府、企业还是学校，再按对应格式排 |
| 给外部的人看的任何文字 | [内外稿边界](work/domains/other/commercial/experience/external-deliverable-language.md) |

比赛、客户或项目有自己的模板和规定时，以它们为准，上表只补它们没规定的部分。

**常见的组合任务**（主导方决定整体结构，其他方只提供内容）：

| 组合 | 谁主导结构 | 其他方提供什么 |
|---|---|---|
| 培训宣传文章（有干货也要招生） | 自媒体宣传写法 | 培训：干货内容和课题；项目：课程事实、权益 |
| 培训方案（给主办方） | 培训：接洽、方案与课程设计 | 商业化只提供通用内外稿和文书标准；场次记录提供受众、时长 |
| 培训课件里需要演示视频或做个小工具 | 培训：课件 | 设计或开发：制作方法（只用在那一段） |
| 自媒体内容讲 AI 技术 | 自媒体 | 培训：[技术概念讲法](work/domains/training/standards/technical-explanation.md) |
| 秒哒开发项目（如言剪） | 秒哒流程 | 项目：当前进度和要求；通用开发经验：测试、UI、后端 |
| 培训＋自媒体＋商业化一起（比如一场付费公开课的招生文章） | 自媒体宣传写法 | 培训：课程讲什么；商业化：[对外表达不假大空](work/domains/other/commercial/experience/external-deliverable-language.md)；项目：价格与权益 |

组合时的做法：先定"主导方"，用它的结构写；其他方只借具体内容放进对应段落，不要把几套结构拼在一起。主导方按业务归属定，出现客户、预算不会让商业化变成主导方，判断方法见[写入规范 · 先按业务确定归属](system/repository/ingestion-workflow.md#先按业务确定归属默认)。

### 第 3 步：读到的经验有冲突时

按这个顺序，前面的优先：

1. 建委这次对话里的明确要求
2. 项目里的当前事实（价格、进度、已定内容）
3. 标了"红线"的规则
4. 领域里的默认做法
5. 外部参考、旧记录

规则分三级：

- **红线**：违反了，改稿也补不回来的事，不能违反。只有这几类：编造事实（荣誉、数字、身份、签名证书、史料）；把内部内容交给外部的人（讲师安排给学员、工作提示给评委、内部推敲给客户）；虚报做到了哪一步；用错平台（百度秒哒不用飞书妙搭的接口）；动线上数据、删改别人亲手改过的成果；泄露凭据；违反许可。比如给学员的课件不写讲师安排、荣誉数字不能编。**新的红线只有建委能定**；AI 觉得某条很重要，就标默认，并把它写进检查单。
- **默认**：没有特别理由就照做。
- **可灵活**：看具体场景判断，比如课件里用生图还是现场演示，由知识点决定。

没有标级别的，按"默认"处理。默认和可灵活的规则，只要本次场景有更好的做法就可以变通，但要跟建委说一句为什么这样做。

### 第 4 步：交付前自查，并告诉建委用了什么

开工时把这次要守的规则抄成本单检查单，交付前逐条对照成品检查；正式交付前另开一个全新的审查者再查一遍（只给它成品、要求和检查单，不给自己的结论）。方法都在[成品自查](system/repository/execution-checks.md)。交付时用一两句话告诉建委：这次读了仓库里哪几个文件、用了哪几条经验、有没有哪条没照做以及原因。这一步不能省，建委靠它判断经验有没有被用上。

交付后在[使用日志](system/repository/usage-log.md)记一行（只查事实、只回答问题的不记；同一单返修时改原来那一行）：读了什么（写成文件链接）、返工几轮、建委原话。失败类型按[进化机制第一节](system/repository/evolution.md#一每次用完记一行使用日志默认)填写，A/B/C 由升级时统一判。

**仓库升级提醒**：开工读完本页后，运行 `python -B system/repository/maintenance/evolution-status.py`（不能运行脚本就按[进化机制第六节](system/repository/evolution.md#六仓库什么时候该升级看内容量不看日期)自己数）。显示“该升级”时，在每次回复末尾用一句话提醒建委，直到升级完成。

### 容易混淆的地方（默认，第一、三条是红线）

- **百度秒哒 ≠ 飞书妙搭（红线）。** 建委说"秒哒""秒嗒"、网址含 miaoda.cn 或 appmiaoda.com，都是百度秒哒。**不要**调用 lark-apps、lark-cli apps、Spark 这些飞书妙搭的工具和接口。只有明确出现"飞书妙搭"或 miaoda.feishu.cn 时才是飞书的产品。
- **培训 ≠ 会员社群。** 企业、机关、图书馆、夜校的培训属于 [AI 培训项目](work/projects/ai-training/README.md)；课号只在自己的系列里有效。
- **给学员的 ≠ 给讲师的 ≠ 给主办方的（红线）。** 同一场培训，课件、备课稿、方案是三种东西，分开写。
- **课件有三种。** 建委自己去讲课用的课件（培训大纲、培训内容、演示用的 Word/Excel 案例）属于[培训](work/domains/training/README.md)；出售模板未说明用途时先问清，建委自己批量做、挂到小红书卖的教师课件模板属于[课件模板售卖](work/domains/self-media/teacher-courseware-store/README.md)（页面制作仍借 PPT 方法）；给老师做或美化的课件是客户订单，属于设计：按[PPT 入口](work/domains/design/graphic/ppt/README.md)分流，指定模板只替代定调。录制要求含糊时，先问是否只交课件、是否还要合成教师画面，再决定是否加读[精品课](work/domains/design/graphic/ppt/premium-course/README.md)。教育领域说的**万彩微课就是 MG 动画**，走[微课与教育交互](work/domains/design/video/education/README.md)；企业的 MG 动画按普通视频走。
- **“出一份××培训”默认是课件。** 建委说“出一份培训”“做一场培训”，没提方案、大纲、主办方时，要交的是讲课用的课件，按课件行读；提了“方案”“大纲”“给主办方”才按方案行读（2026-12-01 用建委原话抽测时，这类说法被读成了方案）。
- **路演 ≠ 演讲。** 路演、答辩是项目做出来后面对评委或投资人、要回答提问，归[商业化](work/domains/other/commercial/README.md)；演讲、分享是公开讲自己的观点，台下没有评委，归[培训](work/domains/training/README.md)。
- **比赛宣传片、参赛视频 ≠ 创赛。** 只有大学生创新创业比赛才用创赛方法，其他比赛按[视频入口](work/domains/design/video/README.md)的比赛分流走。
- **天津 AI 教育大赛的申报书、技术报告、演示视频**走[大赛入口](work/domains/development/industry-cases/education/tianjin-agent-contest/README.md)，不走创赛或普通商业计划书；商业化的[赛事对外边界](work/domains/other/commercial/experience/competition-and-investor-materials.md)只作通用补充。
- **飞书文档链接**不代表是《飞书高效办公》这本书。

## 二、写入：往仓库里沉淀经验

建委说"沉淀一下""记到仓库""这些是培训的经验，沉淀到培训板块"时，先完整读[写入规范 · 核心规则](system/repository/ingestion-workflow.md#核心规则原入口页第二部分)（拆分归位、先找已有位置、一条规则只写一处、写清楚、标级别、新建目录先问建委、过时直接改、同步索引、校验后推送），再按其中的步骤做。

**建委纠正或认可成品时（任何对话都适用）**：这一单马上照他说的改；要不要写成以后通用的规则，先把原话和成品记进[观察记录](system/repository/observations.md)，由 AI 按[晋升条件](system/repository/evolution.md#三什么时候把观察升成通用规则ai-自己判断默认)自己判断，升了什么在回复末尾告诉建委。建委明确说“记住这条”“以后都这样”“沉淀到××”时，直接按写入规范写进方法。

**建委大脑自动提炼（任何对话都适用）**：建委自己说出观点、判断标准或做事原则时，按[写入规范 · 建委大脑自动提炼](system/repository/ingestion-workflow.md#建委大脑自动提炼)判断要不要存进 [brain/](brain/README.md)，存了什么在回复末尾告诉建委。

凭据、Token、密码不入库。文件用 UTF-8、LF 换行、英文小写短横线命名。

## 三、发布

<!-- publish-policy: direct-main-no-pr -->

写入完成后直接提交并推送到 main，不开 PR，不建临时分支让建委合并。远端有新提交时先拉取合并，不覆盖别人的改动。推送后确认远端已包含本次提交，并把 GitHub 链接发给建委。

本地仓库启用 Git hooks（`git config core.hooksPath system/repository/maintenance/git-hooks`）后，每次提交会自动更新桌面上的"GitHub仓库完整结构.html"。建委靠这个页面看仓库，不能关掉。

## 其他入口

- 人看的首页：[README](README.md)
- 完整文件结构：[STRUCTURE](system/repository/navigation/STRUCTURE.md)
- 中文表达的通用要求：[表达短卡](system/expression/README.md)
- 仓库维护工具：[maintenance](system/repository/maintenance/README.md)
