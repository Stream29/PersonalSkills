# Daily Workflow & Skill Scan (`skill-scan`)

# Task Script

```kotlin
@file:Import("~/.agents/skills/agent-script/SKILL.md")
@file:Import("~/.agents/skills/better-skill-workflow/SKILL.md")
@file:Import("~/.agents/skills/kanban-workflow/SKILL.md")
@file:Import("~/.agents/skills/personal-agent-home/SKILL.md")

fun BuildAndVerifySkillScan() {
    `Design architecture via Astra subagent (3846) and confirm parameters with user`() // ask #1 & #2 answered
    `Initialize PersonalSkills context management (AGENTS.md, kanban/, checklist/)`() // AGENTS.md, kanban/, checklist/ created
    `Implement harness/skill-scan/SKILL.md and scripts/scan.py; symlink into ~/.agents/skills/skill-scan`() // ~/.agents/skills/skill-scan -> harness/skill-scan
    `Run unit tests on scan.py and read-only dry-run against live Kodex SQL`() // 7 unit assertions passed; re-verified after fixes (24h fetch 1.66s, 0 raw JSON leaks)
    `Run blind historical backtest (2026-12-19..2026-12-21, Asia/Shanghai) via fresh Astra subagent and ablate`() // R1 (3860) caught P0 max_roots livelock -> fixed; R2 (3864) 3-tick complete=true, 0 false positives, anti-self-scan passed on 2878/feishu, surfaced real ask-user/kodex-ask lead (3694, 3696); 4 follow-up fixes applied
    val accepted = askUser("Review backtest findings, ablations, and skill-scan files; enable daily 10:30 schedule?") // ask #3 accepted
    if (accepted) {
        `Create fixed Astra root session (Skill 每日巡检) and daily 10:30 Asia/Shanghai schedule on macbook`() // root_agent_id=3868, schedule_id=71, next_trigger=2026-12-21T02:30:00Z
        `Record verification summary and close card`()
    }
}
```

# Task State

- owner: session `3837` (Neon coordinator)
- confirmedParameters:
  - mode: 每日增量记账 + 达硬阈值最多自动拉起 1 个 Neon 新会话交互（受 `better-skill-workflow` 驱动）
  - rollout: 先实现并做 2026-12-19 ~ 12-21 历史盲跑回测与消融，用户验收后再启用每日 schedule
  - schedule: 每天 10:30 `Asia/Shanghai`，固定 `macbook`
  - models: 巡检端 Astra（`code4ai` / `gpt-6.3-astra`），拉起的交互会话固定 Neon（`agy` online profile, `thought_level=high`）
  - historyScope: Kodex SQL 主扫 + 命中候选定向补读本地 logs / `kanban/done` / 成品
  - skillLocation: `harness/skill-scan/` (`SKILL.md` + `scripts/scan.py`)
  - ledgerPath: `${XDG_STATE_HOME:-~/.local/state}/skill-scan/ledger.sqlite3`（仓库外）
- designSource: Astra subagent `3846`
- backtestRuns:
  - R1 (`3860`): caught P0 `max_roots` truncation livelock; fixed with unbounded pagination + batched 25-agent indexed fetch.
  - R2 (`3864`): 3 sequential ticks (12-19 10:30, 12-20 10:30, 12-21 00:45 CST), all `complete=true`, `gaps=[]`, 0 false positives, anti-self-scan passed (`2878` feishu fix verified), surfaced real `ask-user` / `kodex ask create` cross-session lead (`3694`, `3696`). Applied 4 follow-up refinements (`root_user_message_count`, PG text extraction, `root_id<=0` filter, observe-before-cursor rule) and re-verified (`1.66s`, `raw_json_leaks=0`).
- liveSchedule:
  - rootAgentId: `3868` (`Skill 每日巡检`, `macbook:/Users/stream/ACodeSpace/push/PersonalSkills`, `code4ai` / `gpt-6.3-astra`)
  - scheduleId: `71`
  - cron: `CRON_TZ=Asia/Shanghai 30 10 * * *`
  - firstTriggerUtc: `2026-12-21T02:30:00Z` (2026-12-21 10:30 CST)
- gitHygiene: 工作区未执行 git commit/push，未触碰无关改动。
