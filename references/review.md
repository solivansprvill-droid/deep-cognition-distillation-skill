# 复盘与长期更新

## 先按原标准判定，再提出新判断

1. 从用户给出的旧卡或指定 id 的最新记录中摘出原判断、原日期、指标、失效条件和截止日。找不到旧记录就请求原卡，或明确建立新的起点。不能靠印象补写。
2. 固定旧标准，记录新观测、来源、样本和日期。检查分母、时间窗和采样是否可比。若口径改变，先尝试按旧口径重算。缺样本、未到期且未触发提前停止条件或无法比较时选 pending。
3. 按旧指标选 supported（支持）、refuted（推翻）、mixed（可比指标分化）或 pending（待验证）。区分观测目标是否实现与原因是否成立。指出偏差来自假设、执行、测量、外部变化或尚不清楚。
4. 给出原判断、新证据、判定及理由、更新后的判断和可信度、行动变化、下一次复查日。清楚标注新指标的起始时间。若多次偏差同向，指出可能反复出错的假设并设计下一轮区分性检验。保留原始判断，不把新门槛追溯到过去。
5. 用户只要求分析时直接在对话内交付。只在明确要求保存且有合适持久存储时写入。临时环境用可复制卡片，告知用户下次带回。没有调度器就不能承诺自动复查。

## 本地账本

在仓库根目录使用 Python 3.9+ 标准库。默认文件为本机用户目录下的 `~/.dcd/journal.sqlite3`，未加密。不要存入真实姓名、账号、密钥、敏感明细或公开仓库。只使用经过用户授权的本地路径。脚本按调用写入，无联网和后台任务。演练请指定单独的全新数据库。

```bash
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 add examples/start.json
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 due --on 2026-11-15
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 review examples/review.json
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 history search-pilot
```

第一次用 add 创建数据库。传入 JSON 文件或用 `-` 从标准输入读取。history 输出从旧到新的全部版本。due 按每个主题最新记录的 review_on 筛选，包含指定当日，默认采用运行机器的本地日期，跨时区时显式提供日期。没有符合项时返回空数组。

初始卡包含 id（1–64 个英数字、下划线或连字符，首字符为英数字）、as_of（判断日）、claim（判断）、evidence（证据及来源）、assumptions（假设）、indicator（指标与期限）、invalidate_if（失效条件）、action（行动）、review_on（晚于判断日的复查日）。日期用 YYYY-MM-DD，所有字段为非空字符串。

修订卡包含全部初始字段，并追加 previous_revision（从 history 取得的最新整数版本号）、outcome、reason（本次判定理由）。outcome 和 reason 评价上一版，其余字段描述更新后的计划。输出里的 revision 由程序生成，不作为输入。若版本冲突，重读新记录并重新判断。若不再跟踪，修订时将 review_on 设为 JSON 的 null 即可结案。结案后历史仍可查询，主题不再出现在 due 中。再次追加含复查日的修订可恢复跟踪。

保存后核对返回的 id、版本和 history。错误时报告失败并保留可复制卡片。账本只校验格式、日期和版本，事实核验与判定由使用者和模型负责。
