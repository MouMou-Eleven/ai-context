# AI 培训项目

建委到企业、机关、图书馆、夜校讲 AI 课的长期业务。每家单位或每一场培训是本目录下的一个子目录。

**本目录放什么**：各场次的事实（主办方、受众、需求对接、方案、实际报价、场次安排、授课状态、讲后反馈）。
**不放什么**：可复用的培训接洽、大纲、课件和讲法，统一在[培训与教学](../../domains/training/README.md)维护；给主办方的方案写法见[培训方案与大纲设计](../../domains/training/standards/proposal-and-outline.md)。AI 培训和[会员社群](../paid-community-course/README.md)是两回事。

## 各场次

| 场次 | 主办方 / 受众 | 状态 |
|---|---|---|
| [济南市领导干部 AI 专题培训](jinan-cadre-ai/README.md) | 济南市总工会；各区县副处级以上约 200 人 | 方案设计阶段，授课日期未确认 |
| [济南市图书馆培训](jinan-city-library/README.md) | 济南市图书馆 | 2026-09-16 建委确认；AI 编程那期班次和日期未提供；WorkBuddy 训练营 2026-11 开讲，第 1—3 课已讲，第 4 课 11-23 写入飞书待建委看 |
| [山东省图书馆 · WorkBuddy AI 办公实战课](shandong-library/README.md) | 山东省图书馆；馆内工作人员 | 2026-11-13 大纲交付（90／180 分钟两版），授课日期待确认 |
| [山东电力咨询院 · WorkBuddy 智能体办公实战培训](shandong-electric-consulting/README.md) | 山东电力咨询院；全员，现场约 20 人、线上约 200 人 | 2026-11-16 方案交付建委（2 小时，Skill 为重点，含 AI + CAD），授课日期待定 |
| [中车唐山 · AI 赋能文化品牌宣传专题培训](crrc-tangshan/README.md) | 中车集团子公司（唐山）；宣传部长、专管员，约 100 人 | 2026-11-30 飞书课件交付，待建委看；授课日期待确认 |
| [济南城市建设集团 · WorkBuddy 办公提效实操工作坊](jinan-urban-construction/README.md) | 济南城市建设集团；宣传岗约 60 人 | 2026-11-18 方案交付建委（2 小时含 5 分钟休息，接手江坤的框架）；11-20 已授课，讲后反馈见场次记录 |

**万融委托的场次**（目前是山东电力咨询院、济南城市建设集团）写方案和课件时要软植入 WorkBuddy 企业版推广，口径见[万融委托培训](wanrong-commissioned/README.md)；其他场次不植入。新场次在 README 基本情况里写明委托方。

更多已讲过但还没收进仓库的单位、按课件找资料、归属不明的资料，见[场次索引](sessions-index.md)。每个课题讲哪些知识点、怎么讲，见[培训素材包](../../domains/training/knowledge-pack/README.md)。

## 新的一场怎么沉淀

这一场的事实写在本目录：新建或更新 `<单位英文短名>/README.md`（主办方、委托方、日期、受众、时长、课题、资料链接、授课状态、讲后反馈，不知道的写"待确认"），并在上表和[场次索引](sessions-index.md)各加一行。WorkBuddy 这类工具的按钮、入口、限制写进[WorkBuddy 工具事实](../../domains/training/knowledge-pack/workbuddy-facts.md)，不写在场次里。本目录只放场次记录和简要总结，**不记知识点**：这一场讲的知识点如果是新的，按[素材包 · 怎样补充](../../domains/training/knowledge-pack/README.md#怎样补充)进培训素材包；怎么讲的新做法和一条反馈怎么下结论，按[讲完课怎样沉淀](../../domains/training/standards/README.md#讲完课怎样沉淀)做。

## 讲课电脑上的准备（WorkBuddy）

建委这台讲课电脑和账号上的事实。通用的工具行为（重启、删技能专家的步骤）见[WorkBuddy 工具事实](../../domains/training/knowledge-pack/workbuddy-facts.md#讲课电脑上的准备)。

- 备课时为了自动截图、录屏，用调试端口启动过 WorkBuddy 的，**上课前正常重启一次**（训练营第 3 课、城建工作坊都这样做过）。
- 演示会在建委账号里留下产物，课后可删或停用：
  - 山东电力咨询院课件（2026-11-25）：技能、专家和概算比对工作台课后已按建委要求删掉，课件附件压缩包里留有副本。本机删干净的做法：先退出 WorkBuddy；删 `~/.workbuddy/skills/<技能名>`；专家要删 `plugins/marketplaces/my-experts/plugins/<专家名>`，再从同一 marketplace 的 `.codebuddy-plugin/marketplace.json` 和 `experts/custom/<账号>/experts.json` 里去掉这一项；重启后技能缓存会自己刷新。
  - 训练营第 4 课（2026-11-23）：定时任务“每周一 门店销售周汇总”（开启，每周一 9:00）、技能 gongwen-paiban、已发布的差旅费计算器网站。
  - 城建工作坊（2026-11-20）：技能“城建写稿规范”、定时任务“济南城市建设集团 每日公开报道汇总”（工作日 8:30）。

## 本目录的文件

| 文件 | 内容 |
|---|---|
| [sessions-index.md](sessions-index.md) | 场次索引：按资料身份找课件正文、待归属资料 |
| （已移走）WorkBuddy 工具事实 | 2026-12-01 移到[培训素材包 · WorkBuddy 工具事实](../../domains/training/knowledge-pack/workbuddy-facts.md)：按钮、入口、限制是讲课要用的工具知识，不是场次事实 |
| 各场次子目录 | 见上面“各场次”表；万融委托的植入口径在 [wanrong-commissioned](wanrong-commissioned/README.md) |

## 网站培训案例发布

2026-11-28建委明确要求培训系列封面统一并在线持久化。通过作品网站MCP发布、补发或修改培训案例时，先读 `editorial_guide` / `jianwei://editorial-guide` 的最新正文，以文首任务索引与 `TRAINING-CASE-CONTRACT`（TR-01—TR-07）为准；规则唯一正文在线上MCP，不在仓库另写一份。已保存v21并用新连接验证工具/资源同源返回；四篇既有培训案例原ID只更新封面，正文和分类保护。

本轮增加的是前置索引和专题，不是已部署的按模块读取或服务器自动审美；具体代码需求及自查证据在 `F:\Codex_Workspaces\任务缓存\2026-11-28\培训封面统一与MCP规范更新`。独立代理因连接错误未完成审查，16条触发为主代理覆盖自查，不宣称任意AI百分之百遵守。

## 培训业务的方法入口

接洽、选题、大纲确认、课程开发与授课复盘的总流程见[培训与教学](../../domains/training/README.md)。2026-10-03 按建委确认的业务归属调整：本项目维护场次事实，培训领域维护复用方法，商业化维护跨行业标准。

<!-- generated-related-assets:start -->
<!-- generated-related-assets:end -->

<!-- generated-methods:start -->
## 按实际需要选择方法

由routes.json生成。先判断本次成品和读者，再按下表实际需要读取方法正文；无需点名作者。多种方法可分工，但同一段不拼接相互冲突的结构。没有适用需求时跳过，不能因看到本表就全部加载。

| 需要解决什么 | 方法正文 | 不适用／保留边界 | 成品怎样检查 |
|---|---|---|---|
| 当前无已登记适用方法 | 按实际领域正文判断 | 不根据旧表自动激活 | 核对来源与当前任务 |
<!-- generated-methods:end -->
