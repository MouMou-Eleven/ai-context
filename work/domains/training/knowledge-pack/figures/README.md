# 课件配图库：讲到这个知识点，直接拿这张图

建委认可过、能跨场次复用的课件配图。写课件讲到下表的知识点，**直接用这里的原图，不重画、不改画法**。只有内容真变了（比如全景图出了新门类、WorkBuddy 菜单改版），才在原图基础上更新，更新后替换这里的文件并改“最近更新”。

为什么单独存：2026-12 山东省图书馆课件讲全景图时没找到原图，重画了两版（表格、思维导图），建委原话：“我没让你重新绘制，而是直接用之前已经做好的那个图就可以，那个图是一个可以复用的图，除非后面又出新的门类了”。

| 文件 | 知识点 | 用法 | 来源 · 最近更新 |
|---|---|---|---|
| [ai-product-map.png](./ai-product-map.png) | [AI 通识 · 全景图](../foundations/ai-landscape.md) | 中间是 AI，往外是十几类用途，最外侧是代表产品；图下配一张“类别 / 本岗位拿它干什么 / 要注意什么”的表，表按学员岗位换 | 中车 2026-12 课件（建委认可）· 2026-11 版；生成用的源文件没存下来，要更新时在图上改或照原样式重做后替换 |
| [skill-job-pack.png](./skill-job-pack.png) | [Skill · 是什么](../agents/skills.md) | “岗位作业包”类比：规范、范文、工具、模板对应 SKILL.md、references、scripts、assets | 中车 2026-12 课件 · 2026-12 |
| [skill-five-steps.png](./skill-five-steps.png) | [Skill · 回去怎么做五步](../agents/skills.md) | 挑活到迭代的五步，放在 Skill 一节的收尾 | 中车 2026-12 课件 · 2026-12 |
| [workbuddy-create-skill-menu.png](./workbuddy-create-skill-menu.png) | [Skill · 创建](../agents/skills.md)（[WorkBuddy 操作](../tools/workbuddy.md)） | WorkBuddy 新建技能的菜单截图，界面改版后要重截 | WorkBuddy 5.11.3 截图 · 2026-12 |

## 往这里加图

- 只放**跨场次通用**的图：讲的是知识点，不带某一家单位的名字和案例。带单位案例的图（如中车的渐进式披露图里是中车写稿规范）留在那一场，不放这里。
- 加图时在上表加一行，并在对应主题文件那个知识点下写一句“配图：figures/xxx.png”。
- 原图只在某份飞书课件里时：`docs +fetch --detail full` 取图片的 src token，再 `docs +media-download --token <src>` 下载原图（用块 id 下不下来），存进这里再用。
