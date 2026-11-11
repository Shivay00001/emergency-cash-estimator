#!/usr/bin/env python3
"""Sim tests for emergency-cash-estimator (no server, no LLM).

Run: python3 test_sim.py
Acceptance: Rs 90,000 cash / Rs 30,000 monthly expenses = 3 months
= 90 days; from 2026-11-11 the runway ends 2027-02-09.
"""
import sys

import emergency_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    r = emergency_engine.build(emergency_engine.parse_inputs({
        "current_cash": 90000, "monthly_expenses": 30000,
        "monthly_income": 0, "reference_date": "2026-11-11"}))
    check("months 3.0", r["months_of_runway"] == 3.0,
          str(r["months_of_runway"]))
    check("days 90", r["days_of_runway"] == 90.0, str(r["days_of_runway"]))
    check("runway end 2027-02-09", r["runway_end_date"] == "2027-02-09",
          str(r["runway_end_date"]))
    check("net burn 30000", r["net_monthly_burn"] == 30000)
    # partial month: 50000 / 30000 = 1.67 months = 50.1 days
    r = emergency_engine.build(emergency_engine.parse_inputs({
        "current_cash": 50000, "monthly_expenses": 30000,
        "monthly_income": 0}))
    check("months 1.67", r["months_of_runway"] == 1.67,
          str(r["months_of_runway"]))
    check("days 50.1", r["days_of_runway"] == 50.1, str(r["days_of_runway"]))
    # income offsets burn: 90000 / (30000-10000) = 4.5 months
    r = emergency_engine.build(emergency_engine.parse_inputs({
        "current_cash": 90000, "monthly_expenses": 30000,
        "monthly_income": 10000}))
    check("income: months 4.5", r["months_of_runway"] == 4.5,
          str(r["months_of_runway"]))
    check("income: net burn 20000", r["net_monthly_burn"] == 20000)
    # income covers expenses -> indefinite
    r = emergency_engine.build(emergency_engine.parse_inputs({
        "current_cash": 90000, "monthly_expenses": 30000,
        "monthly_income": 30000}))
    check("covered: months None", r["months_of_runway"] is None)
    check("covered: verdict indefinite", "indefinitely" in r["verdict"])
    # zero cash -> 0 months
    r = emergency_engine.build(emergency_engine.parse_inputs({
        "current_cash": 0, "monthly_expenses": 30000,
        "monthly_income": 0}))
    check("zero cash 0 months", r["months_of_runway"] == 0.0)
    # validation
    for bad, why in [
            ({"current_cash": -1, "monthly_expenses": 30000}, "cash -ve"),
            ({"current_cash": 90000, "monthly_expenses": 0}, "expenses 0"),
            ({"current_cash": 90000, "monthly_expenses": -5}, "expenses -ve"),
            ({"current_cash": 90000, "monthly_expenses": 30000,
              "monthly_income": -1}, "income -ve"),
            ({"current_cash": 90000, "monthly_expenses": 30000,
              "reference_date": "11-11-2026"}, "bad ref date"),
            ("not a dict", "non-dict payload"),
    ]:
        try:
            emergency_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    # export renders + assumptions shown
    r = emergency_engine.build(emergency_engine.parse_inputs({
        "current_cash": 90000, "monthly_expenses": 30000,
        "monthly_income": 0, "reference_date": "2026-11-11"}))
    md = emergency_engine.export_text(r, "md")
    check("export md has 3.0 month(s)", "3.0 month(s)" in md, md[:300])
    check("assumptions: 30 days", "1 month = 30 days" in md)
    txt = emergency_engine.export_text(r, "txt")
    check("export txt has end date", "2027-02-09" in txt)
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
