# 维护回归测试

- [test_selection.py](./test_selection.py)：交付分类、条件与冲突、分阶段原文、证据窗口、标注对象、同类告警归并和异常输入。
- [test_route_cases.py](./test_route_cases.py)：说法回归集的提交检查。AGENTS 任务表新增一行没配示例说法、示例对应的行已删改、示例里的文件不存在、必读文件从 AGENTS.md 三步链接内到不了、同一文件既必读又不该读，都会被拦下；另测 route-eval.py 的打分（AGENTS 行的文件按当前入口表实时计算、直通入口 README 读到其目录下文件即算读到、读了不该读的判失败）。读得对不对靠全新模型抽测，不在这里断言。
- [test_entry_docs.py](./test_entry_docs.py)：入口文件的结构。AGENTS.md 每个链接都存在；“建委大脑自动提炼”只有一个家；表达来源表的锚点还在；视频共用方法“写入与触发”表每个文件夹一行、每行有例句（从原真实任务回归中保留的、不依赖路由的部分）。
- [test_methods.py](./test_methods.py)：方法登记 methods.json 的生命周期。新方法只靠登记就能生成短表、入口撤回和停用后旧短表被清掉、坏元数据给出明确错误而不崩溃；登记里不允许再出现触发词字段。不认证成品写作效果。
- [test_context.py](./test_context.py)：坏链接、最近索引、登记完整性、Skill 元数据、相关资产生成、双视图生成漂移与暂存隔离。
- [test_deliverable.py](./test_deliverable.py)：成品检查脚本。真实错误片段、合理练习时长与角色事实、显式备课稿、XML、空稿、hash 变化；对外方案真实失败片段与正常内容、DOCX 拆分文本、隐藏外链、标题继承居中、比赛评审链接。只验证检测行为，不认证文章质量。
- [test_seedance.py](./test_seedance.py)：Seedance 模板库查找。案例降级保留原结论和出处、未测案例不升级、模板带真实锚点、未知编号直接失败不替换；不认证出片效果。哪类任务读哪个模板见模板库自己的指南。
- [test_title_matrix.py](./test_title_matrix.py)：标题 Skill 快照的领域包装校验、运行时引用缺失检测、方法正文路径缺失检测，以及日常导航隐藏快照内部。
- [test_guards.py](./test_guards.py)：内容规则检查。故意构造本机路径、过长大脑条目、过长入口单元格、换了说法的重复规则和复活的退役说法，确认都会被拦下（来历小节和“已被取代”的句子不误拦）；AGENTS.md 不超过读取上限；当前仓库必须全部通过。
- [test_evolution.py](./test_evolution.py)：进化机制。升级提醒只按日志和观察的内容触发（满 20 条、同一规则两次 B、两次 A、同类观察出现在两个项目），“冲突待定”的观察单独提示等建委定、不算该升级，升级当天及以前的行不计；会话开始钩子不到期时不输出、到期时输出合法 JSON；任何文件（含项目、案例）红线变多会被拦下；AGENTS 链到进化机制。

先按[维护工具说明](../README.md#常用流程)安装测试依赖。执行：`python -B -m unittest discover -s system/repository/maintenance/tests -v`。测试使用临时目录和独立 Git 索引，不写实际工作区，也不推送。

2026-12-01：关键词路由（routes.json、context-route.py、context_retrieval.py）退役，依赖它的路由断言连同 test_real_tasks.py、test_retrieval.py、test_agents_routes.py 一起删除；其中的 287 句任务说法和“必须读到 / 不该读到”的断言已整理进 [route-cases.json](../../navigation/route-cases.json)，改由全新模型抽测。
