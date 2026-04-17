# PR: feat/enterprise-hardening/00-audit

Branch: feat/enterprise-hardening/00-audit

## Summary
This is the initial audit and baseline for the enterprise-hardening effort. It contains an automated baseline run (lint + tests), a proposed multi-PR roadmap with priorities and estimated effort, and a short checklist for you to approve before I start implementing code changes.

---

## 1) Automated baseline (commands run)
Commands executed (from repo root):

```bash
source venv/bin/activate || true
python -m pip install -q pytest black ruff python-json-logger structlog prometheus_client opentelemetry-api opentelemetry-sdk || true
pytest -q 2>&1 | tee tmp/pytest_output.txt || true
black --check . 2>&1 | tee tmp/black_output.txt || true
ruff . 2>&1 | tee tmp/ruff_output.txt || true
```

Artifacts saved under `tmp/`:
- `tmp/pytest_output.txt` — pytest run output
- `tmp/black_output.txt` — black check output
- `tmp/ruff_output.txt` — ruff output

### Key findings from this baseline run
- Pytest: collection failed because `test_wazirx_api.py` (and possibly other test utilities) require API credentials and call `exit(1)` when not present. This caused pytest to abort during collection.
  - Excerpt: "❌ ERROR: API credentials not set!" and a SystemExit during collection. See `tmp/pytest_output.txt`.
- Black: `black --check .` reports *72 files would be reformatted* (style is inconsistent with black). See `tmp/black_output.txt` for file list.
- Ruff: CLI invocation returned "error: unrecognized subcommand '.'" — likely the installed `ruff` requires a subcommand (e.g. `ruff check .`) or an older/newer CLI. See `tmp/ruff_output.txt`.

Actionable baseline fixes before heavy coding:
- Mark tests that require real API keys as integration tests and skip them during unit test collection, or use test fixtures that mock network calls. (I can add a `pytest.ini` with markers and update test code.)
- Run `black .` to reformat codebase or add a staged PR to apply `black` formatting (recommended). This will make future diffs smaller.
- Use `ruff check .` (or correct CLI) and fix top offenses incrementally.

---

## 2) Proposed multi-PR roadmap (priority order)
Estimates are rough and assume 1 developer (full-time) with access to the repo and a prepared test environment.

1. feat/enterprise-hardening/01-formatting-and-tests — Baseline formatting & test scaffolding (2 days)
   - Apply `black` formatting, configure `ruff` rules, add `pytest.ini` and skip markers for integration tests.
   - Add CI workflow skeleton that runs lint + tests.
   - Reason: creates a stable baseline for subsequent PRs.

2. feat/enterprise-hardening/02-logging-tracing — Structured logging & trace propagation (3 days)
   - Add `src/logging_config.py` (structured JSON), `utils/trace.py`, integrate into `trading_engine`, `api_client`, `order_manager`, `risk_manager`.
   - Add Sentry integration toggle.

3. feat/enterprise-hardening/03-monitoring-metrics — Prometheus metrics + instrumentation (3 days)
   - Add `src/monitoring.py` exposing `/metrics`, instrument API calls and order events.
   - Add `metrics/README.md` and example Grafana dashboard JSON.

4. feat/enterprise-hardening/04-api-client-reliability — Rate limiter, retries, idempotency (4-6 days)
   - Implement token-bucket rate limiter and request queue (`src/api_queue.py`), robust retry/backoff, deterministic `client_order_id` and idempotent create order path.

5. feat/enterprise-hardening/05-order-manager-state-machine — Order lifecycle + reconciliation (4-6 days)
   - Implement `src/order_manager.py` with state machine and reconciliation routines; add `scripts/reconcile_orders.py`.

6. feat/enterprise-hardening/06-db-hardening-migrations — WAL, audit trail, migrations (2-4 days)
   - Enable WAL, add `audit_log` table, add simple migration runner or Alembic setup, add backup script.

7. feat/enterprise-hardening/07-risk-enhancements — ATR-based sizing, circuit-breakers (3-5 days)
   - Add volatility sizing, trailing SL strategies, daily loss circuit-breaker, unit tests for risk calculations.

8. feat/enterprise-hardening/08-backtest-and-reporting — Vectorized backtests and reporting (4-6 days)
   - Improve `enhanced_paper_test.py`, add report generator and parameter sweep scripts.

9. feat/enterprise-hardening/09-testing-ci — Tests & CI polishing (2-3 days)
   - Add unit tests for critical modules, GitHub Actions workflow `.github/workflows/ci.yml`, pre-commit hooks.

10. feat/enterprise-hardening/10-packaging-deploy — Docker, compose, deploy docs (2-3 days)
    - Add `Dockerfile`, `docker-compose.yml`, deploy README and systemd templates.

11. feat/enterprise-hardening/11-alerting-runbook-security — Alerts & runbook (2 days)
    - Slack/email alerts, RUNBOOK.md, `.env.example` and secrets handling guidance.

Total estimate: ~27–36 working days (dividable across multiple engineers; many PRs can be parallelized).

Dependencies & priorities
- PR 01 is mandatory (format + test scaffolding). PR 02/03/04 are high priority for observability and reliability. PR 05/06/07 enable safe trading and reconciliation. PR 08–11 are medium priority but required before live production deployment.

---

## 3) Quick checklist for you to approve before I start coding
Please confirm the following (reply with `APPROVE` and any notes):

- [ ] Backup created of current `.env` and DB:  
  - DB backup command (run now if not done):
    ```bash
    mkdir -p backups/db
    cp data/trading_bot.db backups/db/trading_bot.db.$(date +%Y%m%dT%H%M%S)
    cp .env backups/db/.env.$(date +%Y%m%dT%H%M%S) || true
    ```
- [ ] Confirm branch naming: `feat/enterprise-hardening/<NN>-short-desc` (I will create `feat/enterprise-hardening/00-audit` first)
- [ ] Confirm CI runs on PRs and you will review PRs before merging to `main`.
- [ ] Confirm: Do NOT run `main.py --mode=live` without my explicit request and your `GO-LIVE` confirmation.
- [ ] Confirm preferred testing window (e.g., "weekdays 09:00-18:00 IST") for runs that may affect third-party APIs.

---

## 4) Reproduction & notes (artifacts)
- Full pytest output: `tmp/pytest_output.txt` (collection failed due to test requiring API keys). Please mark integration tests that require credentials with `@pytest.mark.integration`.
- Black output: `tmp/black_output.txt` (72 files would be reformatted). I recommend a single formatting PR to run `black .` and commit the changes.
- Ruff output: `tmp/ruff_output.txt` shows the CLI usage problem — use `ruff check .` or ensure `ruff` version supports `ruff .`.

---

## 5) Next steps I will take after you `APPROVE`
1. Create branch `feat/enterprise-hardening/00-audit` and push the PR skeleton with this document and `pytest`/`black` artifacts attached. (I will not enable any live trades.)
2. Open PR 01 to apply `black` formatting changes and add `pytest.ini` with `integration` marker. This simplifies future diffs.
3. After PR 01 merges, proceed with PR 02 (logging/tracing).

---

If you'd like I can create the `feat/enterprise-hardening/00-audit` branch file (the PR description file is added at `PRs/feat-enterprise-hardening-00-audit.md`) and prepare PR commits for step 1. Reply with `APPROVE` to begin, or tell me which checklist items to update before I start.
