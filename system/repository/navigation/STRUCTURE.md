# 仓库结构与归类规范

日常从[分级知识导航](./STRUCTURE.html)逐层查看；其中“完整文件”视图保留全部技术文件及第三方快照内部层级。README是目录入口，不在日常树重复为平级业务节点；Skill实体只在完整文件视图展开。下方完整文件树自动生成。

两种视图来自同一套真实文件。日常导航保留知识目录父子关系、使用中文标题并隐藏技术细节，是建委默认浏览入口；完整文件视图更接近GitHub实际文件列表，收在页面的“维护查看”中，供检查配置与源码，不是另一套知识分类。

## 完整文件树

```text
ai-context/
├── README.md  建委日常使用的四个主入口
├── AGENTS.md  AI启动与必要读取规则
├── llms.txt  兼容调用的极短指针，完整任务指南位于系统导航
├── personal/  个人信息与事实
│   ├── business-overview.md  快速了解业务方向及有实践证据的能力概要
│   ├── credentials.md  查找已确认的获奖、荣誉及成果依据
│   ├── evidence/  背书表引用的证书、聘书等原件照片
│   │   ├── lecturer-certificates-and-teaching.jpg  威海OPC一等奖证书、知行商学院聘书与山东高速、能源青年夜校、山东公用水务授课现场拼图
│   │   ├── miaoda-ai-gold-lecturer-2026-05.jpg  百度秒哒 AI 金牌讲师荣誉证书照片（2026年5月签发）
│   │   ├── tencent-workbuddy-opc-practitioner.jpg  图片素材
│   │   └── weibo-ai-creation-camp-2024.jpg  微博2024 AI创造营年度人气奖证书
│   ├── profile.md  了解建委的身份、背景和长期工作方向
│   ├── README.md  个人信息总窗口、索引、写入准则
│   └── timeline.md  按时间查看成长经历与重要阶段变化
├── brain/  建委的认知与判断
│   ├── business-judgment.md  建委看产品、渠道、信任、对标、客户时的八条总原则
│   ├── preferences.md  建委的做事与表达偏好：实在、清楚、和 AI 怎样协作
│   ├── README.md  认知入口、读取路由与写入边界
│   └── thinking-and-decisions.md  思维、判断、框架拆解、学习与决策方式
├── work/  领域知识、项目事实与实践案例
│   ├── domains/  领域知识：这类工作怎样做
│   │   ├── design/  按交付物组织设计制作经验
│   │   │   ├── common/  组合手工设计与AI辅助，统一制作和沉淀流程
│   │   │   │   ├── ai-generation-principles.md  设计中用 AI 生成的五条原则
│   │   │   │   ├── design-principles/  海报、折页、书籍、PPT共用的设计底层规则：层级、构成、骨架、构图、留白、字体、配色、氛围
│   │   │   │   │   ├── aesthetic-vocabulary.md  审美词库：把“好看”翻成气质和设计简报；光影、空间、材质；跨媒介用法
│   │   │   │   │   ├── color.md  明度与辨识度、色调调和、色环配色、面积与数量、颜色气质
│   │   │   │   │   ├── composition.md  点线面、十二种构成、秩序与变化、对比的十个维度、对齐细节
│   │   │   │   │   ├── images-and-charts.md  选图裁切、多图组织、人物朝向、图上压字、图表做法
│   │   │   │   │   ├── information-hierarchy.md  文案分主要、次要、辅助三层，用字号字重拉开，同层统一
│   │   │   │   │   ├── layout-skeleton.md  版心与边距比例、版面率、网格与基线网格、分组、视线流动
│   │   │   │   │   ├── mood.md  高级感、力量感、纤细感、热闹与安静各自的手段
│   │   │   │   │   ├── page-composition.md  单图七种构图、多图四种构图、平衡与重心
│   │   │   │   │   ├── README.md  所有设计共用的审美底座：设计顺序、按问题找专题、生图用法、交付前检查表
│   │   │   │   │   ├── taste-benchmarks.md  建委审美标尺：认可过的成品当下限，真实正反例对照，补规则写不到的判断
│   │   │   │   │   ├── typography.md  字体数量、中西文搭配、字号层级、行距字距行长、字体气质
│   │   │   │   │   └── whitespace.md  留白的作用、大小依据、颜色、延伸，以及在图片上放文字
│   │   │   │   ├── feedback-iteration.md  多轮反馈修改方法：可见问题、每轮一类、退回、授权范围
│   │   │   │   ├── production-workflow.md  从需求到交付组织设计工作，并把经验接回知识库
│   │   │   │   └── README.md  设计共用方法
│   │   │   ├── graphic/  按PPT、海报折页和书籍版式查设计经验
│   │   │   │   ├── book/  查找书籍封面、装帧与内页版式的方法
│   │   │   │   │   └── README.md  书籍装帧与版式设计入口
│   │   │   │   ├── poster-fold/  制作海报、折页等平面宣传物料的经验入口
│   │   │   │   │   └── README.md  海报、折页及平面物料设计入口
│   │   │   │   ├── ppt/  制作演示文稿时查内容组织与视觉设计要求
│   │   │   │   │   ├── ai-assisted-design/  无强制模板PPT从内容拆页、首页定调到可编辑重建的完整协作方法
│   │   │   │   │   │   ├── case-reference-rebuild-optics.md  设计图还原的光带定位、局部边缘光、自然渐变和低噪点照片返修证据
│   │   │   │   │   │   ├── case-reference-split-fidelity.md  职规赛拆分、整页设计反馈与模板取件实测
│   │   │   │   │   │   ├── case-self-intro-share-deck.md  外出分享用自我介绍PPT：代码直出、作品展示页排版纠错与动图素材处理
│   │   │   │   │   │   ├── case-shanju-qiuming.md  山居秋暝报价、视觉迭代、分层制作与未验收边界的单一事实记录
│   │   │   │   │   │   ├── check-components.py  查候选模板的页与分组，核对 PPTX 组件、图片填充与移动删除
│   │   │   │   │   │   ├── component-check.md  模板页检索、组件清单、结构核对与 PowerPoint 副本实测用法
│   │   │   │   │   │   ├── layout-and-pagination.md  拆页、文案分层、素稿上色、比例光影与页面实导检查
│   │   │   │   │   │   ├── prompt-playbook.md  按设计任务和实际参考写生成、上色、重建与返修指令
│   │   │   │   │   │   ├── README.md  按当前阶段发现自由视觉PPT流程，区分精品课并规定维护边界
│   │   │   │   │   │   ├── reference-split.md  模板取件与回填、可编辑还原、照片贴窗、光效分离与样页回测
│   │   │   │   │   │   ├── test-components.py  PPT 组件检查器的跨版式正反例与异常回归测试
│   │   │   │   │   │   └── workflow.md  从现有材料接续，按页选设计做法、试排、制作与验收
│   │   │   │   │   ├── premium-course/  教师委托精品课的模板课件、素材、交互及验收经验
│   │   │   │   │   │   ├── animation-and-geometry.md  按问答安排揭示，联合检查旋转中心、路径尺寸和箭头接合
│   │   │   │   │   │   ├── case-angle-revisited.md  《角的再认识》数学精品课商单案例
│   │   │   │   │   │   ├── case-famous-painting-page-merge.md  一幅名扬中外的画从30页合为27页，按同页容量与课堂顺序判断
│   │   │   │   │   │   ├── case-tiaowen-guaiguai-recording-workbench.md  条纹乖乖录制剪辑工作台：错误版根因、按完整录音重做与动画顺序冲突
│   │   │   │   │   │   ├── case-yamiaozhuzhang-layout-and-stroke-animation.md  揠苗助长22页返修：标题线压字、田字格比例、擦除方向全反与笔顺动画
│   │   │   │   │   │   ├── README.md  按制作任务进入精品课方法与真实案例
│   │   │   │   │   │   ├── recording-guide.md  把最终稿段映射为准确点击口令、翻页和网页媒体操作
│   │   │   │   │   │   ├── visual-design.md  按内容匹配图框与留白，检查透明素材并组织收尾页层级
│   │   │   │   │   │   └── workflow.md  文稿核对、拆页与真实合并、页数确认、模板设计、动画及合成交接
│   │   │   │   │   └── README.md  PPT 设计经验与项目入口
│   │   │   │   └── README.md  平面与演示
│   │   │   ├── README.md  设计制作入口，项目与案例来自统一登记
│   │   │   └── video/  按宣传、教育、故事片型组合制作方法
│   │   │       ├── common/  视频共用方法：通用层加四种做法（AI生成、代码生成、AI操作Blender、AI接入AE），含每个文件夹的写入与触发表
│   │   │       │   ├── ae/  AI接入AE：AI通过MCP操作本机After Effects改模板、做包装、渲染
│   │   │       │   │   ├── ae-template-design.md  改AE模板的设计判断：先设计版面、模板文字组件要用上、只用对应一段、光效对位、改模板验收表
│   │   │       │   │   ├── ai-ae-collaboration.md  AI与AE协作：交互修改与常驻队列、结构清单、分项计时、保持最新、操作与渲染检查、经验写到哪里
│   │   │       │   │   ├── README.md  AI接入AE入口：模板设计判断、MCP协作、弹窗守护各在哪
│   │   │       │   │   └── tools/  目录入口
│   │   │       │   │       └── ae_dialog_guard.py  跨平台维护或执行脚本
│   │   │       │   ├── ai-generation/  AI生成视频：扩散模型文生、图生、参考视频、图加音频，按模型分文件夹
│   │   │       │   │   ├── README.md  AI生成视频入口：什么时候交给模型、Seedance在哪、要可控时先搭白模
│   │   │       │   │   └── seedance/  Seedance 视频提示词唯一目录：建委实战在前，第三方模板库在 awesome-seedance/
│   │   │       │   │       ├── awesome-seedance/  第三方 awesome-seedance 模板与案例库（中英文，已删日文）
│   │   │       │   │       │   ├── lookup.py  只读提取模板、案例原文和复测状态
│   │   │       │   │       │   ├── README.md  能力边界、主动调用、来源与后续沉淀
│   │   │       │   │       │   ├── source/  上游完整快照，共 144 个文件；展开可核查内部层级
│   │   │       │   │       │   │   ├── .claude-plugin/  目录入口
│   │   │       │   │       │   │   │   └── marketplace.json  结构化配置与索引
│   │   │       │   │       │   │   ├── .github/  目录入口
│   │   │       │   │       │   │   │   ├── CODEOWNERS  资料与资源
│   │   │       │   │       │   │   │   ├── pull_request_template.md  说明与资料
│   │   │       │   │       │   │   │   └── workflows/  目录入口
│   │   │       │   │       │   │   │       ├── refresh-site-stats.yml  自动化配置
│   │   │       │   │       │   │   │       ├── update-readme.yml  自动化配置
│   │   │       │   │       │   │   │       └── validate-submissions.yml  自动化配置
│   │   │       │   │       │   │   ├── .gitignore  资料与资源
│   │   │       │   │       │   │   ├── agents/  目录入口
│   │   │       │   │       │   │   │   └── skills/  目录入口
│   │   │       │   │       │   │   │       ├── seedance-3d-cartoon/  目录入口
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── cases.md  说明文档：Case evidence · 3D cartoon character short
│   │   │       │   │       │   │   │       │   └── SKILL.md  3D cartoon character short · 3D 卡通角色短片
│   │   │       │   │       │   │   │       ├── seedance-car-vehicle/  目录入口
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── cases.md  说明文档：Case evidence · Cars and vehicles at speed
│   │   │       │   │       │   │   │       │   └── SKILL.md  Cars and vehicles at speed · 汽车与载具速度片
│   │   │       │   │       │   │   │       ├── seedance-epic-fantasy-scifi/  目录入口
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── cases.md  说明文档：Case evidence · Epic fantasy and sci-fi spectacle
│   │   │       │   │       │   │   │       │   └── SKILL.md  Epic fantasy and sci-fi spectacle · 奇幻科幻大场面
│   │   │       │   │       │   │   │       ├── seedance-fashion-lookbook/  目录入口
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── cases.md  说明文档：Case evidence · Fashion lookbook and portrait film
│   │   │       │   │       │   │   │       │   └── SKILL.md  Fashion lookbook and portrait film · 时尚 lookbook 与人像写真片
│   │   │       │   │       │   │   │       ├── seedance-horror-suspense/  目录入口
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── cases.md  说明文档：Case evidence · Horror and suspense
│   │   │       │   │       │   │   │       │   └── SKILL.md  Horror and suspense · 恐怖悬疑短片
│   │   │       │   │       │   │   │       ├── seedance-meme-comedy/  目录入口
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── cases.md  说明文档：Case evidence · Twist-ending comedy skit
│   │   │       │   │       │   │   │       │   └── SKILL.md  Twist-ending comedy skit · 反转结尾搞笑短片
│   │   │       │   │       │   │   │       ├── seedance-pet-animal/  目录入口
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── cases.md  说明文档：Case evidence · Pets and animals as the lead
│   │   │       │   │       │   │   │       │   └── SKILL.md  Pets and animals as the lead · 宠物动物当主角
│   │   │       │   │       │   │   │       ├── seedance-prompt-library/  目录入口
│   │   │       │   │       │   │   │       │   ├── bin/  目录入口
│   │   │       │   │       │   │   │       │   │   └── install.mjs  资料与资源
│   │   │       │   │       │   │   │       │   ├── CHANGELOG.md  说明文档：Changelog
│   │   │       │   │       │   │   │       │   ├── package.json  结构化配置与索引
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── style-library.md  说明文档：Seedance Prompt Style Library
│   │   │       │   │       │   │   │       │   └── SKILL.md  说明文档：Seedance Prompt Library
│   │   │       │   │       │   │   │       ├── seedance-retro-dv-home-video/  目录入口
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── cases.md  说明文档：Case evidence · Early-2000s DV home video
│   │   │       │   │       │   │   │       │   └── SKILL.md  Early-2000s DV home video · 早年 DV 家庭录像
│   │   │       │   │       │   │   │       ├── seedance-sports-extreme/  目录入口
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── cases.md  说明文档：Case evidence · Sports and extreme stunts
│   │   │       │   │       │   │   │       │   └── SKILL.md  Sports and extreme stunts · 体育与极限运动
│   │   │       │   │       │   │   │       ├── seedance-storyboard-grid-to-video/  目录入口
│   │   │       │   │       │   │   │       │   ├── references/  目录入口
│   │   │       │   │       │   │   │       │   │   └── cases.md  说明文档：Case evidence · Storyboard grid to video
│   │   │       │   │       │   │   │       │   └── SKILL.md  Storyboard grid to video · 分镜网格转视频
│   │   │       │   │       │   │   │       └── seedance-travel-city-walk/  目录入口
│   │   │       │   │       │   │   │           ├── references/  目录入口
│   │   │       │   │       │   │   │           │   └── cases.md  说明文档：Case evidence · Cinematic travel vlog montage
│   │   │       │   │       │   │   │           └── SKILL.md  Cinematic travel vlog montage · 电影感旅行漫游
│   │   │       │   │       │   │   ├── assets/  目录入口
│   │   │       │   │       │   │   │   ├── goodcase-retest-evidence.png  图片素材
│   │   │       │   │       │   │   │   ├── goodcase-seedance-gallery.png  图片素材
│   │   │       │   │       │   │   │   ├── hero.svg  资料与资源
│   │   │       │   │       │   │   │   └── retests/  目录入口
│   │   │       │   │       │   │   │       ├── seedance-25-diner-frozen-time-rewind.jpg  图片素材
│   │   │       │   │       │   │   │       ├── seedance-25-minidv-coffee-asmr-vlog.jpg  图片素材
│   │   │       │   │       │   │   │       └── vlog-c8171f712492.jpg  图片素材
│   │   │       │   │       │   │   ├── code-of-conduct.md  说明文档：Contributor Covenant Code of Conduct
│   │   │       │   │       │   │   ├── contributing.md  说明文档：Contributing to Awesome Seedance
│   │   │       │   │       │   │   ├── data/  目录入口
│   │   │       │   │       │   │   │   ├── case-taxonomy.json  结构化配置与索引
│   │   │       │   │       │   │   │   ├── cases.json  结构化配置与索引
│   │   │       │   │       │   │   │   ├── fixtures/  目录入口
│   │   │       │   │       │   │   │   │   ├── cases.fixture.json  结构化配置与索引
│   │   │       │   │       │   │   │   │   └── style-library.fixture.json  结构化配置与索引
│   │   │       │   │       │   │   │   ├── site.json  结构化配置与索引
│   │   │       │   │       │   │   │   ├── skills.json  结构化配置与索引
│   │   │       │   │       │   │   │   ├── stats.json  结构化配置与索引
│   │   │       │   │       │   │   │   ├── style-library.json  结构化配置与索引
│   │   │       │   │       │   │   │   └── templates-local.json  结构化配置与索引
│   │   │       │   │       │   │   ├── docs/  目录入口
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-0-part-1.md  说明文档：Seedance 2.0 — Full Gallery (Part 1/3)
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-0-part-1.zh.md  Seedance 2.0 — 全量案例（第 1/3 页）
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-0-part-2.md  说明文档：Seedance 2.0 — Full Gallery (Part 2/3)
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-0-part-2.zh.md  Seedance 2.0 — 全量案例（第 2/3 页）
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-0-part-3.md  说明文档：Seedance 2.0 — Full Gallery (Part 3/3)
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-0-part-3.zh.md  Seedance 2.0 — 全量案例（第 3/3 页）
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-5-part-1.md  说明文档：Seedance 2.5 — Full Gallery (Part 1/4)
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-5-part-1.zh.md  Seedance 2.5 — 全量案例（第 1/4 页）
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-5-part-2.md  说明文档：Seedance 2.5 — Full Gallery (Part 2/4)
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-5-part-2.zh.md  Seedance 2.5 — 全量案例（第 2/4 页）
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-5-part-3.md  说明文档：Seedance 2.5 — Full Gallery (Part 3/4)
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-5-part-3.zh.md  Seedance 2.5 — 全量案例（第 3/4 页）
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-5-part-4.md  说明文档：Seedance 2.5 — Full Gallery (Part 4/4)
│   │   │       │   │       │   │   │   ├── gallery-seedance-2-5-part-4.zh.md  Seedance 2.5 — 全量案例（第 4/4 页）
│   │   │       │   │       │   │   │   ├── gallery.md  说明文档：Awesome Seedance — Gallery Index
│   │   │       │   │       │   │   │   ├── gallery.zh.md  Awesome Seedance — 画廊总览
│   │   │       │   │       │   │   │   └── templates/  目录入口
│   │   │       │   │       │   │   │       ├── en/  说明文档：Prompt Templates by Category (25)
│   │   │       │   │       │   │   │       │   ├── 3d-cartoon.md  说明文档：🎨 3D cartoon character short
│   │   │       │   │       │   │   │       │   ├── anime-style-lock.md  说明文档：🎨 Anime and stylized style lock
│   │   │       │   │       │   │   │       │   ├── car-vehicle.md  说明文档：💥 Cars and vehicles at speed
│   │   │       │   │       │   │   │       │   ├── character-reference-lock.md  说明文档：🧱 Reference image identity lock
│   │   │       │   │       │   │   │       │   ├── cinematic-narrative-short.md  说明文档：🎭 Cinematic narrative short
│   │   │       │   │       │   │   │       │   ├── combat-choreography.md  说明文档：💥 Combat choreography
│   │   │       │   │       │   │   │       │   ├── dialogue-performance-beats.md  说明文档：🎭 Dialogue and performance beats
│   │   │       │   │       │   │   │       │   ├── epic-fantasy-scifi.md  说明文档：💥 Epic fantasy and sci-fi spectacle
│   │   │       │   │       │   │   │       │   ├── fashion-lookbook.md  说明文档：🛒 Fashion lookbook and portrait film
│   │   │       │   │       │   │   │       │   ├── handheld-ugc-vlog.md  说明文档：📱 Handheld UGC vlog
│   │   │       │   │       │   │   │       │   ├── horror-suspense.md  说明文档：🎭 Horror and suspense
│   │   │       │   │       │   │   │       │   ├── meme-comedy.md  说明文档：🎭 Twist-ending comedy skit
│   │   │       │   │       │   │   │       │   ├── music-beat-sync-mv.md  说明文档：💥 Beat-synced music video
│   │   │       │   │       │   │   │       │   ├── pet-animal.md  说明文档：📱 Pets and animals as the lead
│   │   │       │   │       │   │   │       │   ├── pov-continuous-take.md  说明文档：📱 First-person continuous take
│   │   │       │   │       │   │   │       │   ├── process-transformation-montage.md  说明文档：🛒 Process and transformation montage
│   │   │       │   │       │   │   │       │   ├── product-commercial-shotlist.md  说明文档：🛒 Cinematic product commercial shot list
│   │   │       │   │       │   │   │       │   ├── README.md  说明文档：Prompt Templates by Category (25)
│   │   │       │   │       │   │   │       │   ├── retro-found-footage.md  说明文档：📱 Early-2000s DV home video
│   │   │       │   │       │   │   │       │   ├── sports-extreme.md  说明文档：💥 Sports and extreme stunts
│   │   │       │   │       │   │   │       │   ├── stop-motion-cadence.md  说明文档：🎨 Stop motion and stepped cadence
│   │   │       │   │       │   │   │       │   ├── storyboard-grid-to-video.md  说明文档：🧱 Storyboard grid to video
│   │   │       │   │       │   │   │       │   ├── time-freeze-rewind.md  说明文档：💥 Time freeze and rewind set piece
│   │   │       │   │       │   │   │       │   ├── timeline-shot-script.md  说明文档：🧱 Second-by-second timeline script
│   │   │       │   │       │   │   │       │   ├── travel-city-walk.md  说明文档：🎭 Cinematic travel vlog montage
│   │   │       │   │       │   │   │       │   └── ugc-creator-review.md  说明文档：🛒 UGC creator review with spoken lines
│   │   │       │   │       │   │   │       └── zh/  分类提示语模板（25 个）
│   │   │       │   │       │   │   │           ├── 3d-cartoon.md  🎨 3D 卡通角色短片
│   │   │       │   │       │   │   │           ├── anime-style-lock.md  🎨 动漫与风格化画风固定
│   │   │       │   │       │   │   │           ├── car-vehicle.md  💥 汽车与载具速度片
│   │   │       │   │       │   │   │           ├── character-reference-lock.md  🧱 参考图身份锁定
│   │   │       │   │       │   │   │           ├── cinematic-narrative-short.md  🎭 电影级叙事短片
│   │   │       │   │       │   │   │           ├── combat-choreography.md  💥 打斗编排
│   │   │       │   │       │   │   │           ├── dialogue-performance-beats.md  🎭 对白与表演节拍
│   │   │       │   │       │   │   │           ├── epic-fantasy-scifi.md  💥 奇幻科幻大场面
│   │   │       │   │       │   │   │           ├── fashion-lookbook.md  🛒 时尚 lookbook 与人像写真片
│   │   │       │   │       │   │   │           ├── handheld-ugc-vlog.md  📱 手持 UGC vlog
│   │   │       │   │       │   │   │           ├── horror-suspense.md  🎭 恐怖悬疑短片
│   │   │       │   │       │   │   │           ├── meme-comedy.md  🎭 反转结尾搞笑短片
│   │   │       │   │       │   │   │           ├── music-beat-sync-mv.md  💥 音乐卡点 MV
│   │   │       │   │       │   │   │           ├── pet-animal.md  📱 宠物动物当主角
│   │   │       │   │       │   │   │           ├── pov-continuous-take.md  📱 第一人称一镜到底
│   │   │       │   │       │   │   │           ├── process-transformation-montage.md  🛒 流程与变换蒙太奇
│   │   │       │   │       │   │   │           ├── product-commercial-shotlist.md  🛒 电影级产品广告分镜
│   │   │       │   │       │   │   │           ├── README.md  分类提示语模板（25 个）
│   │   │       │   │       │   │   │           ├── retro-found-footage.md  📱 早年 DV 家庭录像
│   │   │       │   │       │   │   │           ├── sports-extreme.md  💥 体育与极限运动
│   │   │       │   │       │   │   │           ├── stop-motion-cadence.md  🎨 定格动画与步进节奏
│   │   │       │   │       │   │   │           ├── storyboard-grid-to-video.md  🧱 分镜网格转视频
│   │   │       │   │       │   │   │           ├── time-freeze-rewind.md  💥 时间冻结与倒放奇观
│   │   │       │   │       │   │   │           ├── timeline-shot-script.md  🧱 逐秒时间轴分镜脚本
│   │   │       │   │       │   │   │           ├── travel-city-walk.md  🎭 电影感旅行漫游
│   │   │       │   │       │   │   │           └── ugc-creator-review.md  🛒 UGC 口播测评带货
│   │   │       │   │       │   │   ├── LICENSE  资料与资源
│   │   │       │   │       │   │   ├── package.json  结构化配置与索引
│   │   │       │   │       │   │   ├── README.md  说明文档：Awesome Seedance [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
│   │   │       │   │       │   │   ├── README_zh.md  说明文档：Awesome Seedance [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
│   │   │       │   │       │   │   ├── scripts/  目录入口
│   │   │       │   │       │   │   │   ├── check-links.mjs  资料与资源
│   │   │       │   │       │   │   │   ├── fetch-retest-posters.mjs  资料与资源
│   │   │       │   │       │   │   │   ├── fetch-site-stats.mjs  资料与资源
│   │   │       │   │       │   │   │   ├── generate-readme.mjs  资料与资源
│   │   │       │   │       │   │   │   ├── generate-skill-reference.mjs  资料与资源
│   │   │       │   │       │   │   │   ├── generate-standalone-skills.mjs  资料与资源
│   │   │       │   │       │   │   │   ├── lib/  目录入口
│   │   │       │   │       │   │   │   │   ├── library.mjs  资料与资源
│   │   │       │   │       │   │   │   │   ├── render.mjs  资料与资源
│   │   │       │   │       │   │   │   │   ├── render.test.mjs  资料与资源
│   │   │       │   │       │   │   │   │   ├── sections.mjs  资料与资源
│   │   │       │   │       │   │   │   │   ├── sections.test.mjs  资料与资源
│   │   │       │   │       │   │   │   │   ├── standalone-skill.mjs  资料与资源
│   │   │       │   │       │   │   │   │   ├── standalone-skill.test.mjs  资料与资源
│   │   │       │   │       │   │   │   │   ├── submissions.mjs  资料与资源
│   │   │       │   │       │   │   │   │   ├── submissions.test.mjs  资料与资源
│   │   │       │   │       │   │   │   │   ├── templates.mjs  资料与资源
│   │   │       │   │       │   │   │   │   └── templates.test.mjs  资料与资源
│   │   │       │   │       │   │   │   ├── taxonomy-todo.mjs  资料与资源
│   │   │       │   │       │   │   │   └── validate-submissions.mjs  资料与资源
│   │   │       │   │       │   │   └── submissions/  说明文档：Submissions
│   │   │       │   │       │   │       ├── README.md  说明文档：Submissions
│   │   │       │   │       │   │       └── TEMPLATE.json  结构化配置与索引
│   │   │       │   │       │   ├── template-guide.md  按镜头需求选25类模板及处理冲突
│   │   │       │   │       │   └── upstream.json  第三方来源、固定版本与三类许可
│   │   │       │   │       ├── practical-workflow.md  实战工作流
│   │   │       │   │       ├── prompt-cases.md  提示词案例
│   │   │       │   │       ├── prompt-templates.md  提示词模板
│   │   │       │   │       └── README.md  Seedance 读取顺序、几条要点与片型分工
│   │   │       │   ├── blender/  AI操作Blender：视频四种做法之一，AI写Python驱动三维软件建模、动画、渲染
│   │   │       │   │   ├── modeled-explainer.md  Blender建模解说视频：照片定模型、推近检查、交接工程、配音对齐、验收与量产
│   │   │       │   │   ├── previs-for-ai-video.md  白模预演控AI视频：参考视频复刻或原创白模，定死镜头走位后交给视频模型
│   │   │       │   │   └── README.md  AI操作Blender入口：两种用法、开工前准备与开工指令
│   │   │       │   ├── code-generation/  代码生成动画：按效果类型分门类（三维、成片包装、MG、手绘），门类内再分片型
│   │   │       │   │   ├── 3d-scene/  三维场景与运镜：程序化建模、镜头路线与渲染
│   │   │       │   │   │   ├── camera-motion.md  三维运镜：路线、平滑、速度曲线、转向、避让与运动模糊
│   │   │       │   │   │   ├── README.md  三维适用边界、各片型用法、搭场景与WebGL技术坑
│   │   │       │   │   │   └── visual-toolkit.md  三维科技感元素手法库与分寸
│   │   │       │   │   ├── footage-overlay/  成片上叠加包装：已有视频上逐帧画标注、坐标、面板、名称条
│   │   │       │   │   │   └── README.md  拆素材、定标注、跟踪、分层、各片型用法与常见返修改法
│   │   │       │   │   ├── README.md  代码生成入口：门类总览、读取顺序、交付检查表与外部Skill
│   │   │       │   │   └── workflow.md  所有门类通用：定调、镜头脚本、确定性、渲染管线、迭代节奏
│   │   │       │   ├── README.md  跨片型通用制作经验
│   │   │       │   └── video-craft/  视频通用设计与验收：不管AI生成、代码还是AE都成立的字号、间距、动效、出片检查
│   │   │       │       ├── layout-and-sizing.md  视频画面的安全区、字号换算、间距单位、容器与对齐
│   │   │       │       ├── motion-and-verification.md  动效与节奏：出场间隔、转场与闪、停留时间、跟配音走、画面之间怎么接
│   │   │       │       ├── README.md  视频通用设计与验收入口：什么时候读、和平面原则的联动、做一条视频的顺序
│   │   │       │       └── verification.md  出片检查：先眼睛后数字、黑帧频闪接缝终稿的查法、通用验收表
│   │   │       ├── education/  为教师委托的微课与教育交互作品查制作规范
│   │   │       │   ├── ai-generated-microcourse-video-workflow.md  AI教师微课的音频分段、场景关键图、多镜头提示词与验收方法
│   │   │       │   ├── case-little-leaf-microcourse-mv.md  《小树叶》AI 教师音乐微课商单案例
│   │   │       │   ├── interactive-production-workbench.md  仅微课适用：按教学设计、逐字稿与音频组织分镜、参考图、提示词和验收
│   │   │       │   ├── README.md  微课、精品课、MG 动画与教育课件
│   │   │       │   └── showcase-guidelines.md  展示微课案例时检查受众、措辞和成果表达
│   │   │       ├── promo/  按创赛、企业、产品三类查宣传片的分镜、素材、制作与交付经验
│   │   │       │   ├── competition/  创赛宣传片：分基础概念、AI生视频、AI代码与AE自动化三块，按要做的事读
│   │   │       │   │   ├── ae-template-layout.md  创赛片改模板的专属要求与验收：字幕区、真实签名、证书框收拢、同组统一、主色、创赛专属验收表
│   │   │       │   │   ├── ai-code-ae-pipeline.md  创赛片AI代码与AE自动化：有声初版、分工程批改、按配音入场、镜头修改表与文档返修
│   │   │       │   │   ├── ai-video-generation.md  创赛片AI生视频：片头片尾背景提示词交接、AI片头接AE标题、参考图、照片动态化、调校
│   │   │       │   │   ├── competition-promo-basics.md  创赛片基础：是什么、接单规格、原句画面素材对应、叙事结构、按指向性选做法
│   │   │       │   │   ├── README.md  创赛宣传片入口
│   │   │       │   │   ├── template-catalog.md  创赛片模板类型目录：证书类、排版类、文字效果、数据页、产品案例等类型怎么识别、用在哪、改时注意、验收哪一行
│   │   │       │   │   └── tools/  目录入口
│   │   │       │   │       └── shot-index.py  创赛镜头修改表生成与时码、文字定位
│   │   │       │   ├── enterprise/  企业宣传片：总流程、按信息类型拆镜头、提示词与返修、按风格分
│   │   │       │   │   ├── info-shots.md  企业片按信息类型拆镜头：开篇、数据、荣誉、文化、战略、业务、落版
│   │   │       │   │   ├── prompt-iteration.md  企业片生成镜头的提示词写法与返修
│   │   │       │   │   ├── README.md  企业宣传片入口
│   │   │       │   │   ├── style-tech-blue-gold.md  企业片风格之一：科技蓝金的色彩、包装语言和动效替换
│   │   │       │   │   └── workflow.md  按流程组织企业片制作并检查交付结果
│   │   │       │   ├── product/  产品宣传片：起步做法，待第一单案例验证
│   │   │       │   │   └── README.md  产品宣传片入口与起步做法
│   │   │       │   └── README.md  宣传片入口：按创赛、企业、产品三类分流
│   │   │       ├── README.md  类型索引
│   │   │       ├── revisions/  视频制作方法的方向与适用范围修订
│   │   │       │   ├── 2026-09-18-competition-and-microcourse-scope.md  创赛画面反馈沉淀，微课工作台迁移并收窄适用范围
│   │   │       │   ├── 2026-09-18-competition-opening-visual-rollback.md  撤回全景与扫描包装过度修订，保留机械质感并尝试三维图板
│   │   │       │   ├── 2026-09-21-competition-production-retrospective.md  石墨烯创赛片完工复盘：制作分工、Seedance参考图与多轮失败修正
│   │   │       │   ├── 2026-09-24-awesome-seedance-integration.md  第三方视频库收录、按需读取与既有经验保护
│   │   │       │   └── README.md  视频制作修订记录
│   │   │       └── story/  查找真人故事与漫剧的叙事制作入口
│   │   │           ├── motion-comic.md  漫剧制作入口
│   │   │           └── README.md  真人实拍故事与电影叙事
│   │   ├── development/  查网站、应用与自动化开发的方法及工具
│   │   │   ├── experience/  通用编程经验
│   │   │   │   ├── backend-auth-payment.md  AI 编程通用后端经验：数据存储、登录身份、签名、密钥、支付
│   │   │   │   ├── creative-frontend-prompt-patterns.md  创意前端提示词方法
│   │   │   │   ├── delivery-and-testing.md  AI 编程通用交付与测试：证据分级、干净复建、跨层契约
│   │   │   │   ├── frontend-ui-quality-standards.md  按布局、响应式和交互状态检查前端成品
│   │   │   │   ├── README.md  经验索引
│   │   │   │   └── reference-materials/  编程参考资料
│   │   │   │       ├── creative-frontend-prompts/  按需查看创意界面提示词原文，避免直接当通用规则
│   │   │   │       │   ├── raw/  未经提炼的原文
│   │   │   │       │   │   ├── dark-editorial-portfolio.txt  文本资料
│   │   │   │       │   │   ├── jack-3d-creator-portfolio.txt  文本资料
│   │   │   │       │   │   ├── prmpt-fashion-archive.txt  文本资料
│   │   │   │       │   │   ├── sentinel-spline-3d-hero.txt  文本资料
│   │   │   │       │   │   └── synapsex-video-scrub.txt  文本资料
│   │   │   │       │   └── README.md  创意前端原始提示词索引
│   │   │   │       └── README.md  参考资料索引
│   │   │   ├── industry-cases/  按行业保存应用开发方法和真实实践案例
│   │   │   │   ├── education/  教育智能体：学科融合（通用）＋一个比赛一个文件夹（天津智能体比赛）
│   │   │   │   │   ├── README.md  教育行业三块板块的入口、任务路由与写入规则
│   │   │   │   │   ├── subject-integration/  智能体与学科、课堂融合的通用方法与案例
│   │   │   │   │   │   ├── case-external-a02-a08-chinese.md  A02与A08语文外部课例的可借鉴机制与排除项
│   │   │   │   │   │   ├── case-external-b11-b02-math.md  B11与B02数学外部课例的参考机制和采用边界
│   │   │   │   │   │   ├── classroom-agent-design.md  教学研管评育场景、融合手段、新学科推导与课堂任务链
│   │   │   │   │   │   └── README.md  学科融合入口与融合案例机制对照
│   │   │   │   │   └── tianjin-agent-contest/  天津智能体比赛：指定平台、提交材料、文档规范、演示视频与作品案例
│   │   │   │   │       ├── case-geometry-helper-math.md  数学作品空间与图形探究助手的演进、验证与材料问题
│   │   │   │   │       ├── case-huipingshangai-chinese.md  慧评善改小学语文图文习作评改、修改反馈、教师量规扩充与讲评实测
│   │   │   │   │       ├── case-kindergarten-play-observation.md  幼儿自主游戏图文观察、连续支持与固定工作台的搭建和实测记录
│   │   │   │   │       ├── case-wenyouhuisheng-chinese.md  语文作品文有回声的资源、验证、材料与视频
│   │   │   │   │       ├── demo-video.md  演示视频的逐字稿、录屏、剪辑标注与经验积累区
│   │   │   │   │       ├── document-format.md  申报书与技术报告的评委视角、团队表、统一版式、黑体
│   │   │   │   │       ├── platform/  比赛指定智能体平台（近似扣子）的能力与流程
│   │   │   │   │       │   ├── build-sop.md  登录、导入骨架、修改、验收、评审链接、清理、导出
│   │   │   │   │       │   ├── capabilities.md  资源模块、节点、组合配方、外部扩展与已知坑
│   │   │   │   │       │   └── README.md  比赛指定平台入口
│   │   │   │   │       ├── README.md  比赛入口：文件夹内容、做作品的读取顺序与写入位置
│   │   │   │   │       └── submission-package.md  赛道二要求、提交文件夹、复现材料与交付检查
│   │   │   │   └── README.md  行业应用案例入口与归属边界
│   │   │   ├── README.md  应用开发与自动化入口
│   │   │   └── tools/  编程工具
│   │   │       ├── miaoda/  实战经验
│   │   │       │   ├── basics/  基础与发布
│   │   │       │   │   ├── platform-basics.md  平台基础能力
│   │   │       │   │   ├── publish-channels.md  发布渠道与限制
│   │   │       │   │   └── README.md  基础资料索引
│   │   │       │   ├── development/  开发能力
│   │   │       │   │   ├── README.md  开发资料索引
│   │   │       │   │   ├── skill-as-callable.md  秒哒作为可调用 Skill
│   │   │       │   │   └── skill-development.md  秒哒 Skill 开发
│   │   │       │   ├── facts.md  秒哒当前事实表：会员、限额、计费、版本，唯一出处
│   │   │       │   ├── llms.txt  秒哒最小读取路由
│   │   │       │   ├── pitfalls.md  秒哒真实踩坑：症状、根因、修复与预防
│   │   │       │   ├── prompt-templates.md  首次全量、增量、纯提示词三类可粘贴秒哒提示词
│   │   │       │   ├── README.md  经验索引
│   │   │       │   ├── topics/  秒哒专题：上传、登录、支付、SEO、排错、后端、微信验证
│   │   │       │   │   ├── authentication.md  排查短信登录与手机号身份不一致问题
│   │   │       │   │   ├── backend-storage.md  在应用创建时明确形态和真实后端持久化
│   │   │       │   │   ├── case-benming-shared-backend.md  本命音律两个应用共享后端：本地预打包函数、上传顺序、发布构建坑与可照搬结论
│   │   │       │   │   ├── case-shiyichuang-r9-auth-lock.md  十一创R9认证锁抢占报错、依赖实测、验收遗漏与云端热修保护
│   │   │       │   │   ├── content-rectification.md  内容整改提示词
│   │   │       │   │   ├── payment-case-yungouos-jsapi.md  YunGouOS 微信 JSAPI 支付完整接入案例
│   │   │       │   │   ├── payment.md  在匹配的支付环境中复用已验证集成片段
│   │   │       │   │   ├── README.md  秒哒专题索引
│   │   │       │   │   ├── runtime-diagnostics.md  给云端或移动端故障补诊断日志与证据回传
│   │   │       │   │   ├── seo-optimization.md  SEO 优化经验
│   │   │       │   │   ├── uploads.md  优先核验原生上传限制，再处理大文件与小程序上传
│   │   │       │   │   └── wechat-urlsec-verification.md  微信 URL 安全验证
│   │   │       │   ├── updates/  版本与升级
│   │   │       │   │   ├── README.md  版本资料索引
│   │   │       │   │   └── version-features.md  历史版本能力时间线
│   │   │       │   └── workflow.md  AI × 秒哒协作方法（默认 Ego 自动闭环，建委说手动时只出包）：三条路径、十个阶段的唯一正文
│   │   │       └── README.md  工具索引
│   │   ├── other/  收纳跨行业商业方法及通用Skill能力入口
│   │   │   ├── commercial/  按受众（政府、企业、公益、评委、消费者）和场景（方案、路演、宣传、谈单）组织的对外交付方法
│   │   │   │   ├── delivery-formats/  按场景选择商业文件交付格式
│   │   │   │   │   ├── gov-enterprise-word.md  政府与企业Word方案居中题头及正文排版
│   │   │   │   │   ├── README.md  交付格式索引与新增样式规则
│   │   │   │   │   └── references/  用户选定的版式参考与采用范围
│   │   │   │   │       ├── gov-enterprise-word-reference.png  用户图二政企Word排版参考
│   │   │   │   │       └── README.md  政企Word参考来源与视觉边界
│   │   │   │   ├── experience/  查需求识别、案例表达与对外交付经验
│   │   │   │   │   ├── business-analysis-cards.md  梳理产品信息、渠道选择与竞品对标依据
│   │   │   │   │   ├── business-growth-loop.md  商业增长闭环方法：诊断、渠道适配、信任六步、对标拆解
│   │   │   │   │   ├── case-result-narrative.md  案例选择、结果证明、观点叙事与产品承接
│   │   │   │   │   ├── competition-and-investor-materials.md  为赛事、路演与融资材料核对受众和披露边界
│   │   │   │   │   ├── content-demand-and-conversion.md  从内容反馈识别需求并衔接商业服务
│   │   │   │   │   ├── external-deliverable-language.md  把内部工作说明改为客户或机构可直接使用的成品
│   │   │   │   │   └── README.md  内容经营与商业交付经验索引
│   │   │   │   ├── quotations/  报价：按受众和交付范围评估费用
│   │   │   │   │   ├── method.md  报价方法：范围、受众、返修与价格状态
│   │   │   │   │   ├── price-baselines.md  建委亲述报价基准及适用边界
│   │   │   │   │   └── README.md  报价入口：方法、个人基准与单次评估
│   │   │   │   ├── README.md  跨行业报价、文书格式、对外表达与商业判断标准，具体业务流程回领域
│   │   │   │   └── revisions/  商业交付规则修订与真实反馈
│   │   │   │       ├── 2026-09-17-external-proposal-and-word-format.md  对外方案受众纠错、政企Word格式与反例检查
│   │   │   │       └── README.md  商业交付修订索引
│   │   │   ├── README.md  其他领域与项目索引及准入条件
│   │   │   └── skills/  按任务找Skill，并核对来源、版本与执行条件
│   │   │       ├── anything2explainer/  第三方 MG 科普讲解片 Skill 能力卡（本机安装，非商业许可）
│   │   │       │   ├── README.md  anything2explainer：MG 科普讲解片
│   │   │       │   └── upstream.json  结构化配置与索引
│   │   │       ├── editaplot/  用实验数据制作可编辑的Origin科研图
│   │   │       │   ├── README.md  科研绘图 Skill 的调用、前提与更新方法
│   │   │       │   ├── source/  上游完整快照，共 662 个文件；展开可核查内部层级
│   │   │       │   │   ├── .gitattributes  资料与资源
│   │   │       │   │   ├── .github/  目录入口
│   │   │       │   │   │   ├── CODEOWNERS  资料与资源
│   │   │       │   │   │   ├── dependabot.yml  自动化配置
│   │   │       │   │   │   └── workflows/  目录入口
│   │   │       │   │   │       ├── star-trend.yml  自动化配置
│   │   │       │   │   │       └── tests.yml  自动化配置
│   │   │       │   │   ├── .gitignore  资料与资源
│   │   │       │   │   ├── ASSET_PROVENANCE.md  说明文档：Asset and data provenance
│   │   │       │   │   ├── assets/  目录入口
│   │   │       │   │   │   ├── gallery/  目录入口
│   │   │       │   │   │   │   ├── bar-error-groups.png  图片素材
│   │   │       │   │   │   │   ├── bubble-indexed-size.png  图片素材
│   │   │       │   │   │   │   ├── circular-network.png  图片素材
│   │   │       │   │   │   │   ├── cv-cycles.png  图片素材
│   │   │       │   │   │   │   ├── density-ridgeline3d.png  图片素材
│   │   │       │   │   │   │   ├── diverging-effects.png  图片素材
│   │   │       │   │   │   │   ├── dsc-multi.png  图片素材
│   │   │       │   │   │   │   ├── eis-nyquist.png  图片素材
│   │   │       │   │   │   │   ├── forest-intervals.png  图片素材
│   │   │       │   │   │   │   ├── ftir-temperature-series.png  图片素材
│   │   │       │   │   │   │   ├── gallery-manifest.json  结构化配置与索引
│   │   │       │   │   │   │   ├── heatmap-dense-30x30.png  图片素材
│   │   │       │   │   │   │   ├── heatmap-dense-40x40.png  图片素材
│   │   │       │   │   │   │   ├── heatmap-results.png  图片素材
│   │   │       │   │   │   │   ├── histogram-frozen-bins.png  图片素材
│   │   │       │   │   │   │   ├── horizontal-long-labels.png  图片素材
│   │   │       │   │   │   │   ├── line-error.png  图片素材
│   │   │       │   │   │   │   ├── lsv-multi.png  图片素材
│   │   │       │   │   │   │   ├── medical-agreement.png  图片素材
│   │   │       │   │   │   │   ├── medical-calibration.png  图片素材
│   │   │       │   │   │   │   ├── medical-confusion.png  图片素材
│   │   │       │   │   │   │   ├── medical-decision.png  图片素材
│   │   │       │   │   │   │   ├── medical-grouped-box.png  图片素材
│   │   │       │   │   │   │   ├── medical-longitudinal.png  图片素材
│   │   │       │   │   │   │   ├── medical-pr.png  图片素材
│   │   │       │   │   │   │   ├── medical-raincloud.png  图片素材
│   │   │       │   │   │   │   ├── medical-roc.png  图片素材
│   │   │       │   │   │   │   ├── medical-shap.png  图片素材
│   │   │       │   │   │   │   ├── nmr-comparison.png  图片素材
│   │   │       │   │   │   │   ├── percent-composition.png  图片素材
│   │   │       │   │   │   │   ├── pie-five-parts.png  图片素材
│   │   │       │   │   │   │   ├── pl-steady-state.png  图片素材
│   │   │       │   │   │   │   ├── pl-temperature-series.png  图片素材
│   │   │       │   │   │   │   ├── pl-trpl.png  图片素材
│   │   │       │   │   │   │   ├── radar-multimetric.png  图片素材
│   │   │       │   │   │   │   ├── raw-observations.png  图片素材
│   │   │       │   │   │   │   ├── sankey-flow.png  图片素材
│   │   │       │   │   │   │   ├── scatter-dense.png  图片素材
│   │   │       │   │   │   │   ├── stacked-composition.png  图片素材
│   │   │       │   │   │   │   ├── trajectory3d.png  图片素材
│   │   │       │   │   │   │   ├── trend-progression.png  图片素材
│   │   │       │   │   │   │   ├── uv-vis-multi.png  图片素材
│   │   │       │   │   │   │   ├── uv-vis-tauc.png  图片素材
│   │   │       │   │   │   │   ├── violin-distributions.png  图片素材
│   │   │       │   │   │   │   ├── xas-profiles.png  图片素材
│   │   │       │   │   │   │   ├── xps-comparison.png  图片素材
│   │   │       │   │   │   │   ├── xps-fit.png  图片素材
│   │   │       │   │   │   │   └── xrd-multi.png  图片素材
│   │   │       │   │   │   ├── palettes/  目录入口
│   │   │       │   │   │   │   ├── cards/  目录入口
│   │   │       │   │   │   │   │   ├── amber_lavender.png  图片素材
│   │   │       │   │   │   │   │   ├── blue_coral.png  图片素材
│   │   │       │   │   │   │   │   ├── deep_sea_gold.png  图片素材
│   │   │       │   │   │   │   │   ├── forest_amber.png  图片素材
│   │   │       │   │   │   │   │   ├── navy_cyan_gold.png  图片素材
│   │   │       │   │   │   │   │   ├── navy_ember.png  图片素材
│   │   │       │   │   │   │   │   ├── ocean_coral.png  图片素材
│   │   │       │   │   │   │   │   ├── plum_rose.png  图片素材
│   │   │       │   │   │   │   │   ├── sky_terra.png  图片素材
│   │   │       │   │   │   │   │   └── violet_lime.png  图片素材
│   │   │       │   │   │   │   ├── palette-catalog.json  结构化配置与索引
│   │   │       │   │   │   │   ├── palette-selector-all.zh-CN.png  图片素材
│   │   │       │   │   │   │   └── palette-selector-public.zh-CN.png  图片素材
│   │   │       │   │   │   ├── provenance-manifest.json  结构化配置与索引
│   │   │       │   │   │   ├── star-trend/  目录入口
│   │   │       │   │   │   │   ├── stars.json  结构化配置与索引
│   │   │       │   │   │   │   └── stars.svg  资料与资源
│   │   │       │   │   │   └── support/  目录入口
│   │   │       │   │   │       └── wechat-tip.png  图片素材
│   │   │       │   │   ├── AUTHORS.md  说明文档：Authors and contributors
│   │   │       │   │   ├── CHANGELOG.md  说明文档：Changelog
│   │   │       │   │   ├── CONTRIBUTING.md  说明文档：Contributing
│   │   │       │   │   ├── docs/  目录入口
│   │   │       │   │   │   ├── dependency-inventory.md  说明文档：Verified Python dependency inventory
│   │   │       │   │   │   ├── gallery.en.md  说明文档：Origin 2024b figures generated and reviewed on a live installation
│   │   │       │   │   │   ├── gallery.md  Origin 2024b 实机生成并复核的图形示例
│   │   │       │   │   │   ├── installation.md  安装与环境自检 / Installation
│   │   │       │   │   │   ├── origin-2021-2026-compatibility.md  EditaPlot 的 Origin 2021–2026b 兼容说明
│   │   │       │   │   │   ├── palette-guide.md  科研配色指南
│   │   │       │   │   │   ├── quickstart.en.md  说明文档：English quick start
│   │   │       │   │   │   ├── quickstart.zh-CN.md  中文快速开始
│   │   │       │   │   │   └── release-boundaries.md  发布、隐私与许可边界
│   │   │       │   │   ├── editaplot.cmd  资料与资源
│   │   │       │   │   ├── examples/  目录入口
│   │   │       │   │   │   ├── ambiguous_xy.csv  资料与资源
│   │   │       │   │   │   ├── category_one_series.csv  资料与资源
│   │   │       │   │   │   ├── category_two_series.csv  资料与资源
│   │   │       │   │   │   ├── eis_bode_zh.csv  资料与资源
│   │   │       │   │   │   ├── gallery/  目录入口
│   │   │       │   │   │   │   ├── bar_grouped_error.csv  资料与资源
│   │   │       │   │   │   │   ├── bubble_indexed_size.csv  资料与资源
│   │   │       │   │   │   │   ├── circular_network.csv  资料与资源
│   │   │       │   │   │   │   ├── cv_cycles.csv  资料与资源
│   │   │       │   │   │   │   ├── density_ridgeline3d.csv  资料与资源
│   │   │       │   │   │   │   ├── diverging_effects.csv  资料与资源
│   │   │       │   │   │   │   ├── dsc_multi.csv  资料与资源
│   │   │       │   │   │   │   ├── eis_nyquist.csv  资料与资源
│   │   │       │   │   │   │   ├── forest_intervals.csv  资料与资源
│   │   │       │   │   │   │   ├── ftir_temperature_series.csv  资料与资源
│   │   │       │   │   │   │   ├── grouped_box_medical.csv  资料与资源
│   │   │       │   │   │   │   ├── heatmap_dense_30x30.csv  资料与资源
│   │   │       │   │   │   │   ├── heatmap_dense_40x40.csv  资料与资源
│   │   │       │   │   │   │   ├── heatmap_results.csv  资料与资源
│   │   │       │   │   │   │   ├── histogram_values.csv  资料与资源
│   │   │       │   │   │   │   ├── horizontal_long_labels.csv  资料与资源
│   │   │       │   │   │   │   ├── line_error.csv  资料与资源
│   │   │       │   │   │   │   ├── lsv_multi.csv  资料与资源
│   │   │       │   │   │   │   ├── medical_bland_altman.csv  资料与资源
│   │   │       │   │   │   │   ├── medical_calibration.csv  资料与资源
│   │   │       │   │   │   │   ├── medical_confusion.csv  资料与资源
│   │   │       │   │   │   │   ├── medical_decision.csv  资料与资源
│   │   │       │   │   │   │   ├── medical_paired.csv  资料与资源
│   │   │       │   │   │   │   ├── medical_pr.csv  资料与资源
│   │   │       │   │   │   │   ├── medical_raincloud.csv  资料与资源
│   │   │       │   │   │   │   ├── medical_roc.csv  资料与资源
│   │   │       │   │   │   │   ├── medical_shap_summary.csv  资料与资源
│   │   │       │   │   │   │   ├── nmr_comparison.csv  资料与资源
│   │   │       │   │   │   │   ├── percent_composition.csv  资料与资源
│   │   │       │   │   │   │   ├── pie_five_parts.csv  资料与资源
│   │   │       │   │   │   │   ├── pl_steady_state.csv  资料与资源
│   │   │       │   │   │   │   ├── pl_temperature_series.csv  资料与资源
│   │   │       │   │   │   │   ├── pl_trpl.csv  资料与资源
│   │   │       │   │   │   │   ├── radar_multimetric.csv  资料与资源
│   │   │       │   │   │   │   ├── raw_observations.csv  资料与资源
│   │   │       │   │   │   │   ├── sankey_four_stage.csv  资料与资源
│   │   │       │   │   │   │   ├── scatter_dense.csv  资料与资源
│   │   │       │   │   │   │   ├── stacked_composition.csv  资料与资源
│   │   │       │   │   │   │   ├── trajectory3d.csv  资料与资源
│   │   │       │   │   │   │   ├── trend_progression.csv  资料与资源
│   │   │       │   │   │   │   ├── uv_vis_multi.csv  资料与资源
│   │   │       │   │   │   │   ├── uv_vis_tauc.csv  资料与资源
│   │   │       │   │   │   │   ├── violin_distributions.csv  资料与资源
│   │   │       │   │   │   │   ├── xas_profiles.csv  资料与资源
│   │   │       │   │   │   │   ├── xps_compare.csv  资料与资源
│   │   │       │   │   │   │   ├── xps_fit.csv  资料与资源
│   │   │       │   │   │   │   └── xrd_multi.csv  资料与资源
│   │   │       │   │   │   ├── line_error_zh.csv  资料与资源
│   │   │       │   │   │   ├── sankey_zh.csv  资料与资源
│   │   │       │   │   │   ├── xps_fit.csv  资料与资源
│   │   │       │   │   │   └── xrd_multi.csv  资料与资源
│   │   │       │   │   ├── LICENSE  资料与资源
│   │   │       │   │   ├── NOTICE  资料与资源
│   │   │       │   │   ├── PRIVACY.md  说明文档：Privacy
│   │   │       │   │   ├── pyproject.toml  资料与资源
│   │   │       │   │   ├── README.en.md  说明与资料
│   │   │       │   │   ├── README.md  说明与资料
│   │   │       │   │   ├── release/  目录入口
│   │   │       │   │   │   └── public-release-policy.json  结构化配置与索引
│   │   │       │   │   ├── requirements-runtime.lock  资料与资源
│   │   │       │   │   ├── requirements-runtime.txt  文本资料
│   │   │       │   │   ├── runtime/  目录入口
│   │   │       │   │   │   ├── LICENSE  资料与资源
│   │   │       │   │   │   ├── NOTICE  资料与资源
│   │   │       │   │   │   ├── pyproject.toml  资料与资源
│   │   │       │   │   │   ├── requirements-runtime.lock  资料与资源
│   │   │       │   │   │   ├── requirements-runtime.txt  文本资料
│   │   │       │   │   │   ├── runtime-manifest.json  结构化配置与索引
│   │   │       │   │   │   ├── src/  目录入口
│   │   │       │   │   │   │   └── origin_sciplot/  目录入口
│   │   │       │   │   │   │       ├── __init__.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── __main__.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── app.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── circular_network_layout.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── data_loader.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── heatmap_layout.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── logging_utils.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── main_window.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── origin_backend/  目录入口
│   │   │       │   │   │   │       │   ├── __init__.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── base_style_contract.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── capabilities.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── categorical_renderer.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── density_ridgeline3d_renderer.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── evidence_renderer.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── execution_context.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── export_utils.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── job_queue.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── network_renderer.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── safe_errors.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── scientific_renderer.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── session.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── smoke_test.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── template_capabilities.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── trajectory3d_renderer.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── verify_utils.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   └── version_risks.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── output_manager.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── palette_catalog.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── project_paths.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── reference_adaptation.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── reference_figure.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── reference_style.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── resources/  目录入口
│   │   │       │   │   │   │       │   ├── app_icon.png  图片素材
│   │   │       │   │   │   │       │   └── qss/  目录入口
│   │   │       │   │   │   │       │       └── main.qss  资料与资源
│   │   │       │   │   │   │       ├── scientific_preview.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── scientific_visual.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── scientific_workflow.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── semantic_analysis.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── semantic_contract.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── shap_composite.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── shap_layout.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── template_registry.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── template_service.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── validation/  目录入口
│   │   │       │   │   │   │       │   ├── __init__.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── csv_validator.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   └── schema_models.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── workers/  目录入口
│   │   │       │   │   │   │       │   ├── __init__.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── origin_smoke_worker.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── process_launcher.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   ├── progress_protocol.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       │   └── run_template_worker.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── xps_adaptive.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── xps_preview.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── xps_visual_style.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       ├── xps_workflow.py  跨平台维护或执行脚本
│   │   │       │   │   │   │       └── xrd_semantics.py  跨平台维护或执行脚本
│   │   │       │   │   │   └── templates/  目录入口
│   │   │       │   │   │       ├── bar/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  柱状图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_multi_group.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  柱状图视觉合同
│   │   │       │   │   │       ├── bland_altman/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  视觉合同
│   │   │       │   │   │       ├── bubble/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  气泡图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  气泡图视觉合同
│   │   │       │   │   │       ├── calibration_curve/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  视觉合同
│   │   │       │   │   │       ├── circular_network/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  环形有向加权网络图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── origin_acceptance.md  说明文档：Origin route acceptance — passed
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  环形有向加权网络图视觉合同
│   │   │       │   │   │       ├── confusion_matrix/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  视觉合同
│   │   │       │   │   │       ├── cv/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  CV 数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  CV 视觉合同
│   │   │       │   │   │       ├── decision_curve/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  视觉合同
│   │   │       │   │   │       ├── density_ridgeline3d/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  三维双轮廓密度曲线与基线焦点 mixed-wide 数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── origin_acceptance.md  说明文档：Origin route acceptance — verified 2026-08-01
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  三维双轮廓密度曲线与基线焦点视觉合同
│   │   │       │   │   │       ├── diagnostic_curve/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_pr.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  视觉合同
│   │   │       │   │   │       ├── dsc/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  DSC 数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  DSC 视觉合同
│   │   │       │   │   │       ├── eis/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  EIS 数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_bode.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  EIS 视觉合同
│   │   │       │   │   │       ├── forest/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  森林图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  森林图视觉合同
│   │   │       │   │   │       ├── ftir/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  FTIR / IR 数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  FTIR / IR 视觉合同
│   │   │       │   │   │       ├── grouped_box/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  视觉合同
│   │   │       │   │   │       ├── heatmap/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  热力图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  热力图视觉合同
│   │   │       │   │   │       ├── histogram/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  直方图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  直方图视觉合同
│   │   │       │   │   │       ├── horizontal_bar/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  横向分组条形图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  横向分组条形图视觉合同
│   │   │       │   │   │       ├── line_error/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  带误差折线图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_chinese.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  带误差折线图视觉合同
│   │   │       │   │   │       ├── lsv/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  LSV 数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  LSV 视觉合同
│   │   │       │   │   │       ├── nmr/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  NMR 数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  NMR 视觉合同
│   │   │       │   │   │       ├── paired_trajectory/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  视觉合同
│   │   │       │   │   │       ├── percent_stacked_bar/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  百分比堆叠柱状图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  百分比堆叠柱状图视觉合同
│   │   │       │   │   │       ├── pie/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  二维饼图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  二维饼图视觉合同
│   │   │       │   │   │       ├── pl/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── example_temperature_series.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  视觉合同
│   │   │       │   │   │       ├── radar/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  雷达图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  雷达图视觉合同
│   │   │       │   │   │       ├── raincloud/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  Raincloud 数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  Raincloud 视觉合同
│   │   │       │   │   │       ├── raw_summary/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  原始点汇总图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  原始点汇总图视觉合同
│   │   │       │   │   │       ├── sankey/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  桑基图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  桑基图视觉合同
│   │   │       │   │   │       ├── scatter/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  散点图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_dense.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  散点图视觉合同
│   │   │       │   │   │       ├── shap_summary/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  预计算 SHAP 复合图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  预计算 SHAP 复合图视觉合同
│   │   │       │   │   │       ├── stacked_bar/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  堆叠柱状图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  堆叠柱状图视觉合同
│   │   │       │   │   │       ├── trajectory3d/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  三维多条件 Nyquist 轨迹数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── origin_acceptance.md  说明文档：Origin 10.15 route acceptance
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  三维多条件 Nyquist 轨迹视觉合同
│   │   │       │   │   │       ├── trend/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  趋势折线图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  趋势折线图视觉合同
│   │   │       │   │   │       ├── uv_vis/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_multi_spectrum.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  视觉合同
│   │   │       │   │   │       ├── violin/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  小提琴图数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  小提琴图视觉合同
│   │   │       │   │   │       ├── xas/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  XAS 数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  XAS 视觉合同
│   │   │       │   │   │       ├── xps/  目录入口
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   └── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       ├── xps_adaptive/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  说明文档：XPS Adaptive Data Contract
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   └── visual_contract.md  说明文档：XPS Adaptive Visual Contract
│   │   │       │   │   │       ├── xps_c1s_fit/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  XPS C 1s CSV 数据合同
│   │   │       │   │   │       │   ├── example_noisy.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── preview.png  图片素材
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── tests/  目录入口
│   │   │       │   │   │       │   │   ├── invalid_duplicate_columns.csv  资料与资源
│   │   │       │   │   │       │   │   ├── invalid_empty_rows.csv  资料与资源
│   │   │       │   │   │       │   │   ├── invalid_missing_column.csv  资料与资源
│   │   │       │   │   │       │   │   ├── invalid_non_numeric.csv  资料与资源
│   │   │       │   │   │       │   │   ├── invalid_wrong_range.csv  资料与资源
│   │   │       │   │   │       │   │   ├── valid_xps_chinese_filename.csv  资料与资源
│   │   │       │   │   │       │   │   ├── valid_xps_dense_points.csv  资料与资源
│   │   │       │   │   │       │   │   ├── valid_xps_noisy.csv  资料与资源
│   │   │       │   │   │       │   │   └── valid_xps_standard.csv  资料与资源
│   │   │       │   │   │       │   └── visual_contract.md  XPS C 1s 视觉合同
│   │   │       │   │   │       ├── xps_compare/  目录入口
│   │   │       │   │   │       │   ├── data_contract.md  XPS 多谱线对比数据合同
│   │   │       │   │   │       │   ├── data_template.csv  资料与资源
│   │   │       │   │   │       │   ├── example_standard.csv  资料与资源
│   │   │       │   │   │       │   ├── manifest.yaml  自动化配置
│   │   │       │   │   │       │   ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── schema.json  结构化配置与索引
│   │   │       │   │   │       │   ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── visual_contract.md  XPS 多谱线对比视觉合同
│   │   │       │   │   │       └── xrd/  目录入口
│   │   │       │   │   │           ├── data_contract.md  XRD 数据合同
│   │   │       │   │   │           ├── data_template.csv  资料与资源
│   │   │       │   │   │           ├── example_gsas_powder.csv  资料与资源
│   │   │       │   │   │           ├── example_gsas_publication.csv  资料与资源
│   │   │       │   │   │           ├── example_standard.csv  资料与资源
│   │   │       │   │   │           ├── manifest.yaml  自动化配置
│   │   │       │   │   │           ├── runner.py  跨平台维护或执行脚本
│   │   │       │   │   │           ├── schema.json  结构化配置与索引
│   │   │       │   │   │           ├── service.py  跨平台维护或执行脚本
│   │   │       │   │   │           └── visual_contract.md  XRD 视觉合同
│   │   │       │   │   ├── SECURITY.md  说明文档：Security policy
│   │   │       │   │   ├── skill/  目录入口
│   │   │       │   │   │   └── editaplot/  目录入口
│   │   │       │   │   │       ├── agents/  目录入口
│   │   │       │   │   │       │   └── openai.yaml  自动化配置
│   │   │       │   │   │       ├── assets/  目录入口
│   │   │       │   │   │       │   └── palettes/  目录入口
│   │   │       │   │   │       │       ├── cards/  目录入口
│   │   │       │   │   │       │       │   ├── amber_lavender.png  图片素材
│   │   │       │   │   │       │       │   ├── blue_coral.png  图片素材
│   │   │       │   │   │       │       │   ├── deep_sea_gold.png  图片素材
│   │   │       │   │   │       │       │   ├── forest_amber.png  图片素材
│   │   │       │   │   │       │       │   ├── navy_cyan_gold.png  图片素材
│   │   │       │   │   │       │       │   ├── navy_ember.png  图片素材
│   │   │       │   │   │       │       │   ├── ocean_coral.png  图片素材
│   │   │       │   │   │       │       │   ├── plum_rose.png  图片素材
│   │   │       │   │   │       │       │   ├── sky_terra.png  图片素材
│   │   │       │   │   │       │       │   └── violet_lime.png  图片素材
│   │   │       │   │   │       │       ├── palette-catalog.json  结构化配置与索引
│   │   │       │   │   │       │       ├── palette-selector-all.zh-CN.png  图片素材
│   │   │       │   │   │       │       └── palette-selector-public.zh-CN.png  图片素材
│   │   │       │   │   │       ├── LICENSE  资料与资源
│   │   │       │   │   │       ├── NOTICE  资料与资源
│   │   │       │   │   │       ├── references/  目录入口
│   │   │       │   │   │       │   ├── chart-selection.md  说明文档：Chart selection and support levels
│   │   │       │   │   │       │   ├── data-contracts.md  说明文档：Data contracts
│   │   │       │   │   │       │   ├── figure-contract.md  说明文档：Publication-informed Origin figure contract
│   │   │       │   │   │       │   ├── origin-safety.md  说明文档：Origin Automation safety gate
│   │   │       │   │   │       │   ├── palettes.md  科研配色选择合同
│   │   │       │   │   │       │   ├── reference-figures.md  说明文档：Reference-figure adaptation
│   │   │       │   │   │       │   ├── runtime.md  说明文档：Runtime and launcher
│   │   │       │   │   │       │   ├── semantic-understanding.md  说明文档：Scientific data understanding and element confirmation
│   │   │       │   │   │       │   ├── showcase.md  说明文档：Showcase policy
│   │   │       │   │   │       │   └── verification.md  说明文档：Origin delivery verification
│   │   │       │   │   │       ├── scripts/  目录入口
│   │   │       │   │   │       │   ├── bootstrap_editaplot.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── editaplot.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   ├── editaplot_core.py  跨平台维护或执行脚本
│   │   │       │   │   │       │   └── requirements-runtime.lock  资料与资源
│   │   │       │   │   │       └── SKILL.md  说明文档：EditaPlot
│   │   │       │   │   ├── SUPPORT.md  说明文档：Support scope
│   │   │       │   │   ├── tests/  目录入口
│   │   │       │   │   │   ├── test_axis_title_attachments.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_circular_network_layout.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_circular_network_preview_core.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_circular_network_workflow.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_density_ridgeline3d_renderer.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_density_ridgeline3d_showcase.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_density_ridgeline3d_template.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_density_ridgeline3d_workflow.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_editaplot.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_gsas_data_loader.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_gui_worker_launch_contract.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_heatmap_density.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_material_spectroscopy.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_network_renderer_plan.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_2021_2026_compatibility_documentation.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_capabilities.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_compatibility_reports.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_doctor.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_execution_context.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_geometry_compatibility.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_job_queue.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_safety_documentation.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_session.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_smoke.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_smoke_cli.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_startup_recovery.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_version_risk_integration.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_origin_version_risks.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_performance_guidance.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_progress_protocol.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_public_release_gate.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_public_template_alignment.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_reference_adaptation.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_reference_figure.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_reference_style.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_reference_workflow_core.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_safe_errors.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_semantic_analysis.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_semantic_contract.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_semantic_contract_parsing.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_semantic_workflow_core.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_shap_summary_preview_renderer.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_shap_summary_semantics.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_shap_summary_workflow.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_star_trend.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_style_choice_documentation.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_sync_public_gallery.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_template_capabilities.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_worker_done_payload.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_xps_fixed_runner_style.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_xps_ignored_columns_runner.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_xps_preview_style.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_xps_visual_style_cli.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_xps_visual_style_contract.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_xrd_rietveld_renderer.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── test_xrd_rietveld_workflow.py  跨平台维护或执行脚本
│   │   │       │   │   │   └── test_xrd_semantics.py  跨平台维护或执行脚本
│   │   │       │   │   ├── THIRD_PARTY_NOTICES.md  说明文档：Third-party runtime notices
│   │   │       │   │   └── tools/  目录入口
│   │   │       │   │       ├── build_asset_provenance.py  跨平台维护或执行脚本
│   │   │       │   │       ├── build_palette_assets.py  跨平台维护或执行脚本
│   │   │       │   │       ├── build_runtime_manifest.py  跨平台维护或执行脚本
│   │   │       │   │       ├── build_showcase.py  跨平台维护或执行脚本
│   │   │       │   │       ├── build_star_trend.py  跨平台维护或执行脚本
│   │   │       │   │       ├── generate_showcase_data.py  跨平台维护或执行脚本
│   │   │       │   │       ├── sync_public_gallery.py  跨平台维护或执行脚本
│   │   │       │   │       └── verify_public_release.py  跨平台维护或执行脚本
│   │   │       │   └── upstream.json  上游仓库、分支、commit 与许可
│   │   │       ├── jianwei-ai-community-remotion-video/  用脚本或参考图制作可编辑的Remotion参数化动画
│   │   │       │   ├── README.md  建委 AI 社群 Remotion 视频 Skill 说明
│   │   │       │   ├── skill/  可直接安装的完整 Skill
│   │   │       │   │   ├── agents/  目录入口
│   │   │       │   │   │   └── openai.yaml  自动化配置
│   │   │       │   │   ├── references/  目录入口
│   │   │       │   │   │   ├── background-fidelity-contract.md  参考图背景保真契约
│   │   │       │   │   │   ├── deterministic-layout-contract.md  说明文档：Deterministic layout contract
│   │   │       │   │   │   ├── director-console-contract.md  导演台稳定输出契约
│   │   │       │   │   │   ├── director-strategy.md  动效导演策略
│   │   │       │   │   │   ├── input-and-image-analysis.md  输入与图片分析
│   │   │       │   │   │   ├── internal-production-brief.schema.json  结构化配置与索引
│   │   │       │   │   │   ├── motion-blueprint.schema.json  结构化配置与索引
│   │   │       │   │   │   ├── motion-direction.md  动效导演规则
│   │   │       │   │   │   ├── output-contract.md  Motion Blueprint 输出契约
│   │   │       │   │   │   ├── parameterization-contract.md  参数化与 Studio 编辑契约
│   │   │       │   │   │   ├── prompt-expansion-contract.md  内部导演执行稿与二次加工契约
│   │   │       │   │   │   ├── quality-gates.md  质量门槛
│   │   │       │   │   │   ├── reference-fidelity-contract.md  参考图保真契约
│   │   │       │   │   │   ├── remotion-contract.md  Remotion 实施契约
│   │   │       │   │   │   ├── remotion-only-director-contract.md  说明文档：Remotion-only director contract
│   │   │       │   │   │   ├── render-performance-contract.md  渲染性能与交付流程契约
│   │   │       │   │   │   └── visibility-and-clipping-contract.md  文字与关键元素完整可见契约
│   │   │       │   │   ├── scripts/  目录入口
│   │   │       │   │   │   ├── audit_reference_render_path.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── check_layout_stability.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── check_settle_continuity.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── check_visibility_report.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── compare_background_regions.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── compare_reference_frame.py  跨平台维护或执行脚本
│   │   │       │   │   │   ├── validate_blueprint.py  跨平台维护或执行脚本
│   │   │       │   │   │   └── validate_production_brief.py  跨平台维护或执行脚本
│   │   │       │   │   └── SKILL.md  建委 AI 社群视频制作 Skill
│   │   │       │   └── upstream.json  规范参考与维护策略
│   │   │       ├── jianwei-ai-learning-community-workbench/  根据职业与实际场景设计AI工作台和产品流程
│   │   │       │   ├── README.md  通用身份适配型工作台设计 Skill 说明
│   │   │       │   ├── skill/  可直接安装的完整 Skill
│   │   │       │   │   ├── agents/  目录入口
│   │   │       │   │   │   └── openai.yaml  自动化配置
│   │   │       │   │   ├── references/  目录入口
│   │   │       │   │   │   ├── conversation-protocol.md  首轮提问协议
│   │   │       │   │   │   ├── design-system.md  视觉、交互与跨端系统
│   │   │       │   │   │   ├── quality-gate.md  交付前品控门
│   │   │       │   │   │   └── role-adaptation.md  身份适配与工作台骨架
│   │   │       │   │   └── SKILL.md  身份适配工作台设计 Skill
│   │   │       │   └── upstream.json  来源、版本与维护策略
│   │   │       ├── qingyun-ip-poster/  青云 IP Poster 海报视觉 Skill
│   │   │       │   ├── README.md  调用方式、适用范围、事实与许可边界
│   │   │       │   ├── skill/  上游完整快照，共 26 个文件；展开可核查内部层级
│   │   │       │   │   ├── .gitignore  资料与资源
│   │   │       │   │   ├── agents/  目录入口
│   │   │       │   │   │   └── openai.yaml  自动化配置
│   │   │       │   │   ├── assets/  目录入口
│   │   │       │   │   │   ├── case-studies/  目录入口
│   │   │       │   │   │   │   ├── wang-lei-after-account-grid.jpg  图片素材
│   │   │       │   │   │   │   └── wang-lei-before-account-grid.jpg  图片素材
│   │   │       │   │   │   └── style-references/  目录入口
│   │   │       │   │   │       ├── 01-black-neon-green.png  图片素材
│   │   │       │   │   │       ├── 02-ivory-editorial.png  图片素材
│   │   │       │   │   │       ├── 03-graphite-thought-leader.png  图片素材
│   │   │       │   │   │       ├── 04-high-contrast-closeup.png  图片素材
│   │   │       │   │   │       ├── 05-black-gold-authority.png  图片素材
│   │   │       │   │   │       ├── 06-cyber-xianxia-character-dossier-light.png  图片素材
│   │   │       │   │   │       ├── 07-keynote-manifesto-dark.png  图片素材
│   │   │       │   │   │       ├── 08-cyber-xianxia-worldview-keyart-dark.png  图片素材
│   │   │       │   │   │       ├── 09-guest-manifesto-orange-cap.png  图片素材
│   │   │       │   │   │       ├── 10-event-lineup-monumental.png  图片素材
│   │   │       │   │   │       ├── 11-guest-manifesto-orange-suit.png  图片素材
│   │   │       │   │   │       └── 12-guest-manifesto-purple.png  图片素材
│   │   │       │   │   ├── README.en.md  说明文档：Qingyun IP Poster
│   │   │       │   │   ├── README.md  说明文档：Qingyun IP Poster
│   │   │       │   │   ├── README.zh-CN.md  Qingyun IP Poster · 中文说明
│   │   │       │   │   ├── references/  目录入口
│   │   │       │   │   │   ├── design-system.md  Qingyun 海报设计系统
│   │   │       │   │   │   ├── failure-modes.md  常见失败模式与修复
│   │   │       │   │   │   ├── intake-guide.md  素材引导与模式选择
│   │   │       │   │   │   ├── prompt-compiler.md  图像层与排版层指令编译
│   │   │       │   │   │   ├── quality-checklist.md  海报交付质量检查
│   │   │       │   │   │   └── version-matrix.md  版本矩阵与系列差异控制
│   │   │       │   │   └── SKILL.md  说明文档：Qingyun IP Poster · Visual System Edition
│   │   │       │   └── upstream.json  上游仓库、固定 commit、版本与更新规则
│   │   │       ├── README.md  Skill 实体索引、来源与更新规则
│   │   │       └── video-shotcraft/  第三方产品宣传片 Skill 能力卡（本机安装，Apache 2.0）
│   │   │           ├── README.md  video-shotcraft：产品宣传片镜头库
│   │   │           └── upstream.json  结构化配置与索引
│   │   ├── README.md  设计、开发、培训、自媒体和其他领域的知识入口
│   │   ├── self-media/  按文章、口播、宣传和运营任务查创作经验
│   │   │   ├── articles/  组织公众号等文章与图文内容，按读者需要展开
│   │   │   │   └── README.md  文章内容方法与素材入口
│   │   │   ├── community-copy/  撰写群公告、社群沟通和群内话术
│   │   │   │   └── README.md  社群文案与话术入口
│   │   │   ├── experience/  沉淀账号经营、内容复盘与外部可借鉴经验
│   │   │   │   ├── media-growth.md  账号增长与内容规划
│   │   │   │   ├── outcome-and-motivation.md  成果展示、用户动机与知识分层
│   │   │   │   └── README.md  自媒体经验索引
│   │   │   ├── live-sales/  组织直播话术与销售内容，关联真实产品事实
│   │   │   │   └── README.md  直播销售与转化入口
│   │   │   ├── marketing-copy/  用读者关心的问题组织介绍页和推广内容
│   │   │   │   ├── reader-question-led-promotion.md  从报名者真实问题组织宣传内容，含改稿证据与验收
│   │   │   │   └── README.md  营销文案与推广文章入口
│   │   │   ├── moments-copy/  撰写适合朋友圈阅读和个人IP表达的内容
│   │   │   │   └── README.md  朋友圈文案入口
│   │   │   ├── README.md  内容传播与个人IP经营入口
│   │   │   ├── recorded-courses/  先写能照着录的飞书课件，再按实录制作画面，已有课按问题返修
│   │   │   │   ├── case-script-to-screen.md  对照讲稿、配图与视频，查阅跨选题写法和旧课镜头返修实例
│   │   │   │   ├── code-rendered-demo.md  核对真实界面，按实录控制输入、点击、推镜和反馈，附可复用工程
│   │   │   │   ├── mg-style-library.md  代码化 MG 的 15 种风格清单、系列课与自媒体口播的选风格规则和用法
│   │   │   │   ├── production-workflow.md  从选题、逐字稿和录前试演，到按实录配画面、改旧课和验收
│   │   │   │   ├── README.md  按新选题、改旧稿、已有录音、配画面和审查选择下一步
│   │   │   │   └── review-prompt.md  按已有材料逐段查稿、查画面，给出可替换的原句、镜头和复验位置
│   │   │   ├── teacher-courseware-store/  用AI流水线量产对应最新教材的教师课件模板，在小红书开店售卖
│   │   │   │   ├── content-sources-and-calendar.md  教材内容从哪来，按学期上下册提前上新的时效规则
│   │   │   │   ├── market-and-products.md  为什么做教师课件、三种课件类型、按学段定风格
│   │   │   │   ├── production-pipeline.md  从教材到教学设计、大纲、生图美化、拆层可编辑的六步
│   │   │   │   └── README.md  课件模板生意总览：全流程、每步读哪、待定项
│   │   │   ├── titles/  为自媒体选题拟标题，并诊断和比较候选
│   │   │   │   ├── README.md  标题方法与素材入口
│   │   │   │   └── title-matrix/  第三方中文标题Skill：生成、诊断、评审与复盘
│   │   │   │       ├── README.md  Title Matrix · 标题矩阵 Skill
│   │   │   │       ├── source/  上游完整快照，共 12 个文件；展开可核查内部层级
│   │   │   │       │   ├── .claude-plugin/  目录入口
│   │   │   │       │   │   └── plugin.json  结构化配置与索引
│   │   │   │       │   ├── .gitignore  资料与资源
│   │   │   │       │   ├── LICENSE  资料与资源
│   │   │   │       │   ├── README.md  Title Matrix 标题矩阵
│   │   │   │       │   └── skills/  目录入口
│   │   │   │       │       └── title-matrix/  Title Matrix 标题矩阵
│   │   │   │       │           ├── agents/  目录入口
│   │   │   │       │           │   └── openai.yaml  自动化配置
│   │   │   │       │           ├── data/  目录入口
│   │   │   │       │           │   └── .gitkeep  资料与资源
│   │   │   │       │           ├── LICENSE  资料与资源
│   │   │   │       │           ├── README.md  Title Matrix 标题矩阵
│   │   │   │       │           ├── references/  目录入口
│   │   │   │       │           │   ├── evidence.md  证据分级与研究出处
│   │   │   │       │           │   ├── platforms.md  落点细则与字数核验
│   │   │   │       │           │   └── review-and-library.md  复盘模式与案例库
│   │   │   │       │           └── SKILL.md  一稿多发标题矩阵
│   │   │   │       └── upstream.json  结构化配置与索引
│   │   │   └── video-scripts/  撰写口播与短视频脚本，按需衔接制作方法
│   │   │       ├── README.md  口播与短视频脚本入口
│   │   │       ├── script-patterns.md  脚本结构模式
│   │   │       └── voice-cloning.md  为建委本人克隆配音选择语气、生成引擎和验收方法
│   │   └── training/  查备课、学员资料与复盘方法，先区分授课系列
│   │       ├── knowledge-pack/  培训素材包：按课题分好的知识点（讲什么）
│   │       │   ├── agents/  智能体功能：Skill、专家与专家团、连接器与 MCP、定时任务，让 AI 持续替人干活的几样能力
│   │       │   │   ├── connectors-and-mcp.md  连接器与 MCP：是什么、怎么接、怎么确认接上，接微信和企业微信
│   │       │   │   ├── experts.md  专家与专家团：各是什么、怎么用，和技能三者的区别对照表
│   │       │   │   ├── scheduled-tasks.md  定时任务：什么活适合、怎么配置、配置时注意什么
│   │       │   │   └── skills.md  Skill 十三个知识点：是什么、结构、创建、调用、迭代、找现成、压缩包安装、卸载、分享，附推荐讲课顺序
│   │       │   ├── audiences/  按受众：一个岗位或行业一个文件，写这类学员的日常活儿、适合的场景和专属风险
│   │       │   │   ├── power-engineering.md  电力工程咨询：设计、技经、项目管理岗位的日常活儿、可交给 AI 的场景与专属风险
│   │       │   │   └── publicity-staff.md  宣传岗：日常活儿、可交给 AI 的场景、岗位专属的风险与说法
│   │       │   ├── building/  做工具：个人工作台、本机小工具、AI 编程，让学员做出点开就能用的东西
│   │       │   │   ├── ai-coding.md  AI 编程做小工具：五类工具怎么选、需求怎么写、网页常识、报错先看哪里和怎么交代
│   │       │   │   └── workbench.md  工作台与小工具：个人工作台网页、发布成链接给同事、数据不能上云时的本机小工具
│   │       │   ├── figures/  配图库：建委认可、跨场次复用的课件配图，讲到就直接用原图
│   │       │   │   ├── ai-product-map.png  图片素材
│   │       │   │   ├── README.md  课件配图库：讲到这个知识点，直接拿这张图
│   │       │   │   ├── skill-five-steps.png  图片素材
│   │       │   │   ├── skill-job-pack.png  图片素材
│   │       │   │   ├── skill-progressive-disclosure.png  图片素材
│   │       │   │   └── workbuddy-create-skill-menu.png  图片素材
│   │       │   ├── foundations/  通识与概念：AI 能干什么、安全使用、名词、提示词，几乎每场课都会用到
│   │       │   │   ├── ai-concepts.md  AI 概念与名词：Prompt、Skill、MCP、API、CLI 各补了干活链条的哪一环，上下文窗口、幻觉
│   │       │   │   ├── ai-landscape.md  AI 通识：全景图、会聊天和会干活的 AI、人该做什么、按生态选工具
│   │       │   │   ├── ai-safety.md  安全使用：三种颜色、三个办法（表结构写公式、本机换代号、红色只要框架）、本机小工具、人审与标识
│   │       │   │   └── prompting.md  提示词：八个方面的备课对照表与现在的写法
│   │       │   ├── office/  办公：Excel、Word、文件整理、数据可视化、PPT、知识库，日常办公文件交给 AI
│   │       │   │   ├── data-visualization.md  数据可视化：统计透视图表做成汇报材料、从指标到数据大屏
│   │       │   │   ├── excel.md  Excel：多表合并、发票做报销明细、公式与 VBA
│   │       │   │   ├── file-management.md  文件整理：乱文件夹先出方案再分类改名、照片按拍摄时间整理
│   │       │   │   ├── knowledge-base.md  知识库与 AI 联动：和直接问 AI 的区别、传制度按条款答、录音转写
│   │       │   │   ├── ppt.md  PPT：演讲还是实操文档、汇报 PPT、让 AI 做 PPT
│   │       │   │   └── word.md  Word：按规范排版与公文、批量生成、两版对比
│   │       │   ├── publicity/  宣传：写稿改稿、海报与影像、公开信息搜集，宣传岗常用的知识点
│   │       │   │   ├── public-info.md  公开信息搜集：AI 搜索要回到原始出处、定时汇总公开报道当初稿
│   │       │   │   ├── visual-design.md  宣传设计：海报、品牌、影像的课堂知识点
│   │       │   │   └── writing.md  一份素材出几种稿、改稿只改要改的地方、交稿前让 AI 初检、写稿规范做成技能
│   │       │   ├── README.md  素材包说明：知识点的四种类型、知识点和工具分开写、文件夹目录、按受众、怎样自主补充
│   │       │   └── tools/  工具操作：某个工具里的按钮、入口、限制，按知识点分节，换工具只加一页
│   │       │       └── workbuddy.md  WorkBuddy 按钮、入口、限制等工具事实，标版本与最后核实日期，各培训场次共用
│   │       ├── README.md  培训接洽、选题、大纲确认、课程开发与授课复盘的总入口
│   │       └── standards/  培训标准：建委怎么讲课、写课件和方案（与课题无关）
│   │           ├── course-design.md  课程设计：一节课讲什么、按什么顺序讲（坐标、骨架、案例、递进、宏观与落地、概念筛选）、案例和演示怎么备
│   │           ├── course-types.md  特定课型：跨岗位AI应用入门课、故障类课程的证据阶梯和训练台、版本更新类内容
│   │           ├── courseware-style.md  课件风格总纲：课件是建委拿着就能讲的提纲和画面；每一段怎么写、加红、配图、不写什么、交付前检查
│   │           ├── proposal-and-outline.md  给主办方的方案：写什么、不写什么、内外稿边界和交付前怎么验收
│   │           ├── README.md  培训标准总览：文件关系、从接洽到交付的流程、讲完课怎样沉淀、方法来源表
│   │           ├── speech-and-sharing.md  演讲与对外分享：问题—含义—现实事例三层结构，什么时候用、什么时候不用
│   │           ├── technical-explanation.md  技术概念讲法：从问题推导概念
│   │           └── tutorial-writing.md  面向普通学员的保姆级教程写法
│   ├── projects/  项目与案例：这件事具体怎样了
│   │   ├── ai-sixty-jiazi-music-ip/  三级目录：AI 六十甲子古音律与 IP 孵化
│   │   │   ├── current-operations.md  查当前Web演示的访问和操作方式
│   │   │   ├── data-audit.md  本地资料、工具与数据审计
│   │   │   ├── demo-implementation.md  四模块 Demo、测试与本地交付记录
│   │   │   ├── ip-character-prompts-v2-mature.md  已否决的成熟神将视觉方向
│   │   │   ├── ip-character-prompts-v3-toy.md  当前潮玩卡通视觉口径与提示词摘要
│   │   │   ├── ip-character-prompts.md  初版潮玩角色构想，保留作历史参考
│   │   │   ├── product-demo-plan.md  Web Demo 产品与技术规划
│   │   │   ├── README.md  当前项目事实、边界、唯一位置与文件索引
│   │   │   └── revisions/  追溯音乐IP项目的关键方向与实现变化
│   │   │       ├── 2026-08-24-context-relocation-to-other.md  项目迁入 other 与唯一写入位置修订
│   │   │       ├── 2026-08-24-initial-project-and-web-demo-direction.md  首次入库与 Web Demo 方向
│   │   │       ├── 2026-08-24-overseas-sound-oracle-and-stem-artifact-system.md  海外声音产品与天干法器视觉系统
│   │   │       ├── 2026-08-24-separate-web-and-toy-ip-direction.md  网站与潮玩 IP 分线及启动修复
│   │   │       ├── 2026-08-24-web-demo-implementation-complete.md  初版 Web Demo 实现与测试记录
│   │   │       ├── 2026-08-24-wide-workbench-music-prompt-v4.md  宽屏工作台、素材与音乐提示词改造
│   │   │       ├── 2026-09-02-five-tone-product-flow-and-private-audio-demo.md  五音产品流程与私有音频演示修订
│   │   │       ├── 2026-09-02-harmony-v6-ui-audit-and-interaction-fix.md  V6 界面审计与交互修复
│   │   │       └── 2026-09-02-product-v7-ui-and-profile-center.md  V7 产品界面与个人中心修订
│   │   ├── ai-training/  AI培训项目：各单位培训场次、方案与讲后反馈
│   │   │   ├── blender-character-animation/  高校 Blender 角色动画培训的场次事实与规划过程记录
│   │   │   │   └── README.md  主办方约束、学员问题、建委原话、动捕与运镜试验过程、效果片与脚本位置
│   │   │   ├── crrc-tangshan/  中车唐山文化品牌宣传培训的场次事实与课件案例
│   │   │   │   └── README.md  受众、课题、课件链接、本机素材位置与各课题用的案例
│   │   │   ├── jinan-cadre-ai/  济南市总工会干部AI培训的方案与设计反馈
│   │   │   │   ├── proposal.md  当前对外培训方案正文
│   │   │   │   ├── README.md  培训事实、当前设计与文件入口
│   │   │   │   └── revisions/  本场培训方案方向与版本修订
│   │   │   │       ├── 2026-09-18-tool-panorama-and-work-scenarios.md  工具全景、提示词与六类工作场景设计反馈
│   │   │   │       └── README.md  方案修订入口
│   │   │   ├── jinan-city-library/  查济南市图书馆课程、资料及课后修订
│   │   │   │   ├── bug-repair/  查图书馆Bug修复实战课的学员资料与证据链
│   │   │   │   │   ├── README.md  别让 Bug 打败你：秒哒故障定位与修复实战
│   │   │   │   │   └── revisions/  追溯Bug修复课的演示、学员稿及案例调整
│   │   │   │   │       ├── 2026-09-09-lesson-6-bug-repair-evidence-chain.md  追溯“第六课优化修订：Bug 修复证据链与一案例多故障演示台”的调整原因与适用范围
│   │   │   │   │       └── README.md  Bug 修复课程修订
│   │   │   │   ├── README.md  图书馆资料归属、版本与授课边界
│   │   │   │   ├── revisions/  图书馆培训改稿与反馈
│   │   │   │   │   ├── 2026-08-19-lesson-4-student-material-boundary.md  追溯“第 4 课学员正文边界修订”的调整原因与适用范围
│   │   │   │   │   ├── 2026-09-02-miaoda-advanced-course-scenario-driven-updates.md  追溯“秒哒进阶课：把版本更新改造成使用场景链路”的调整原因与适用范围
│   │   │   │   │   └── README.md  图书馆培训修订索引
│   │   │   │   └── workbuddy-camp/  查图书馆豆包工作×WorkBuddy办公训练营的课次、规划与实测记录
│   │   │   │       └── README.md  豆包工作 × WorkBuddy AI 办公实战训练营（济南市图书馆）
│   │   │   ├── jinan-urban-construction/  济南城市建设集团宣传岗WorkBuddy工作坊的场次事实与方案结构
│   │   │   │   └── README.md  接手背景、主办方口径、方案结构、交付文件与讲前待办
│   │   │   ├── README.md  各单位AI培训场次事实与归属，复用方法引用培训领域
│   │   │   ├── sessions-index.md  资料入口，避免复制项目资料
│   │   │   ├── shandong-electric-consulting/  山东电力咨询院WorkBuddy培训的场次事实、方案结构与CAD案例备课
│   │   │   │   └── README.md  对方需求原话、方案结构、交付文件与讲前待办
│   │   │   ├── shandong-library/  山东省图书馆WorkBuddy办公课的场次事实与大纲格式
│   │   │   │   └── README.md  主办、受众、讲师、课程结构与交付文件
│   │   │   └── wanrong-commissioned/  万融委托培训的WorkBuddy企业版推广口径、植入点与触发条件
│   │   │       └── README.md  触发条件、软植入原则、对外口径、企业版事实与联系人
│   │   ├── archive/  查已退出当前主线的项目，避免把旧状态当现状
│   │   │   ├── openclaw-agent/  追溯已归档AI Agent项目的资料和决策
│   │   │   │   └── README.md  OpenClaw Agent 历史档案
│   │   │   ├── README.md  归档项目索引
│   │   │   └── videoai/  追溯已归档营销视频自动化平台的项目资料
│   │   │       ├── cost-analysis.md  历史成本测算
│   │   │       ├── pricing-plan-association.md  历史协会定价方案
│   │   │       └── README.md  VideoAI 历史项目入口
│   │   ├── feishu-efficient-office/  五级目录：《飞书高效办公》
│   │   │   ├── all-docs.md  历史培训素材摘要，默认不读
│   │   │   ├── ch1-editor-feedback-lessons.md  查第1章编辑意见及后续改稿需避免的问题
│   │   │   ├── ch2-editor-feedback-lessons.md  按第2章细颗粒度反馈逐项复查书稿
│   │   │   ├── ch4-editor-feedback.md  查历史旧第4章编辑意见，不当作当前第4章要求
│   │   │   ├── ch4-v3-editor-feedback.md  追溯历史旧第4章第三版的编辑反馈
│   │   │   ├── ch4-v4-revision-log.md  追溯历史旧第4章第四版的创建与修改执行
│   │   │   ├── ch5-editor-feedback.md  各章编辑反馈与共性规则
│   │   │   ├── feishu-base-form-experience.md  多维表格表单经验
│   │   │   ├── feishu-doc-style.md  飞书文档视觉规范
│   │   │   ├── history.md  已清洗的章节修订摘要
│   │   │   ├── interface-screenshot-guidelines.md  软件截图与图文一致规范
│   │   │   ├── legacy-ch4-map.md  将旧章素材映射到当前目录，防止同章号混用
│   │   │   ├── publication-acceptance-checklist.md  检查章节基线、编辑反馈、飞书回写与Word交稿
│   │   │   ├── README.md  项目当前口径、进度和文件索引
│   │   │   ├── writing-style-analysis.md  本书专用写作风格
│   │   │   └── writing-style-history.md  核对旧风格规则的来源；默认写作不加载
│   │   ├── paid-community-course/  五级目录：AI 超级个体陪跑社群
│   │   │   ├── competitive-references.md  查外部会员社群案例及适合迁移的经营经验
│   │   │   ├── course-development.md  课程研发与内容选择
│   │   │   ├── course-materials-index.md  会员系统课程、配套文章与直播复盘分开登记
│   │   │   ├── curriculum-design.md  课程结构与直播节奏
│   │   │   ├── history.md  已清洗的关键演进摘要
│   │   │   ├── operations-playbook.md  招生、运营与转化执行
│   │   │   ├── positioning-and-vision.md  社群定位、愿景与表达边界
│   │   │   ├── README.md  当前产品与课程口径
│   │   │   ├── revisions/  六级目录：课程关键修订
│   │   │   │   ├── 2026-08-23-lesson-4-visualization-and-case-delivery.md  追溯“第 4 课可视化与案例交付修订”的调整原因与适用范围
│   │   │   │   ├── 2026-08-29-student-material-definitive-positioning.md  追溯“学员资料中的确定性学习定位”的调整原因与适用范围
│   │   │   │   ├── 2026-08-30-community-positioning-and-super-individual-definition.md  社群总定位与超级个体定义修订
│   │   │   │   ├── 2026-08-30-lesson-5-purchase-language-and-decision-boundary.md  第 5 节购买语言与决策边界修订
│   │   │   │   ├── 2026-08-31-lesson-5-post-lecture-ai-era-purpose-and-parameter-explanation.md  第 5 节课后 AI 时代目的与参数解释修订
│   │   │   │   ├── 2026-09-01-training-rule-scope-and-delivery-boundary.md  AI 培训规则适用场景与课堂交付边界修订
│   │   │   │   ├── 2026-09-01-training-rule-single-source-and-technical-selection.md  AI 培训单一来源与技术内容筛选修订
│   │   │   │   ├── 2026-09-07-lesson-6-lecture-review-and-visualization-rules.md  追溯“第六课直播复盘：学员稿表达与可视化规则”的调整原因与适用范围
│   │   │   │   ├── 2026-09-12-onboarding-expression-and-replay-scope.md  追溯“新人入口表达与回放归属修订”的调整原因与适用范围
│   │   │   │   ├── 2026-09-13-reader-questions-and-introduction.md  宣传问答结构与当前介绍页事实修订
│   │   │   │   ├── 2026-09-15-ai-programming-as-first-perspective.md  追溯“AI 编程作为普通人理解 AI 的第一视角”的调整原因与适用范围
│   │   │   │   ├── 2026-09-15-ai-programming-breadth-rationale-correction.md  追溯“首期 AI 编程论证改为具体工具与连接方式”的调整原因与适用范围
│   │   │   │   ├── 2026-09-15-public-term-and-internal-continuity.md  追溯“区分对外年度口径与内部持续交付设计”的调整原因与适用范围
│   │   │   │   ├── 2026-09-15-reader-address-you-and-everyone.md  追溯“社群介绍页统一使用“你／大家”面对读者”的调整原因与适用范围
│   │   │   │   ├── 2026-10-21-lesson-7-bug-course-voice-and-structure.md  追溯“第7课 Bug 课课前改稿：口语化纠正与排错课结构”的调整原因与适用范围
│   │   │   │   └── README.md  修订索引与读取边界
│   │   │   └── technical-dictionary-scope.md  会员配套文章的资料范围与词条边界
│   │   ├── README.md  项目与案例总入口
│   │   └── yancut-ai/  言剪从 Vercel 迁到秒哒、B3 热修复盘的阶段实录
│   │       ├── architecture-and-upstream.md  架构、上游与能力边界
│   │       ├── case-b3-loading-hotfixes.md  言剪 B3 后加载热修复盘
│   │       ├── case-miaoda-source-migration.md  言剪从 Vercel 迁到秒哒的阶段实录
│   │       ├── history.md  已清洗的关键演进摘要
│   │       ├── README.md  当前项目事实与调用规则
│   │       ├── revisions/  追溯言剪AI的产品方向、实现调整与验收记录
│   │       │   ├── 2026-08-22-auto-video-editable-project-loop.md  自动剪辑可编辑工程闭环修订
│   │       │   ├── 2026-08-22-wasm-scene-effect-and-editor-localization.md  WASM 场景效果与编辑器本地化修订
│   │       │   ├── 2026-08-31-effects-remotion-commercial-loop.md  Remotion 特效商业化闭环修订
│   │       │   ├── 2026-08-31-recut-remotion-production-loop.md  Remotion 重剪生产闭环修订
│   │       │   ├── 2026-08-31-shotcut-professional-ai-workflow.md  Shotcut 专业 AI 剪辑工作流
│   │       │   ├── 2026-08-31-source-repo-professional-editing-queue.md  源码仓专业剪辑排期修订
│   │       │   ├── 2026-09-01-concat-template-slots-command-queue.md  Concat 模板槽位与命令队列修订
│   │       │   ├── 2026-09-02-admin-shared-backend.md  管理后台与共享后端闭环修订
│   │       │   ├── 2026-09-02-commercialization-closure.md  商业化闭环与上线边界修订
│   │       │   ├── 2026-09-03-glm53-manual-purchase.md  GLM 模型与手动购买流程修订
│   │       │   ├── 2026-09-03-local-demo-effects-stickers.md  本地演示特效与贴纸效果修订
│   │       │   ├── 2026-09-04-ai-progress-remotion-hyperframes-keyframes.md  AI 执行进度可视化、Remotion 本地预检与手动关键帧修订
│   │       │   ├── 2026-09-10-evidence-storyboard-workbench.md  追溯“统一工作台、素材证据与分镜剪辑”的调整原因与适用范围
│   │       │   ├── 2026-09-10-narrato-workflow-hardening.md  追溯“NarratoAI 参考与真实剪辑链路加固”的调整原因与适用范围
│   │       │   ├── 2026-09-15-hypit-montage-overlay-scenario-workflows.md  追溯“素材证据、场景规范与可编辑信息动效”的调整原因与适用范围
│   │       │   ├── 2026-09-15-personal-vercel-testing.md  追溯“个人在线测试与项目记录校正”的调整原因与适用范围
│   │       │   ├── 2026-09-16-workbench-motion-reference-templates.md  言剪动效、关键帧、参考视频与个人模板升级及线上验收
│   │       │   ├── 2026-09-17-local-first-manual-spectrum-ui.md  追溯“本地优先手册与界面整理”的调整原因与适用范围
│   │       │   ├── 2026-09-23-demo-browser-evidence.md  追溯“录屏主线真实浏览器验收”的调整原因与适用范围
│   │       │   ├── 2026-09-23-demo-release-hardening.md  追溯“口播录屏演示闭环加固”的调整原因与适用范围
│   │       │   ├── 2026-09-23-doubao-asr-context-image-preview.md  追溯“豆包标准版上下文与辅助图片接入”的调整原因与适用范围
│   │       │   ├── 2026-09-23-doubao-asr-preview-hardening.md  追溯“豆包标准版个人预览可用性修正”的调整原因与适用范围
│   │       │   ├── 2026-09-23-doubao-asr-standard-billing.md  追溯“豆包录音文件识别 2.0 标准版与积分确认”的调整原因与适用范围
│   │       │   ├── 2026-09-25-composable-skills-ui.md  模式与多选技能统一调用、响应式界面、注册协议和真实模型成片验收
│   │       │   ├── 2026-09-25-editor-voice-integration.md  工作台统一、真实音效转场、MiniMax声音任务与实际导出及未开放边界
│   │       │   ├── 2026-09-25-gallery-protocols-rendering.md  作品发布撤下、首页交互、模型协议、二维码及剪辑包装成片验证
│   │       │   ├── 2026-09-25-miaoda-source-migration.md  工作台修复与源码分包复建，记录秒哒实际接收和运行时适配缺口
│   │       │   ├── 2026-09-25-online-cloud-launch.md  账号制上线、数据库与对象存储、管理员、积分兑换和权限隔离验收
│   │       │   ├── 2026-09-25-unified-local-media-workspace.md  统一首页入口、本机原片与云端工程、模型适配和白板导出验证
│   │       │   ├── 2026-09-25-voice-pricing-v11.md  声音定价更正：撤销不存在的预估接口，改用真实校准和实扣超额告警
│   │       │   ├── 2026-09-26-b2-quality-and-redemption.md  B1回执与B2实物修复、渲染根因、同码多人兑换和验收边界
│   │       │   ├── 2026-09-26-batch-delivery-and-effective-context.md  批次交付纠偏、云端回执核对与自然语言触发回归
│   │       │   ├── 2026-09-26-r7-profile-feedback.md  账户确认态补充、实物ZIP重建与用户回执边界
│   │       │   ├── 2026-09-26-r7-source-audit.md  完整导出与R7实际代码包对照、遗漏修复及源码审计
│   │       │   ├── 2026-09-26-r8-ai-implementation.md  R8规划器实现、事务迁移、定点安装和本地测试证据
│   │       │   ├── 2026-09-26-r8-cloud-adaptation.md  v24平台适配、保护文件、R8执行前故障定位与边界
│   │       │   ├── 2026-09-27-b3-editor-runtime-and-rendering.md  B3编辑器与动画任务交付、实测证据和未完成的生产渲染验证
│   │       │   ├── 2026-09-27-b4-token-localization-and-loading-lessons.md  B4计费与双语修订，保护云端加载热修并划分验收证据
│   │       │   ├── 2026-09-27-b5-guest-pricing-and-doubao-asr.md  B5游客浏览、用户价格展示和豆包识别接线及测试边界
│   │       │   ├── 2026-09-27-b6-runtime-logs-and-ai-assistance.md  B6日志和辅助调试交付、依赖碰撞回执与持续知识修订约定
│   │       │   ├── 2026-09-27-paid-source-baseline-ep8e1gojj18g.md  付费源码归档基线及定点同步约定，避免重复全量导出费用
│   │       │   ├── 2026-09-27-v35-v38-receipts-and-b6-observability.md  v35至v38登录、后台和二维码热修回执及B6最初需求
│   │       │   ├── 2026-09-28-b7-admin-mcp.md  B7管理员MCP、辅助会话、v42热修保护与实连验证边界
│   │       │   └── 2026-09-28-b8-creation-review-and-service-tests.md  B8方案确认与批注范围、服务查询测试、线上MCP证据及v44发布保护
│   │       └── roadmap.md  开发路线与上线条件
│   └── README.md  领域知识与项目案例的分级入口
├── system/  查AI表达标准、仓库运行规则与本机执行环境
│   ├── environment/  核对当前设备、工具依赖及执行通道
│   │   ├── computers/  按设备管理
│   │   │   ├── desktop-1/  台式电脑 1
│   │   │   │   ├── disk-cleanup-and-codex-storage.md  磁盘清理与 Codex 存储基线
│   │   │   │   ├── history.md  已清洗的关键修复摘要
│   │   │   │   ├── network-and-codex.md  网络、Clash 与 Codex 排障
│   │   │   │   └── README.md  当前设备事实与操作禁区
│   │   │   ├── README.md  设备索引
│   │   │   └── windows-junction-migration.md  Windows Junction 迁移经验
│   │   ├── image-generation.md  按本机已确认的通道调用生图并排查鉴权问题
│   │   └── README.md  环境入口与安全规则
│   ├── expression/  通用表达与体裁验收
│   │   ├── corrections.md  核对规则来源，并按证据提炼、晋级或停用方法
│   │   ├── README.md  对照真实稿件检查表达、事实与交付质量
│   │   └── voice-samples.md  建委本人认可的口语样稿原文与共同特点，写口语化内容前先读
│   ├── README.md  AI协作与维护
│   └── repository/  读取写入、导航与校验
│       ├── capability-evidence.md  依据本人实践与复用证据更新能力，收藏不算掌握
│       ├── evolution.md  仓库怎么越用越好用：三类失败、使用日志、观察记录、规则晋升与降级、按内容量升级
│       ├── execution-checks.md  从规则读取到交付物验收的执行闭环：本单检查单、正式交付前的独立审查
│       ├── ingestion-workflow.md  写入资料时同步归属、索引、说明、校验和发布
│       ├── maintenance/  维护工具
│       │   ├── .gitignore  资料与资源
│       │   ├── check-deliverable.py  外部交付物的规则信号检查脚本
│       │   ├── content-guards.py  提交前拦截本机路径进方法、大脑条目过长、入口表过长、同一规则写在两处、任何文件红线数增加
│       │   ├── context_common.py  跨平台维护或执行脚本
│       │   ├── desktop-sync.py  跨平台维护或执行脚本
│       │   ├── evolution-status.py  按使用日志和观察记录判断仓库该不该升级；会话开始钩子到期才提醒
│       │   ├── generate-structure-html.ps1  从 Markdown 生成交互式 HTML
│       │   ├── git-hooks/  本机自动同步触发器
│       │   │   ├── post-checkout  检出或切换后自愈桌面结构
│       │   │   ├── post-commit  提交后同步桌面结构
│       │   │   ├── post-merge  拉取或合并后同步桌面结构
│       │   │   ├── post-rewrite  amend 或 rebase 后同步桌面结构
│       │   │   ├── pre-commit  提交前校验暂存快照，不生成或暂存额外文件
│       │   │   └── run-python  资料与资源
│       │   ├── invoke-python.ps1  Windows 兼容入口
│       │   ├── pre-commit.py  跨平台维护或执行脚本
│       │   ├── README.md  校验与桌面同步说明
│       │   ├── relink.py  移动文件后批量修正仓库内的相对链接与路径引用
│       │   ├── review-evidence.py  按导出版本、时间窗和指定对象查画面证据缺口并归并告警
│       │   ├── route-check.py  按交付物核对拟读知识、条件冲突和原文读取阶段
│       │   ├── route-eval.py  说法回归抽测：给全新模型出题并对照必读文件打分
│       │   ├── structure-descriptions.json  结构化配置与索引
│       │   ├── structure-viewer.template.html  HTML 思维导图界面与交互模板
│       │   ├── sync-desktop-structure.ps1  生成并同步 HTML 到 F 盘桌面
│       │   ├── sync-navigation.py  跨平台维护或执行脚本
│       │   ├── sync-structure.py  跨平台维护或执行脚本
│       │   ├── tests/  验证调用、归属、成品检查及导航维护的行为
│       │   │   ├── README.md  维护回归测试
│       │   │   ├── test_context.py  跨平台维护或执行脚本
│       │   │   ├── test_deliverable.py  跨平台维护或执行脚本
│       │   │   ├── test_entry_docs.py  入口文件结构：AGENTS 链接存在、单一规则家、来源锚点、视频共用写入表
│       │   │   ├── test_evolution.py  进化机制回归：升级提醒按内容触发、钩子输出、红线预算拦截
│       │   │   ├── test_guards.py  内容规则检查回归：确认违规内容真的会被拦下，当前仓库全部通过
│       │   │   ├── test_methods.py  跨领域方法发现、误触发与登记维护回归
│       │   │   ├── test_route_cases.py  说法回归集的提交检查与抽测打分
│       │   │   ├── test_seedance.py  视频提示词自动调用、误触发和按需读取回归
│       │   │   ├── test_selection.py  选读关系、分段原文、视觉证据和异常输入的正反例
│       │   │   └── test_title_matrix.py  跨平台维护或执行脚本
│       │   ├── validate-context.ps1  结构、索引与链接校验脚本
│       │   ├── validate-context.py  跨平台维护或执行脚本
│       │   └── validation-policy.json  结构化配置与索引
│       ├── navigation/  按任务定位知识并查项目关系与完整文件结构
│       │   ├── history.md  历史入口和读取边界
│       │   ├── methods.json  方法登记：唯一正文、用途、边界、验收与短表位置；不写触发词
│       │   ├── projects.json  结构化配置与索引
│       │   ├── README.md  方法登记、项目登记与说法回归
│       │   ├── route-cases.json  说法回归集：建委会怎么说 → 必须读到 / 不该读到的文件
│       │   ├── STRUCTURE.html  日常知识导航与完整文件视图
│       │   └── STRUCTURE.md  完整物理文件树与结构约定
│       ├── observations-archive.md  观察归档：已处理完的观察原样保存，不占开工必读
│       ├── observations.md  观察记录：建委纠正或认可成品时的原话和成品，待晋升成通用规则
│       ├── README.md  治理总入口
│       ├── retired-rules.md  已退役的说法：被推翻或取代的规则留痕，提交检查拦住旧说法回到正文
│       ├── revisions/  仓库级重大修订
│       │   ├── 2026-11-13-evolution-and-redline-review.md  第八轮整改说明：进化机制、审美标尺、红线收紧及全部红线去向表
│       │   └── README.md  仓库修订索引
│       ├── templates/  新建项目、案例或方法记录时复用基本字段
│       │   ├── case.md  记录真实输入、过程、结果、限制与复用方法
│       │   ├── method.md  写清方法适用条件、执行步骤、来源和验收
│       │   ├── project.md  建立长期项目的事实、资料索引与修订入口
│       │   └── README.md  写入模板
│       ├── upgrade-history.md  历次升级：每次升级仓库做了什么，一次一行；写仓库本身的文章时从这里取事实
│       ├── usage-log-archive.md  使用日志归档：处理完的行，平时不读，用来数规则多久没人用
│       ├── usage-log.md  使用日志：每次用仓库做完成品记一行，升级仓库的依据
│       └── versioned-knowledge-policy.md  动态产品知识与版本治理
├── .gitattributes  Git 文本属性与换行规范
├── .github/  目录入口
│   └── workflows/  目录入口
│       └── context-validation.yml  自动化配置
├── .gitignore  Git 忽略规则，排除不应入库的本地文件
└── CLAUDE.md  Claude Code 与 GLM Coding Plan 等工具自动读取的入口，只指向 AGENTS.md
```

## 四个主入口

- personal：我是谁、个人经历与阶段里程碑、背书荣誉和成果、业务与项目概要；能力归纳并入概要，表达样稿留原领域／项目。
- brain：个人认知与判断，只有有依据的观点进入，不包含通用AI表达。
- work：domains保存工作方法，projects保存具体项目、商单和归档；AI作为方法、工具或主题。
- system：共用表达、仓库运行和设备环境。治理、校验与维护归为一条分支；Skill在work/domains/other/skills。

根README提供日常首页，AGENTS保留AI启动入口，llms是兼容短指针。GitHub要求的.github/workflows以及Git配置保留其技术位置，日常知识树不把它们当业务门类。

## 工作知识怎样归类

先判断交付物，再确定项目身份与方法依赖。平面、视频、教育作品等在设计中逐层选择；AI、AE、MG不能作为与设计平行的项目归属。自媒体不限AI主题；出版书属于具体项目。

方法按最适用的领域保存；项目与案例在work/projects只存一份，通过项目登记自动生成领域关联入口。一个项目可关联多个领域，状态只在项目权威记录维护，不能由示例、模板或旧目录推断。

## 索引与增量维护

每个独立激活的领域、工具或项目有README。最近README索引新增文件，上层只列下一层；不预建空门类或同一方法的多个副本。新增资料执行[写入流程](../ingestion-workflow.md)，判定来源、归属、适用范围与证据，再同步登记、引用、结构和验收。

普通变动交给Git历史；只有仓库结构的重大变化才写system/repository/revisions。保留价值明确的旧项目进入work/projects/archive。用户明确彻底清除时同时去除当前树和历史引用，不另建归档。

动态外部能力按[版本政策](../versioned-knowledge-policy.md)核验。Skill来源、许可和版本独立记录；保留实体不证明本机安装或执行。原始长资料和源码只在核验或执行时读。

## 生成与发布

按[维护步骤](../maintenance/README.md)同步任务导航、关联资产、完整树与交互HTML，再校验和暂存。pre-commit验证暂存快照，不静默生成或暂存额外文件。桌面HTML从同一生成版本同步，Windows桌面暂不可用单独报告。

各入口的分工见[仓库运行](../README.md)。命名使用kebab-case，固定工具文件名除外；文本UTF-8与LF，使用相对链接，凭据不入库。

*结构最后确认：2027-01-03*
