#!/usr/bin/env python3
"""Emergency Cash Estimator — 270 item #187.

From current cash on hand and monthly essential expenses, estimate
how long the cash lasts: months = cash / monthly expenses,
days = months x 30. If a monthly income is entered, the burn is
expenses - income: if income covers expenses, the cash lasts
indefinitely (no burn). All assumptions are shown on the result —
nothing is hidden. Pure arithmetic on the user's own figures.
"""
import datetime

DAYS_PER_MONTH = 30


def _num(value, field, minimum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    return n


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    cash = _num(payload.get("current_cash"), "current_cash", minimum=0)
    expenses = _num(payload.get("monthly_expenses"),
                    "monthly_expenses", minimum=0)
    if expenses <= 0:
        raise ValueError("monthly_expenses must be > 0")
    income_raw = payload.get("monthly_income")
    income = 0.0 if income_raw in (None, "") else _num(
        income_raw, "monthly_income", minimum=0)
    ref_raw = payload.get("reference_date")
    ref = None
    if ref_raw:
        if not isinstance(ref_raw, str):
            raise ValueError("reference_date must be a YYYY-MM-DD date string")
        try:
            ref = datetime.date.fromisoformat(ref_raw.strip())
        except ValueError:
            raise ValueError("reference_date must be a valid YYYY-MM-DD date")
    return {"current_cash": cash, "monthly_expenses": expenses,
            "monthly_income": income, "reference_date": ref}


def build(inp):
    cash = inp["current_cash"]
    expenses = inp["monthly_expenses"]
    income = inp["monthly_income"]
    net_burn = round(expenses - income, 2)
    if net_burn <= 0:
        months = None
        days = None
        runway_end = None
        verdict = ("Income (Rs %s/month) covers essential expenses "
                   "(Rs %s/month) — cash is not being burned, so it "
                   "lasts indefinitely at current rates."
                   % (_inr(income), _inr(expenses)))
    else:
        months = round(cash / net_burn, 2)
        days = round(months * DAYS_PER_MONTH, 1)
        ref = inp["reference_date"] or datetime.date.today()
        runway_end = (ref + datetime.timedelta(days=int(days))).isoformat()
        verdict = ("At a net burn of Rs %s/month, Rs %s lasts about "
                   "%s month(s) / %s day(s)."
                   % (_inr(net_burn), _inr(cash), months, days))
    title = ("Emergency cash — Rs %s covers %s month(s) of essentials"
             % (_inr(cash), months)) if months is not None else \
        "Emergency cash — income covers expenses, no burn"
    return {
        "title": title,
        "inputs": {
            "current_cash": cash,
            "monthly_expenses": expenses,
            "monthly_income": income,
            "reference_date": (inp["reference_date"].isoformat()
                               if inp["reference_date"] else None),
        },
        "net_monthly_burn": net_burn,
        "months_of_runway": months,
        "days_of_runway": days,
        "runway_end_date": runway_end,
        "verdict": verdict,
        "breakdown": [
            "Cash on hand: Rs %s" % _inr(cash),
            "Monthly essential expenses: Rs %s" % _inr(expenses),
            "Monthly income: Rs %s" % _inr(income),
            "Net monthly burn (expenses - income): Rs %s" % _inr(net_burn),
        ] + ([
            "Runway: %s month(s) = %s day(s)" % (months, days),
            "Cash runs out around: %s" % runway_end,
        ] if months is not None else [
            "Runway: indefinite (no net burn)",
        ]),
        "footnotes": [
            "Assumptions shown in full: 1 month = 30 days; expenses "
            "and income stay flat; no interest, inflation, loans or "
            "one-off costs included.",
            "Runway = cash / (monthly expenses - monthly income).",
            "This is a planning estimate, not financial advice. "
            "Re-check with real bank/cash figures before acting.",
        ],
    }


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"])
        lines.append("")
        lines.append("**Verdict:** %s" % result["verdict"])
        if result["months_of_runway"] is not None:
            lines.append("**Runway:** %s month(s) / %s day(s)"
                         % (result["months_of_runway"],
                            result["days_of_runway"]))
            lines.append("**Runs out around:** %s"
                         % result["runway_end_date"])
        lines.append("")
        lines.append("## Breakdown")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        lines.append("## Assumptions")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        lines.append("Verdict: %s" % result["verdict"])
        if result["months_of_runway"] is not None:
            lines.append("Runway: %s month(s) / %s day(s)"
                         % (result["months_of_runway"],
                            result["days_of_runway"]))
            lines.append("Runs out around: %s" % result["runway_end_date"])
        lines.append("")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
