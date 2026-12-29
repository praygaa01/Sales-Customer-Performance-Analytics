"""Business analysis of NexaTech Retail sales in 2025.

Every function reads the star schema and returns a small table, so the notebooks, the
Excel control file, the SQL checks and the Power BI measures share one set of definitions.
Revenue, cost and profit always refer to Completed orders.

Usage: python src/analysis.py   (writes reports/tables and reports/figures)
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

import config as cfg

BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#c4c4c4"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
BILLION, MILLION = 1e9, 1e6


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
def load_star():
    folder = cfg.POWERBI_DATA_DIR
    return {
        "fact_sales": pd.read_csv(folder / "fact_sales.csv", parse_dates=["order_date"]),
        "dim_customer": pd.read_csv(folder / "dim_customer.csv", parse_dates=[
            "registration_date", "first_purchase_date", "last_purchase_date"]),
        "dim_product": pd.read_csv(folder / "dim_product.csv"),
        "dim_region": pd.read_csv(folder / "dim_region.csv"),
    }


def sales_view(star):
    """fact_sales joined to its dimensions."""
    return (star["fact_sales"]
            .merge(star["dim_product"][["product_id", "product_name", "category", "subcategory"]], on="product_id")
            .merge(star["dim_customer"][["customer_id", "customer_segment", "customer_type",
                                         "first_purchase_date", "rfm_segment"]], on="customer_id")
            .assign(month=lambda d: d["order_date"].dt.month))


def completed(sales):
    return sales[sales["order_status"] == "Completed"]


# --------------------------------------------------------------------------
# KPI tables
# --------------------------------------------------------------------------
def summarise(done, by):
    """Core metrics for each value of `by`."""
    out = done.groupby(by).agg(
        revenue=("net_sales", "sum"), profit=("contribution_profit", "sum"),
        orders=("order_id", "nunique"), customers=("customer_id", "nunique"), quantity=("quantity", "sum"))
    out["aov"] = out["revenue"] / out["orders"]
    out["profit_margin"] = out["profit"] / out["revenue"]
    out["revenue_share"] = out["revenue"] / out["revenue"].sum()
    out["profit_share"] = out["profit"] / out["profit"].sum()
    return out


def headline_kpis(sales):
    done = completed(sales)
    revenue, profit = done["net_sales"].sum(), done["contribution_profit"].sum()
    orders, customers = done["order_id"].nunique(), done["customer_id"].nunique()
    per_customer = done.groupby("customer_id")["order_id"].nunique()
    new = done.loc[done["customer_type"] == "New in 2025", "customer_id"].nunique()
    status = sales.groupby("order_status")["order_id"].nunique()
    returned = sales[sales["order_status"] == "Returned"]
    return pd.Series({
        "gross_sales": done["gross_sales"].sum(), "total_discount": done["discount_allocated"].sum(),
        "total_revenue": revenue, "total_cogs": done["cogs"].sum(),
        "total_shipping_cost": done["shipping_allocated"].sum(), "total_profit": profit,
        "profit_margin": profit / revenue, "total_orders": orders, "average_order_value": revenue / orders,
        "total_quantity": done["quantity"].sum(), "total_customers": customers,
        "new_customers": new, "returning_customers": customers - new,
        "repeat_purchase_rate": (per_customer >= 2).mean(),
        "revenue_per_customer": revenue / customers, "orders_per_customer": orders / customers,
        "profit_per_customer": profit / customers,
        "all_orders": status.sum(), "cancelled_orders": status["Cancelled"], "returned_orders": status["Returned"],
        "cancellation_rate": status["Cancelled"] / status.sum(),
        "return_rate": status["Returned"] / (status["Completed"] + status["Returned"]),
        "returned_order_value": returned["net_sales"].sum(),
        "lost_shipping_on_returns": returned["shipping_allocated"].sum(),
    })


def monthly(sales):
    done = completed(sales)
    out = summarise(done, "month")
    out["revenue_growth"] = out["revenue"].pct_change()
    is_new = (done["customer_type"] == "New in 2025") & (done["first_purchase_date"].dt.month == done["month"])
    out["new_customers"] = done[is_new].groupby("month")["customer_id"].nunique()
    out["returning_customers"] = out["customers"] - out["new_customers"]
    return out.drop(columns=["revenue_share", "profit_share"])


def order_level(sales):
    keys = ["order_id", "order_date", "order_status", "payment_method", "shipping_region",
            "customer_id", "customer_segment"]
    value = ["gross_sales", "discount_allocated", "net_sales", "cogs", "shipping_allocated", "contribution_profit"]
    return sales.groupby(keys, as_index=False)[value].sum()


def discount_effect(sales):
    """Margin by discount depth, separately for consumers and business customers."""
    orders = order_level(completed(sales))
    rate = orders["discount_allocated"] / orders["gross_sales"]
    orders["discount_band"] = pd.cut(rate, [-1, 0, .05, .10, 1], labels=["No discount", "Up to 5%", "5-10%", "Over 10%"])
    orders["customer_group"] = np.where(orders["customer_segment"] == "Consumer", "Consumer", "Business")
    out = orders.groupby(["customer_group", "discount_band"], observed=True).agg(
        orders=("order_id", "size"), revenue=("net_sales", "sum"), gross=("gross_sales", "sum"),
        cogs=("cogs", "sum"), profit=("contribution_profit", "sum"))
    out["profit_margin"] = out["profit"] / out["revenue"]
    out["margin_before_discount"] = 1 - out["cogs"] / out["gross"]
    return out.reset_index()


def region_category_margin(sales):
    done = completed(sales)
    totals = done.groupby(["shipping_region", "category"])[["net_sales", "contribution_profit"]].sum()
    return (totals["contribution_profit"] / totals["net_sales"]).unstack().loc[cfg.REGIONS]


def region_cost(sales):
    done = completed(sales)
    out = summarise(done, "shipping_region")
    out["shipping_pct_revenue"] = done.groupby("shipping_region")["shipping_allocated"].sum() / out["revenue"]
    return out.sort_values("revenue", ascending=False)


def rate_table(sales, by, status):
    """Share of orders with a status. Returns are measured against delivered orders only."""
    base = sales if status == "Cancelled" else sales[sales["order_status"] != "Cancelled"]
    total = base.groupby(by)["order_id"].nunique()
    hit = base[base["order_status"] == status].groupby(by)["order_id"].nunique()
    return pd.DataFrame({"orders": total, "affected": hit, "rate": hit / total}).sort_values("rate", ascending=False)


def rfm_summary(star):
    dim = star["dim_customer"].dropna(subset=["rfm_monetary"])
    out = dim.groupby("rfm_segment").agg(
        customers=("customer_id", "size"), revenue=("rfm_monetary", "sum"),
        avg_orders=("rfm_frequency", "mean"), avg_recency_days=("rfm_recency_days", "mean"))
    out["revenue_share"] = out["revenue"] / out["revenue"].sum()
    out["customer_share"] = out["customers"] / out["customers"].sum()
    out["revenue_per_customer"] = out["revenue"] / out["customers"]
    return out.sort_values("revenue", ascending=False)


def insight_figures(sales):
    """Supporting figures and what-if estimates quoted in reports/findings.md and recommendations.md.

    The estimates are arithmetic on 2025 results. They assume customers do not change behaviour,
    so they show the size of an opportunity, not a forecast.
    """
    orders, done = order_level(sales), completed(sales)
    finished = orders[orders["order_status"] == "Completed"]

    def margin(frame):
        return frame["contribution_profit"].sum() / frame["net_sales"].sum()

    def discount_rate(frame):
        return frame["discount_allocated"].sum() / frame["gross_sales"].sum()

    # Margin decline after the first quarter
    first = margin(finished[finished["order_date"].dt.quarter == 1])
    second_half = finished[finished["order_date"].dt.month >= 7]

    # Four largest online sale days
    sale = finished["order_date"].isin(pd.to_datetime(["2025-09-09", "2025-10-10", "2025-11-11", "2025-12-12"]))

    # Accessories sold together with a phone, tablet, laptop, desktop or monitor
    baskets = done.groupby("order_id")["category"].agg(set)
    device = baskets[baskets.map(lambda c: bool(c & {"Laptops & Computers", "Smartphones & Tablets"}))]
    attached = device[device.map(lambda c: "Accessories" in c)].index
    accessory = done[(done["category"] == "Accessories") & done["order_id"].isin(attached)]
    accessory_profit = accessory["contribution_profit"].sum() / len(attached)

    # Cash on Delivery
    cod = orders[orders["payment_method"] == "Cash on Delivery"]
    cod_cancelled, cod_done = cod[cod["order_status"] == "Cancelled"], cod[cod["order_status"] == "Completed"]
    bank = orders[orders["payment_method"] == "Bank Transfer"]
    avoidable = len(cod_cancelled) - len(cod) * (bank["order_status"] == "Cancelled").mean()

    # Consumer orders discounted by more than 10%
    consumer = finished[finished["customer_segment"] == "Consumer"]
    deep = consumer[consumer["discount_allocated"] / consumer["gross_sales"] > .10]

    # Delivery to Maluku & Papua
    remote = done[done["shipping_region"] == "Maluku & Papua"]
    remote_home = remote[remote["category"] == "Smart Home"]
    java = done[done["shipping_region"] == "Java"]
    java_rate = java["shipping_allocated"].sum() / java["net_sales"].sum()

    spend = done.groupby("customer_id")["net_sales"].sum().sort_values(ascending=False)
    at_risk = done.loc[done["rfm_segment"] == "At Risk", "customer_id"].nunique()
    return pd.Series({
        "q1_margin": first, "second_half_margin": margin(second_half),
        "estimate_profit_gap_second_half": first * second_half["net_sales"].sum() - second_half["contribution_profit"].sum(),
        "sale_days_order_share": sale.mean(), "sale_days_margin": margin(finished[sale]),
        "other_days_margin": margin(finished[~sale]), "sale_days_discount_rate": discount_rate(finished[sale]),
        "other_days_discount_rate": discount_rate(finished[~sale]),
        "device_orders": len(device), "device_orders_with_accessory": len(attached) / len(device),
        "accessory_profit_per_attached_order": accessory_profit,
        "estimate_profit_10pt_more_attachment": .10 * len(device) * accessory_profit,
        "cod_cancelled_value": cod_cancelled["net_sales"].sum(), "cod_avoidable_cancellations": avoidable,
        "estimate_profit_cod_at_bank_transfer_rate": avoidable * cod_done["contribution_profit"].mean(),
        "deep_discount_loss_making_share": (deep["contribution_profit"] < 0).mean(),
        "estimate_profit_discount_cap_10pct": (deep["discount_allocated"] - .10 * deep["gross_sales"]).sum(),
        "remote_smart_home_shipping_rate": remote_home["shipping_allocated"].sum() / remote_home["net_sales"].sum(),
        "estimate_profit_remote_shipping_at_java_rate": remote["shipping_allocated"].sum() - java_rate * remote["net_sales"].sum(),
        "estimate_profit_reactivate_10pct_at_risk": .10 * at_risk * finished["contribution_profit"].mean(),
        "loss_making_orders": (finished["contribution_profit"] < 0).sum(),
        "loss_making_total": finished.loc[finished["contribution_profit"] < 0, "contribution_profit"].sum(),
        "top_10pct_customer_revenue_share": spend.head(len(spend) // 10).sum() / spend.sum(),
    })


def build_tables(star):
    sales = sales_view(star)
    done = completed(sales)
    return {
        "kpi_summary": headline_kpis(sales).rename("value").rename_axis("metric").to_frame(),
        "insight_figures": insight_figures(sales).rename("value").rename_axis("metric").to_frame(),
        "monthly": monthly(sales),
        "quarterly": summarise(done.assign(quarter="Q" + done["order_date"].dt.quarter.astype(str)), "quarter"),
        "category": summarise(done, "category").sort_values("revenue", ascending=False),
        "product": summarise(done, ["product_name", "category"]).sort_values("revenue", ascending=False),
        "region": region_cost(sales),
        "customer_segment": summarise(done, "customer_segment").sort_values("revenue", ascending=False),
        "customer_type": summarise(done, "customer_type"),
        "rfm_segment": rfm_summary(star),
        "discount_effect": discount_effect(sales).set_index("customer_group"),
        "region_category_margin": region_category_margin(sales),
        "cancellation_by_payment": rate_table(sales, "payment_method", "Cancelled"),
        "return_by_category": rate_table(sales, "category", "Returned"),
    }


# --------------------------------------------------------------------------
# Charts
# --------------------------------------------------------------------------
def style():
    sns.set_theme(style="white", rc={
        "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
        "axes.titlecolor": INK, "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
        "axes.grid": False, "grid.color": GRID, "figure.dpi": 110, "savefig.dpi": 160})


def heading(fig, title, subtitle):
    fig.suptitle(title, x=0.02, y=.985, ha="left", va="top", fontsize=13.5, fontweight="bold").set_in_layout(False)
    fig.text(0.02, .985 - .36 / fig.get_figheight(), subtitle, ha="left", va="top", color=MUTED, fontsize=9.5).set_in_layout(False)
    fig.tight_layout(rect=(0.01, 0, .99, 1 - .72 / fig.get_figheight()))


def ranked_bars(ax, values, labels, highlight=(), title=None):
    """Horizontal bars, largest on top, value printed at the end of each bar."""
    colors = [ORANGE if name in highlight else BLUE for name in values.index]
    bars = ax.barh([str(i) for i in values.index], values, color=colors, height=.66)
    ax.bar_label(bars, labels=labels, padding=4, color=INK, fontsize=9)
    if not ax.yaxis_inverted():  # shared axes must be inverted only once
        ax.invert_yaxis()
    ax.set_xticks([])
    ax.margins(x=.18)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    if title:
        ax.set_title(title, loc="left", fontsize=10.5)


def chart_monthly(t):
    m = t["monthly"]
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.8), sharex=True, height_ratios=[1.7, 1])
    peak = set(m["revenue"].nlargest(2).index)
    bars = axes[0].bar(m.index, m["revenue"] / BILLION, color=[ORANGE if i in peak else BLUE for i in m.index], width=.66)
    axes[0].bar_label(bars, fmt="%.1f", padding=3, fontsize=9)
    axes[0].set_yticks([])
    axes[0].set_title("Revenue (Rp billion), two highest months in orange", loc="left", fontsize=10.5)
    axes[1].plot(m.index, m["profit_margin"] * 100, color=BLUE, lw=2, marker="o", ms=6)
    low, high = m["profit_margin"].idxmin(), m["profit_margin"].idxmax()
    for i, dy in ((low, -15), (high, 9)):
        axes[1].annotate(f"{m.loc[i, 'profit_margin']:.1%}", (i, m.loc[i, "profit_margin"] * 100),
                         xytext=(0, dy), textcoords="offset points", ha="center", fontsize=9)
    axes[1].set_ylim(m["profit_margin"].min() * 100 - 1.2, m["profit_margin"].max() * 100 + 1)
    axes[1].grid(axis="y")
    axes[1].set_title("Profit margin (%), axis does not start at zero", loc="left", fontsize=10.5)
    axes[1].set_xticks(range(1, 13), MONTHS)
    heading(fig, "Revenue peaks at year end, but margin is highest early in the year",
            "Completed orders by month, 2025")
    return fig


def chart_category(t):
    c = t["category"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.3), sharey=True)
    ranked_bars(axes[0], c["revenue"] / BILLION, [f"{v / BILLION:.1f}  ({s:.0%})" for v, s in
                zip(c["revenue"], c["revenue_share"])], title="Revenue, Rp billion (share)")
    ranked_bars(axes[1], c["profit_margin"], [f"{v:.1%}" for v in c["profit_margin"]], title="Profit margin")
    heading(fig, "The two largest categories earn the lowest margins", "Completed orders by product category, 2025")
    return fig


def chart_products(t):
    p = t["product"].reset_index("category").sort_values("profit", ascending=False)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    for ax, part, title in ((axes[0], p.head(10), "Highest profit"), (axes[1], p.tail(10), "Lowest profit")):
        ranked_bars(ax, part["profit"] / MILLION, [f"{v / MILLION:,.0f}  ({m:.0%})" for v, m in
                    zip(part["profit"], part["profit_margin"])], title=f"{title}, Rp million (margin)")
    top = p["profit"].head(10).sum() / p["profit"].sum()
    heading(fig, f"Ten products generate {top:.0%} of profit", "Completed orders by product, 2025. The two panels use different scales.")
    return fig


def chart_region(t):
    r = t["region"]
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.9), sharey=True)
    ranked_bars(axes[0], r["revenue"] / BILLION, [f"{v / BILLION:.1f}  ({s:.0%})" for v, s in
                zip(r["revenue"], r["revenue_share"])], title="Revenue, Rp billion (share)")
    worst = [r["profit_margin"].idxmin()]
    ranked_bars(axes[1], r["profit_margin"], [f"{v:.1%}" for v in r["profit_margin"]], worst, "Profit margin")
    ranked_bars(axes[2], r["shipping_pct_revenue"], [f"{v:.1%}" for v in r["shipping_pct_revenue"]], worst,
                "Shipping cost as % of revenue")
    heading(fig, f"Shipping cost explains the weak margin in {worst[0]}", "Completed orders by delivery region, 2025. Lowest margin in orange.")
    return fig


def chart_region_category(t):
    table = t["region_category_margin"] * 100
    fig, ax = plt.subplots(figsize=(11.5, 4.2))
    sns.heatmap(table, annot=True, fmt=".0f", cmap=sns.light_palette("#257de0", as_cmap=True), vmin=0,
                annot_kws={"color": INK},
                linewidths=2, linecolor="white", cbar_kws={"label": "Profit margin (%)"}, ax=ax)
    ax.set(xlabel="", ylabel="")
    ax.set_xticks(ax.get_xticks(), [str(c).replace(" & ", " &\n") for c in table.columns], rotation=0, fontsize=9)
    ax.tick_params(length=0, labelcolor=INK)
    region, category = table.stack().idxmin()
    heading(fig, f"{category} in {region} is the weakest combination", "Profit margin (%) by delivery region and category, 2025")
    return fig


def chart_discount(t):
    d = t["discount_effect"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    for ax, group in zip(axes, ("Consumer", "Business")):
        part = d.loc[group].set_index("discount_band")
        ranked_bars(ax, part["profit_margin"], [f"{m:.1%}  ({n:,} orders)" for m, n in
                    zip(part["profit_margin"], part["orders"])], title=group)
        ax.margins(x=.45)
    heading(fig, "Profit margin by size of discount", "Discount as % of order value before discount. Completed orders, 2025.")
    return fig


def chart_segment(t):
    s = t["customer_segment"]
    fig, axes = plt.subplots(1, 3, figsize=(11, 2.9), sharey=True)
    share = s["customers"] / s["customers"].sum()
    ranked_bars(axes[0], share, [f"{v:.0%}" for v in share], title="Share of customers")
    ranked_bars(axes[1], s["revenue_share"], [f"{v:.0%}" for v in s["revenue_share"]], title="Share of revenue")
    ranked_bars(axes[2], s["aov"] / MILLION, [f"{v / MILLION:.1f}" for v in s["aov"]], title="Average order value, Rp million")
    business = s.drop(index="Consumer")
    heading(fig, f"Business customers are {1 - share['Consumer']:.0%} of buyers but bring {business['revenue_share'].sum():.0%} of revenue",
            "Customers with at least one completed order, 2025")
    return fig


def chart_new_returning(t):
    m = t["monthly"]
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(m.index, m["returning_customers"], color=BLUE, width=.66, label="Returning or existing", edgecolor="white")
    ax.bar(m.index, m["new_customers"], bottom=m["returning_customers"], color=ORANGE, width=.66, label="New", edgecolor="white")
    for i, row in m.iterrows():
        ax.text(i, row["customers"] + 20, f"{row['new_customers'] / row['customers']:.0%}", ha="center", fontsize=9)
    ax.set_xticks(range(1, 13), MONTHS)
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    ax.set_ylabel("Active customers")
    ax.set_ylim(0, m["customers"].max() * 1.22)
    ax.legend(frameon=False, ncols=2, loc="upper left")
    heading(fig, "Active customers by month: new and returning", "Label = share of new customers. New = registered in 2025 and buying for the first time.")
    return fig


def chart_rfm(t):
    r = t["rfm_segment"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    ranked_bars(axes[0], r["customer_share"], [f"{v:.0%}  ({n:,})" for v, n in zip(r["customer_share"], r["customers"])],
                title="Share of customers (count)")
    ranked_bars(axes[1], r["revenue_share"], [f"{v:.0%}  (Rp {x / BILLION:.1f} bn)" for v, x in
                zip(r["revenue_share"], r["revenue"])], title="Share of revenue")
    axes[0].margins(x=.3)
    axes[1].margins(x=.35)
    heading(fig, f"Champions are {r.loc['Champions', 'customer_share']:.0%} of customers and {r.loc['Champions', 'revenue_share']:.0%} of revenue",
            "RFM segments based on recency and frequency of completed orders, 2025")
    return fig


def chart_lost_orders(t):
    c, r = t["cancellation_by_payment"], t["return_by_category"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.9))
    ranked_bars(axes[0], c["rate"], [f"{v:.1%}" for v in c["rate"]], [c.index[0]], "Cancellation rate by payment method")
    ranked_bars(axes[1], r["rate"], [f"{v:.1%}" for v in r["rate"]], [r.index[0]], "Return rate by category in the order")
    heading(fig, f"{c.index[0]} orders are cancelled most, {r.index[0].lower()} orders returned most",
            "Cancelled as % of all orders. Returned as % of delivered orders. Highest value in orange.")
    return fig


CHARTS = {
    "01_monthly_revenue_margin": chart_monthly, "02_category_revenue_margin": chart_category,
    "03_product_profit": chart_products, "04_region_margin_shipping": chart_region,
    "05_region_category_margin": chart_region_category, "06_discount_margin": chart_discount,
    "07_customer_segments": chart_segment, "08_new_returning_customers": chart_new_returning,
    "09_rfm_segments": chart_rfm, "10_cancellations_returns": chart_lost_orders,
}


def main():
    tables = build_tables(load_star())
    for folder in (cfg.TABLES_DIR, cfg.FIGURES_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(cfg.TABLES_DIR / f"{name}.csv", float_format="%.6f", lineterminator="\n")
    style()
    for name, draw in CHARTS.items():
        fig = draw(tables)
        fig.savefig(cfg.FIGURES_DIR / f"{name}.png", facecolor="white")
        plt.close(fig)
    print(tables["kpi_summary"]["value"].to_string(float_format=lambda v: f"{v:,.4f}"))
    print(f"\n{len(tables)} tables and {len(CHARTS)} charts saved in {cfg.ROOT / 'reports'}")


if __name__ == "__main__":
    main()
