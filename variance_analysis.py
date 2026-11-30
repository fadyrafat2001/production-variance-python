"""Material cost variance (price vs usage) with pandas.

Reads the synthetic MaterialInput table (exported from the case-study workbook), recomputes the variances and checks them
against the reference figures in the Power BI case study.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.rcParams["svg.fonttype"] = "none"
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
SRC = ROOT / "data" / "MaterialInput.csv"
OUT = ROOT / "images"
REF = {"price": 256311.44, "usage": 182638.08, "total": 438949.52}

def load():
    f = pd.read_csv(SRC)
    f["Standard_Allowed_kg"] = f["Actual_Output_units"] * f["Standard_kg_per_unit"]
    f["Standard_Cost"] = f["Standard_Allowed_kg"] * f["Standard_Price_EGP_per_kg"]
    f["Actual_Cost"] = f["Actual_Consumed_kg"] * f["Actual_Issue_Price_EGP_per_kg"]
    f["Price_Var"] = f["Actual_Consumed_kg"] * (f["Actual_Issue_Price_EGP_per_kg"] - f["Standard_Price_EGP_per_kg"])
    f["Usage_Var"] = (f["Actual_Consumed_kg"] - f["Standard_Allowed_kg"]) * f["Standard_Price_EGP_per_kg"]
    f["Total_Var"] = f["Actual_Cost"] - f["Standard_Cost"]
    return f

def checks(f):
    t = f[["Price_Var", "Usage_Var", "Total_Var"]].sum().round(2)
    assert abs(t.Price_Var - REF["price"]) < 0.01, t.Price_Var
    assert abs(t.Usage_Var - REF["usage"]) < 0.01, t.Usage_Var
    assert abs(t.Total_Var - REF["total"]) < 0.01, t.Total_Var
    assert abs((f.Total_Var - f.Price_Var - f.Usage_Var).abs().max()) < 1e-6  # row-level reconciliation
    assert f.Order_ID.nunique() == 36 and len(f) == 72
    return t

def summary(f, by):
    g = f.groupby(by)[["Standard_Cost", "Actual_Cost", "Price_Var", "Usage_Var", "Total_Var"]].sum()
    g["Variance_Pct"] = g.Total_Var / g.Standard_Cost * 100
    return g.round(2)

def stacked(g, title, name):
    ax = g[["Price_Var", "Usage_Var"]].plot(kind="bar", stacked=True, figsize=(8, 4.5),
                                            color=["#1f4e79", "#e08a1e"], width=0.65)
    ax.set_title(title); ax.set_ylabel("Adverse variance (EGP)"); ax.set_xlabel("")
    ax.legend(["Price variance", "Usage variance"], frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    plt.xticks(rotation=0)
    for i, v in enumerate(g.Total_Var):
        ax.text(i, v, f"{v:,.0f}", ha="center", va="bottom", fontsize=9)
    plt.tight_layout(); plt.savefig(OUT / name, format="svg"); plt.close()

def main():
    f = load()
    t = checks(f)
    print(t.to_string())
    for by in ["Product", "Month", "Material"]:
        s = summary(f, by); print("\n", s.to_string()); s.to_csv(ROOT / f"summary_by_{by.lower()}.csv")
    stacked(summary(f, "Product"), "Variance by product", "variance_by_product.svg")
    stacked(summary(f, "Month"), "Variance by month", "variance_by_month.svg")
    stacked(summary(f, "Material"), "Variance by material", "variance_by_material.svg")
    top = f.groupby("Order_ID")["Total_Var"].sum().sort_values(ascending=False).head(10)[::-1]
    ax = top.plot(kind="barh", figsize=(8, 4.5), color="#1f4e79")
    ax.set_title("Top 10 orders by adverse variance"); ax.set_xlabel("EGP"); ax.set_ylabel("")
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout(); plt.savefig(OUT / "top_orders.svg", format="svg"); plt.close()
    print("\nAll checks passed.")

if __name__ == "__main__":
    main()
