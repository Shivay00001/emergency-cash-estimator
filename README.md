# Emergency Cash Estimator

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

From current cash on hand and monthly essential expenses, estimate how many months/days the cash lasts. All assumptions are shown on the result.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules

- Net monthly burn = monthly essential expenses − monthly income.
- Runway (months) = cash on hand / net monthly burn; runway (days) = months x 30.
- If income covers expenses (net burn ≤ 0) the cash is not being burned, so the runway is indefinite.
- Runway end date = reference date (defaults to today) + runway days.
- Assumptions, shown on every result: 1 month = 30 days; expenses and income stay flat; no interest, inflation, loans or one-off costs included.
- Planning estimate only — not financial advice. Re-check with real bank/cash figures before acting.