# Project finance: modeling a solar farm

How do you finance a 37.5 million euro solar farm when the company that owns it has nothing else? In project finance, a company is created just for the project, and the banks are repaid only from the cash the project produces. So the key question is simple: how much debt can these cash flows safely carry?

I built a small model of a fictional 50 MW solar farm in the south of France to answer it, step by step.

![cash waterfall](1_cash_waterfall.png)

## What the model does

1. **Operating cash flows.** Production (with panels slowly losing efficiency), a fixed selling price set by contract, operating costs and taxes give the cash available each year to repay the debt: the CFADS.
2. **Debt sizing.** The banks require that each year's cash covers the debt payments at least 1.20 times (the DSCR). The loan is shaped so that every payment matches this ratio exactly, which tells us the maximum amount we can borrow.
3. **Returns.** What is left after the banks goes to the shareholders, which gives their return (equity IRR).
4. **Stress tests.** What happens if the price drops, the sun is weaker or costs go up, once the loan is signed?

## Results

| | Base case |
|---|---:|
| Construction cost | 37.5 M EUR |
| Debt raised | 28.3 M EUR (75%) |
| Equity invested | 9.2 M EUR |
| Minimum DSCR | 1.20x |
| Project IRR | 5.4% |
| Equity IRR | 6.7% |

Borrowing 75% of the cost turns a 5.4% project return into a 6.7% return for the shareholders. That is leverage. But it works both ways:

![stress tests](3_stress_tests.png)

A 10% drop in the selling price brings the DSCR down to 1.06x and the shareholders' return to 3.9%. The banks are still repaid, but their safety margin has almost disappeared: that is exactly why they ask for 1.20x from the start.

![debt balance](2_debt_balance.png)

## Run it

```
pip install -r requirements.txt
python main.py
```

All the assumptions are at the top of `main.py`: change them and see what happens. My notes on the concepts, in French, are in the [docs](docs) folder.

## Sources

- Yescombe, E. R. *Principles of Project Finance*, 2nd ed., Academic Press, 2014.
- Gatti, S. *Project Finance in Theory and Practice*, 3rd ed., Academic Press, 2018.
- Esty, B. C. (2004). Why Study Large Projects? An Introduction to Research on Project Finance. *European Financial Management*, 10(2).

*The project and its figures are fictional and only meant to illustrate the method.*
