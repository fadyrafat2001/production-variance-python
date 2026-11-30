# Material cost variance in Python (pandas)

Independent recomputation of the synthetic case in [production-material-variance](https://github.com/fadyrafat2001/production-material-variance). The data is synthetic. No employer data is used.

## Business question
Material cost ran over standard. How much of the overrun is price (paid more per kg) and how much is usage (consumed more kg than allowed), and where does it sit?

## Method
For each material row of an order:

- Standard allowed kg = actual output units x standard kg per unit
- Price variance = actual kg x (actual price - standard price)
- Usage variance = (actual kg - standard allowed kg) x standard price
- Total variance = actual cost - standard cost

Price variance uses consumed material, not purchases. The two parts add up to the total on every row (checked in code).

## Results (36 orders, 72 material rows, Jul-Sep 2026)

| | EGP |
|---|---|
| Price variance | 256,311.44 |
| Usage variance | 182,638.08 |
| **Total adverse variance** | **438,949.52** |

- **September drives it.** 327,688 EGP (13.3% over standard) against 76,366 in July (3.1%) and 34,896 in August (1.4%). Price variance alone jumped to 201,084 in September.
- **Panel C is the problem product.** 7.5% over standard, and its usage variance (121,812) is more than the other two products combined.
- **Resin is 82% of the variance** (358,733 EGP), mostly price. Filler has the higher rate (7.1%) and is mostly usage.

![By product](images/variance_by_product.svg)
![By month](images/variance_by_month.svg)
![By material](images/variance_by_material.svg)
![Top orders](images/top_orders.svg)

## Suggested actions (what I would check next)
1. September resin purchasing: why did issue prices rise, and was it a contract change or spot buying?
2. Panel C usage: scrap, yield or recipe drift on the production lines.
3. Review standard prices if the September level persists.

## Validation
`variance_analysis.py` asserts that the totals match the reference figures from the Power BI case study (price 256,311.44, usage 182,638.08, total 438,949.52), that price + usage = total on every row, and that the data has 36 orders and 72 rows. The checks pass. The reference figures come from the Excel support file of the original repo.

## Limits
Labour and overhead are excluded. All numbers describe a designed synthetic scenario, not a real business outcome. This is a pandas analysis, not a Power BI report: the Power BI model in the original repo is still untested in Desktop.

## Run it
```
pip install -r requirements.txt
python variance_analysis.py
```
Writes summary CSVs and the charts in `images/`. `data/MaterialInput.csv` is the MaterialInput sheet of the case-study workbook.

---
Prepared with assistant support (Instinct); the logic and results were checked by running the script.
