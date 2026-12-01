# 宣传片制作入口与适用边界

宣传片按片型分三类，先判断这次是哪一类，再进对应目录。AE、AI 生成、实拍、平面动效、代码包装按本次需求组合。

| 片型 | 目录 | 怎么判断 |
|---|---|---|
| 创赛宣传片 | [创赛宣传片](./competition/README.md) | 大学生创新创业比赛（创赛、大创、科创项目）的介绍和路演视频；其他比赛见[视频入口](../README.md)的比赛分流 |
| 企业宣传片 | [企业宣传片](./enterprise/README.md) | 介绍整个企业：形象、业务、实力 |
| 产品宣传片 | [产品宣传片](./product/README.md) | 介绍一个具体产品：硬件、软件、网站、App、智能体 |

三类共用的工具方法：

| 任务 | 文件 | 使用边界 |
|---|---|---|
| AE 工程、排版、合成，或可编辑参数化动画 | [视频共用方法](../common/README.md)（四种做法怎么选、AE 的改模板判断和 AI 与 AE 协作） | 按工程交付要求选择工具 |
| 写 AI 视频提示词（Seedance / 即梦） | [Seedance](../common/ai-generation/seedance/README.md) | 先读建委实战，再按需查第三方模板；平台能力须重新核验 |
| AI 自己动手剪辑、加包装、出成片 | [视频通用设计与验收](../common/video-craft/README.md) | 片型目录定内容和结构，它管排版、字号、动效和验收 |

## 写入

新单做完，按[写入规范 · 新的工作怎么沉淀](../../../../../system/repository/ingestion-workflow.md#新的工作怎么沉淀)拆成事实、案例、方法三样，放进对应片型目录：案例 `case-*.md` 放该目录，通用做法改该目录的方法文件；提示词经验写进 [Seedance](../common/ai-generation/seedance/README.md)。本 README 只做路由。

<!-- generated-related-assets:start -->
## 相关项目与案例

暂无已登记关联；不能据此断言没有未登记材料。
<!-- generated-related-assets:end -->

<!-- generated-methods:start -->
## 按实际需要选择方法

由methods.json生成。先判断本次成品和读者，再按下表实际需要读取方法正文；无需点名作者。多种方法可分工，但同一段不拼接相互冲突的结构。没有适用需求时跳过，不能因看到本表就全部加载。

| 需要解决什么 | 方法正文 | 不适用／保留边界 | 成品怎样检查 |
|---|---|---|---|
| 实际需要AI生成视频素材、参考图动态化或镜头提示词时；可明确调用，也可按制作环节主动识别，再按镜头意图读具体模板 | [Awesome Seedance 视频提示词方法](../common/ai-generation/seedance/awesome-seedance/README.md) | 纯AE／Remotion动效、仅口播文案、模型介绍或查询不自动套用；不覆盖片型设计、已验证经验或用户保护范围 | 实际读对应模板和一个锚点；核对主体／动作／镜头／声音、当前模型限制和复测状态；有生成产物才做成片验收，失败回写原项目 |
<!-- generated-methods:end -->
