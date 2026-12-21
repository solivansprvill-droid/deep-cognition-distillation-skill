# 深度认知提炼 · V3.0

从一个判断出发，找到支撑它的证据、可能推翻它的信号，以及今天可以尝试的行动。适合历史类比、行业趋势、产品取舍和个人决策。

[English](README_EN.md) · [核心指令](SKILL.md) · [完整案例](examples/search.md) · [本地复盘](references/review.md) · [更新记录](CHANGELOG.md)

> 改版后点击人数增加了两成，但同期有博主推荐。每周只有 3 小时维护网站，我该重做全部分类吗？

V3.0 会先检查新增访客是否足以解释点击人数的增长，再比较维持现状、小范围试验和全面改版。两周后带回数据，可以沿用原来的成功标准复盘。

## 开始使用

**在对话中使用**　打开 [SKILL.md](SKILL.md)，下载文件并作为附件发送，写上“按附件中的深度认知提炼 V3.0 回答”，再附问题。单文件可完成核心分析和文字复盘，附加资料与脚本需要完整目录。

**在支持目录式 Skill 的工具中使用**　在工具指定的技能目录内执行以下命令。已有同名目录时先保留本地改动，再按自己的更新流程同步。

```bash
git clone https://github.com/solivansprvill-droid/deep-cognition-distillation-skill.git deep-cognition-distillation
```

让工具加载 `deep-cognition-distillation/SKILL.md`。仅使用 V3.0 时无需再导入旧版文件。原来只复制过 V1.1 的用户需换用新入口。

## 用自然语言选模式

| 模式 | 可以直接这样问 |
|---|---|
| 快速洞察 | 用两句话告诉我，为什么收入增加但利润下降？ |
| 标准分析 | 帮我找出用户注册量上涨、留存下降的几种可能原因。 |
| 深度研究 | 比较两段时期的就业变化，哪些经验可以迁移？列出反例和切换信号。 |
| 决策分析 | 我每周有 3 小时，先做搜索还是收藏？比较试验成本和退出条件。 |
| 专家研究 | 从统计、经济和行为角度分析远程办公的影响，给出反事实和连锁反应。 |
| 经典四层 | 用经典四层分析日本长期低增长的经验对职业选择的启示。 |
| 复盘 | 这是上次的判断卡和新数据。按原口径复盘，指出哪里需要改判。 |

不指定模式时按问题自动选择。研究时先查原始出处和独立反证，保留无法验证的分歧。联网能力由使用工具提供。单模型可以比较多种分析角度，不能代表多位独立专家。

## 跑一次本地复盘

可选功能，使用 Python 3.9+ 标准库。进入项目根目录，在全新的演示数据库中执行一次。

```bash
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 add examples/start.json
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 due --on 2026-11-15
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 review examples/review.json
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 history search-pilot
```

示例使用虚构数据。最后能看到两版记录，原目标提升 5 个百分点，实际提升 2 个百分点。下一轮检测改用新指标，旧记录仍然保留。重复添加同一主题会被拒绝。

个人账本默认写入 `~/.dcd/journal.sqlite3`，使用本地明文存储。请避开敏感信息和公开目录。脚本只在调用时读写，不会定时唤醒、发送提醒或训练模型。没有本地文件权限时，请保存对话里的复盘卡，下次带回。[字段、结案与恢复说明](references/review.md)

## 验证与兼容

在仓库根目录运行 `python3 -m unittest discover -s evals -v` 检查本地账本。另有[模型评测题](evals/scenarios.md)，可用来比较不同模型的答案。

[旧版文件](深度认知提炼-SKILL-v1.1.md)原样保留，便于复现。V3.0 的[经典模板](templates/analysis.md)补齐了旧版缺失的标题字段。

> 说明：V1.1 根据 X 上公开截图（@kylewmi 使用「深度认知提炼-SKILL-v1.1.md」分析日本「失去的三十年」）中展示的结构复刻补全——四层递进、编号规律的固定写法、图表与「底层规律：」收束格式均来自截图；正文为重新撰写，并非原作者未公开的原文件。原帖未提供下载链接。

## License

[MIT](LICENSE)

---

人工智能小铺：https://wzyp.cn/shop/86CA7TA7 ｜ 人工智能小铺2：https://16688.com.cn/shop/X8888 ｜ QQ：1211650425
