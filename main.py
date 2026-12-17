"""
Project finance model of a solar farm (fictional case study).

Run:  python main.py
It prints the key results and saves 3 charts (PNG) in this folder.

The idea of project finance: a company (the "SPV") is created only to build and
run one asset. Lenders are repaid only from the cash this asset generates, so
the whole question is: how much debt can these cash flows safely carry?
"""

import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# 1. Assumptions (illustrative, of the right order of magnitude for France)
# ---------------------------------------------------------------------------

BASE = dict(
    capacity_mw=50,            # installed capacity (MW)
    capex_per_mw=0.75e6,       # construction cost, EUR per MW
    hours=1_200,               # production: MWh per MW per year (south of France)
    degradation=0.004,         # panels lose 0.4% of output per year
    tariff=60.0,               # selling price fixed by contract, EUR per MWh
    tariff_indexation=0.01,    # price indexed at +1% per year
    opex_per_mw=14_000,        # operating costs, EUR per MW per year
    opex_inflation=0.02,
    tax_rate=0.25,
    life=25,                   # operating years
    debt_tenor=18,             # years to repay the loan
    interest_rate=0.045,
    target_dscr=1.20,          # lenders want cash = 1.20 x debt service each year
)


def operating_cash_flows(p):

    """Revenue, opex and EBITDA for each operating year 1..life."""

    years = np.arange(1, p["life"] + 1)
    production = p["capacity_mw"] * p["hours"] * (1 - p["degradation"]) ** (years - 1)
    revenue = production * p["tariff"] * (1 + p["tariff_indexation"]) ** (years - 1)
    opex = p["capacity_mw"] * p["opex_per_mw"] * (1 + p["opex_inflation"]) ** (years - 1)

    return years, revenue, opex, revenue - opex


def run_model(p, debt_schedule=None):   # at first, the debt is not recalculated 

    """
    Full model. If debt_schedule is None, the debt is sized ("sculpted") so that
    every year's debt service = CFADS / target DSCR. Otherwise the given
    repayment schedule is kept (used to stress-test an existing financing).
    """

    years, revenue, opex, ebitda = operating_cash_flows(p)
    capex = p["capacity_mw"] * p["capex_per_mw"]
    depreciation = np.full(p["life"], capex / p["life"]) # create a list with the construction cost for each year ( for the bank )
    n, r = p["debt_tenor"], p["interest_rate"]

    interest = np.zeros(p["life"]) # Initialize a list 
    for _ in range(50):  # taxes depend on interest, interest depends on the debt: iterate
        tax = np.maximum(ebitda - depreciation - interest, 0) * p["tax_rate"] # No tax if benefit is negative !
        cfads = ebitda - tax  # Cash Flow Available for Debt Service
        if debt_schedule is None:
            service = np.zeros(p["life"])
            service[:n] = cfads[:n] / p["target_dscr"]
            debt = np.sum(service[:n] / (1 + r) ** np.arange(1, n + 1)) # Actualisation
            balance, repay = debt, np.zeros(p["life"])
            for t in range(n):
                interest[t] = balance * r
                repay[t] = service[t] - interest[t]
                balance -= repay[t]
        else:
            debt, repay = debt_schedule
            balance = debt
            for t in range(p["life"]):
                interest[t] = balance * r
                balance -= repay[t]
    service = interest + repay
    equity = capex - debt
    dividends = cfads - service
    with np.errstate(divide="ignore", invalid="ignore"):
        dscr = np.where(service > 0, cfads / service, np.nan)
    return dict(years=years, revenue=revenue, ebitda=ebitda, cfads=cfads, service=service,
                interest=interest, repay=repay, dividends=dividends, dscr=dscr,
                capex=capex, debt=debt, equity=equity,
                balance=debt - np.cumsum(repay))


def irr(flows):
    """Internal rate of return, found by bisection."""
    lo, hi = -0.9, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        npv = np.sum(flows / (1 + mid) ** np.arange(len(flows)))
        lo, hi = (mid, hi) if npv > 0 else (lo, mid)
    return mid


# ---------------------------------------------------------------------------
# 2. Base case
# ---------------------------------------------------------------------------

m = run_model(BASE)
equity_irr = irr(np.concatenate([[-m["equity"]], m["dividends"]]))
project_irr = irr(np.concatenate([[-m["capex"]], m["cfads"]]))

print("1. Base case")
print(f"   construction cost      : {m['capex'] / 1e6:6.1f} M EUR")
print(f"   debt raised            : {m['debt'] / 1e6:6.1f} M EUR ({m['debt'] / m['capex']:.0%} of the cost)")
print(f"   equity invested        : {m['equity'] / 1e6:6.1f} M EUR")
print(f"   revenue year 1         : {m['revenue'][0] / 1e6:6.2f} M EUR")
print(f"   minimum DSCR           : {np.nanmin(m['dscr']):.2f}x")
print(f"   project IRR            : {project_irr:.1%}")
print(f"   equity IRR             : {equity_irr:.1%}")

# Chart 1: where the cash goes each year

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.bar(m["years"], m["service"] / 1e6, label="debt service (to the banks)")
ax.bar(m["years"], m["dividends"] / 1e6, bottom=m["service"] / 1e6, label="dividends (to the shareholders)")
ax.set(title="Each year's cash: first the banks, then the shareholders",
       xlabel="operating year", ylabel="M EUR")
ax.legend(loc="lower left")

plt.savefig("1_cash_waterfall.png", dpi=120, bbox_inches="tight")

# Chart 2: debt balance and DSCR

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(np.concatenate([[0], m["years"]]), np.concatenate([[m["debt"]], m["balance"]]) / 1e6, lw=2)
ax.set(title="The loan is repaid in 18 years", xlabel="operating year", ylabel="debt outstanding (M EUR)")
plt.savefig("2_debt_balance.png", dpi=120, bbox_inches="tight")

# ---------------------------------------------------------------------------
# 3. Stress tests: what if things go wrong after the financing is signed?
# ---------------------------------------------------------------------------

schedule = (m["debt"], m["repay"])
scenarios = {
    "price -10%": dict(tariff=BASE["tariff"] * 0.9),
    "less sun (P90: -8%)": dict(hours=BASE["hours"] * 0.92),
    "opex +20%": dict(opex_per_mw=BASE["opex_per_mw"] * 1.2),
    "construction cost +10%": dict(capex_per_mw=BASE["capex_per_mw"] * 1.1),
}

print("\n2. Stress tests (same loan as in the base case)")
names, irrs = [], []

for name, change in scenarios.items():
    p = {**BASE, **change}
    s = run_model(p, debt_schedule=schedule)
    extra_equity = s["capex"] - m["capex"]  # a cost overrun is paid by the shareholders
    flows = np.concatenate([[-(m["equity"] + extra_equity)], s["dividends"]])
    names.append(name)
    irrs.append(irr(flows))
    print(f"   {name:24s} min DSCR {np.nanmin(s['dscr']):.2f}x   equity IRR {irrs[-1]:.1%}")

fig, ax = plt.subplots(figsize=(8, 3.8))
ax.barh(names, np.array(irrs) * 100, color="indianred")
ax.axvline(equity_irr * 100, color="black", ls="--", label=f"base case {equity_irr:.1%}")
ax.set(title="Shareholders take the hit first", xlabel="equity IRR (%)")
ax.legend()

plt.savefig("3_stress_tests.png", dpi=120, bbox_inches="tight")
