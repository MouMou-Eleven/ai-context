# PPT 设计

## 负责范围

商务汇报、企业演示、路演与课件视觉；信息层级、版式、图表、视觉统一和现场可读性。

## 按内容对象联动

- 建委作为讲师的课程结构、备课和授课经验 → [AI 培训](../../../training/README.md)；具体课表按所属培训项目核验，不能混入会员社群。
- 教师委托的 PPT 微课、教育作品 → [微课设计](../../video/education/README.md)；不因出现“课程”就转为建委授课项目。
- 飞书书稿的出版事实 → [出版入口](../../../../projects/feishu-efficient-office/README.md)。
- AI 生成视觉资产或图文动画 → [AI 设计](../../common/ai-generation-principles.md) 或 [Remotion 能力](../../../other/skills/jianwei-ai-community-remotion-video/README.md)。

只读当前任务的必要依赖，具体项目保存一个主记录。

## 先按约束选择流程

| 场景 | 主流程 | 边界 |
|---|---|---|
| 所有PPT的制作与美化（自由设计，或有教学模板、企业模板等指定模板） | [AI全流程协作](ai-assisted-design/README.md) | 按[已有材料](ai-assisted-design/workflow.md#开工先定位当前阶段默认)接续，由 AI [按页选做法](ai-assisted-design/workflow.md#按页选择制作方法默认) |
| 精品课：要录课合成、教师出镜 | [精品课制作](premium-course/README.md) | 在上一行流程之上，加教师留位、封面保护、逐页录制等精品课要求 |

“有模板”不等于精品课：只有要录课合成、教师出镜时才走精品课。出现“教学设计、语文、参赛课”也不自动等于精品课。所有排版判断都按[设计原则与审美](../../common/design-principles/README.md)。

## 当前状态与维护

现有 8 个案例。自由视觉 4 个：[《山居秋暝》](ai-assisted-design/case-shanju-qiuming.md)（设计图重建可编辑 PPT）、[自我介绍 PPT](ai-assisted-design/case-self-intro-share-deck.md)（代码直出，第三版获建委认可）、[设计图光影重建](ai-assisted-design/case-reference-rebuild-optics.md)（以企业背景单页说明光效、渐变和图文融合的返修）、[定稿图拆分还原对比](ai-assisted-design/case-reference-split-fidelity.md)（同一套 24 页的两种拆法，为什么一种还原度高、一种反复返修）。精品课 4 个：[《角的再认识》](premium-course/case-angle-revisited.md)、[《一幅名扬中外的画》](premium-course/case-famous-painting-page-merge.md)、[《揠苗助长》](premium-course/case-yamiaozhuzhang-layout-and-stroke-animation.md)、[《条纹乖乖》录制剪辑工作台](premium-course/case-tiaowen-guaiguai-recording-workbench.md)。本目录还没有路演类案例。按[联合流程](../../common/production-workflow.md)维护真实事实、方法与验收边界，不根据能力标签补猜结果。

<!-- generated-related-assets:start -->
## 相关项目与案例

| 类型 | 项目或案例 | 适用领域 |
|---|---|---|
| 案例 | [设计图重建的光效与渐变返修](ai-assisted-design/case-reference-rebuild-optics.md) | PPT设计 |
<!-- generated-related-assets:end -->

<!-- generated-methods:start -->
## 按实际需要选择方法

由methods.json生成。先判断本次成品和读者，再按下表实际需要读取方法正文；无需点名作者。多种方法可分工，但同一段不拼接相互冲突的结构。没有适用需求时跳过，不能因看到本表就全部加载。

| 需要解决什么 | 方法正文 | 不适用／保留边界 | 成品怎样检查 |
|---|---|---|---|
| 精品课：要录课合成、教师出镜的课件制作与返修；只有模板没有录课合成的不走 | [精品课制作与验收](premium-course/workflow.md) | 普通商务汇报与自由风格路演；不套用个案费用、字号和人物区域 | 保护最新用户改稿，按任务检查图文适配、箭头轴线与旋转、准确点击句及媒体返回；冻结HTML时不自动同步 |
| 所有 PPT 的制作、美化、拆页、定调、逐页设计和可编辑还原。AI 按材料和页面任务选择做法，指定模板代替首页定调 | [PPT设计：AI全流程协作](ai-assisted-design/workflow.md) | 精品课的录课合成、教师留位与封面保护由精品课主导（页面美化仍用本流程）；已确认稿从当前阶段接续 | 用真实图文试排，核对风格与内容依据、上色和回填差异、原件与图表用途，实测改字、换图、移动和删除。复查共用组件，静态、动画、播放分别验收 |
<!-- generated-methods:end -->
