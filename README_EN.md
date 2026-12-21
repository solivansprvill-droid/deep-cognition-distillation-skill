# Deep Cognition Distillation · V3.0

[中文](README.md) · [Skill entry point](SKILL.md) · [Worked example](examples/search.md)

Use this skill to check a historical analogy, explore competing explanations, compare decisions or revisit a forecast against its original criteria. Instructions are written in Chinese. The skill responds in the language of the question.

## Try it

Attach [SKILL.md](SKILL.md) to a conversation and ask the assistant to follow it. For full references and optional local storage, run the following in your host's skills directory and load the resulting folder.

```bash
git clone https://github.com/solivansprvill-droid/deep-cognition-distillation-skill.git deep-cognition-distillation
```

> Resource clicks rose 20% after a redesign. A blogger also featured the site that week. With three hours per week, should I rebuild all categories? Give me a reversible test and a reason to stop.

Choose quick, standard, deep research, decision, expert, classic four-layer or review mode. The default adapts to the request. Classic mode covers principles, transfer limits, scenarios and personal action. Web access depends on the host. Multiple perspectives from one model do not constitute independent verification.

## Optional local journal

Use Python 3.9+ with the standard library. Run these commands from the repository root with a fresh demo database. The examples contain fictional data.

```bash
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 add examples/start.json
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 due --on 2026-11-15
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 review examples/review.json
python3 scripts/journal.py --db ~/.dcd/demo.sqlite3 history search-pilot
```

Expect two revisions. Reviews must reference the latest revision. A null review_on in a review closes the topic. A later review with a future date reopens it. The default database is unencrypted at `~/.dcd/journal.sqlite3`. Keep it private. The script runs on demand, with no network calls, background reminders or model training. In a chat-only session, retain a copy of the review card and supply it next time.

Run `python3 -m unittest discover -s evals -v` for journal tests. See [manual scenarios](evals/scenarios.md) for separate behavioral checks.

V1.1 reconstructed the structure seen in public screenshots from @kylewmi with newly written text. The [legacy file](深度认知提炼-SKILL-v1.1.md) remains available. [MIT license](LICENSE).
