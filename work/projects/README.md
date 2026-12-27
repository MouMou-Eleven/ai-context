# 项目与案例

这里保存具体事情的事实：目标、客户或受众、约定、资料、当前状态、交付与修订。按名称进入项目README，再核对当前事实的权威来源。

这里只放长期项目（一件有目标、持续推进的事）。单次商单的案例放在它证明的那个方法旁边（比如设计案例在设计目录里）；各单位培训场次在 [AI 培训](ai-training/README.md) 项目里；已退出主线的资料进入[归档项目](./archive/README.md)。状态变化记录在项目入口，不因每次暂停或恢复就改路径。

外部培训入口当前是记录容器，不能据此推造企业、图书馆、夜校的具体场次。待归属材料仍在[培训资料](ai-training/sessions-index.md)。会员社群与外训课程分别判断身份。

跨项目可复用做法进入[领域知识](../domains/README.md)，执行能力进入[Skill库](../domains/other/skills/README.md)。正文只存一份，通过登记生成相关领域入口；[项目模板](../../system/repository/templates/project.md)规定最小事实和更新责任。

## 接手项目先核对身份（红线）

一个长期项目只有一个工作根目录，源码、交付包、测试和临时文件都在里面分类，标清当前版本、平台版和本地版。接手聊天时先核对项目名、源码路径、应用和 GitHub 仓库：聊天可能开错窗口，混进来的另一个项目的内容不能当成当前项目的事实。旧副本核验、留好恢复手段后清理。发现串项目时纠正错误记录，不跨项目搬源码、不套用别的项目的版本基线。上下文仓库本身在本机只用 `C:\Users\Administrator\Documents\ai-context` 这一份（ChatGPT 和其他工作区里的副本须先 `git pull` 再用）。

## 外部源码入口

以下保留自迁移前 c28a8e2 的源码位置记录。2026-10-03 已核对作品集 GitHub 目录及其 README；目录存在不代表已同步当前秒哒版本，线上状态须另验：

| 对象 | 已记录位置 | 继续任务时 |
|---|---|---|
| 言剪AI | [MouMou-Eleven/yancut-ai](https://github.com/MouMou-Eleven/yancut-ai) | 先读[上下文项目](./yancut-ai/README.md)，源码以项目当前声明为准 |
| 混世魔牛游戏 | [ai-programming-development](https://github.com/MouMou-Eleven/ai-programming-development)中的`projects/hunshi-moniu/` | 进入该源码目录README，核对基线、测试与状态 |
| 建委JIANWEI 作品集网站 | [ai-programming-development 中的 projects/jianwei-portfolio/](https://github.com/MouMou-Eleven/ai-programming-development/tree/main/projects/jianwei-portfolio)（历史登记） | 2026-10-03 远端 README 为 JIANWEI Digital Field 数字场景网站（建委 2026-11-27 说明：参加美学黑客松做的网站；页面效果推荐组合在该目录 `docs/recommended-effect-combination.md`），不能用来认定秒哒现行版本。见下方项目边界和[数据库约定](#建委作品集的数据库约定) |

**项目边界（红线，建委 2026-10-03 明确纠正，2026-11-13 再次确认）**：建委JIANWEI 作品集网站（建委JIANWEI独立设计师在线平台）与言剪AI（建委的 AI 剪辑项目）是两个独立项目，不要混为一谈。作品集已核实的本地工作树为 `F:/Codex_Workspaces/2026-09-06/c-users-administrator-documents-codex-2026-4/work/r42-app`（非 Git checkout）。接手时先看该目录 AGENTS.md 顶部交接，对照秒哒应用 `app-e6qfpypd02yp` 与[正式站](https://jianwei.appmiaoda.com/)的实际版本，再核对本轮涉及的文件。`F:/桌面文件/言剪AI归档版`、应用 `app-enipq7iozwn5`、v75 和 `MouMou-Eleven/yancut-ai` 均属于言剪AI，不能套用到作品集。即使聊天窗口混入另一项目内容，也应按项目名、源码证据、应用与仓库重新定位，不能跨项目覆盖、制包或推送。`ai-context` 是跨项目上下文仓库，不属于任何一个项目。

新项目登记源码位置、公开范围、基线和待确认项；不复制完整工程到上下文仓库。涉及秒哒分包再读[部署方法](../domains/development/tools/miaoda/workflow.md)。

## 建委作品集的数据库约定

建委于 2026-12-27 确认，百度秒哒可选开发和正式环境共用数据库，也可分别用独立的库。为方便维护，**建委 JIANWEI 作品集选择了共用数据库（单环境）**。保留这个选择，未经建委确认不切换。此决定只适用于本项目。

在开发环境保存业务记录、导入数据或执行数据库迁移，都会直接影响正式库。保留已有作品、素材、会员记录和原文件。开发验证优先只读，写入测试用本地隔离数据，不清库、不用样例覆盖历史内容。涉及线上变更时，按[单环境兼容与备份步骤](../domains/development/tools/miaoda/topics/backend-storage.md)执行。

<!-- generated-projects:start -->
## 当前项目与活动入口

| 类型 | 项目或案例 | 适用领域 |
|---|---|---|
| 长期项目 | [AI 培训](ai-training/README.md) | 培训业务 |
| 项目 | [言剪 AI](yancut-ai/README.md) | 应用开发 |
| 长期项目 | [AI 超级个体陪跑社群](paid-community-course/README.md) | 会员培训与社群经营 |
| 出版项目 | [《飞书高效办公》](feishu-efficient-office/README.md) | 书稿与出版 |
| 项目 | [AI 六十甲子古音律与 IP 孵化](ai-sixty-jiazi-music-ip/README.md) | 文化产品与IP |
<!-- generated-projects:end -->
