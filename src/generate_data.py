"""Generate the synthetic NexaTech Retail dataset (January-December 2025).

NexaTech Retail is a fictional company and every record here is artificial.

The script works in two steps:
1. build_clean_tables() creates four internally consistent tables.
2. inject_quality_issues() adds a small, documented set of defects that imitate
   a real export. The result is saved to data/raw and cleaned later in the project.

Usage: python src/generate_data.py
"""
import numpy as np
import pandas as pd

import config as cfg

# --------------------------------------------------------------------------
# Reference data
# --------------------------------------------------------------------------
# (name, category, subcategory, unit cost, selling price, weight kg, popularity)
PRODUCTS = [
    ("Novexa One Lite", "Smartphones & Tablets", "Smartphone", 1_610_000, 1_849_000, 0.5, 10),
    ("Novexa One", "Smartphones & Tablets", "Smartphone", 2_560_000, 2_949_000, 0.5, 9),
    ("Novexa One Pro", "Smartphones & Tablets", "Smartphone", 5_190_000, 6_049_000, 0.5, 5),
    ("Novexa Ultra 5G", "Smartphones & Tablets", "Smartphone", 9_850_000, 11_699_000, 0.6, 2),
    ("Zentrio A3", "Smartphones & Tablets", "Smartphone", 1_290_000, 1_449_000, 0.5, 8),
    ("Zentrio A7", "Smartphones & Tablets", "Smartphone", 3_340_000, 3_799_000, 0.5, 6),
    ("Zentrio Fold", "Smartphones & Tablets", "Smartphone", 14_900_000, 17_499_000, 0.7, 0.6),
    ("Novexa Tab 10", "Smartphones & Tablets", "Tablet", 2_830_000, 3_299_000, 0.9, 4),
    ("Novexa Tab 12 Pro", "Smartphones & Tablets", "Tablet", 6_420_000, 7_549_000, 1.1, 1.5),
    ("Zentrio Tab Kids", "Smartphones & Tablets", "Tablet", 1_420_000, 1_699_000, 0.8, 2),
    ("Corvane Book 14", "Laptops & Computers", "Laptop", 5_980_000, 6_799_000, 2.4, 8),
    ("Corvane Book 15 Plus", "Laptops & Computers", "Laptop", 8_120_000, 9_299_000, 2.7, 6),
    ("Corvane Air 13", "Laptops & Computers", "Laptop", 10_900_000, 12_599_000, 2.0, 4),
    ("Corvane Pro 16", "Laptops & Computers", "Laptop", 17_300_000, 20_199_000, 3.0, 1.5),
    ("Corvane Titan Gaming 15", "Laptops & Computers", "Laptop", 14_450_000, 16_749_000, 3.4, 2),
    ("Deskora Mini PC", "Laptops & Computers", "Desktop", 4_270_000, 4_999_000, 2.5, 3),
    ("Deskora Office Tower", "Laptops & Computers", "Desktop", 6_650_000, 7_699_000, 9.0, 2),
    ("Viewra 24 FHD Monitor", "Laptops & Computers", "Monitor", 1_270_000, 1_549_000, 5.5, 6),
    ("Viewra 27 QHD Monitor", "Laptops & Computers", "Monitor", 2_480_000, 3_049_000, 7.0, 3),
    ("Viewra 34 Ultrawide", "Laptops & Computers", "Monitor", 4_630_000, 5_699_000, 11.0, 1),
    ("Sonique Buds", "Audio", "Earbuds", 238_000, 349_000, 0.3, 10),
    ("Sonique Buds Pro", "Audio", "Earbuds", 615_000, 899_000, 0.3, 6),
    ("Sonique Studio Headphones", "Audio", "Headphones", 1_010_000, 1_449_000, 0.8, 3),
    ("Sonique Wired Headset", "Audio", "Headphones", 139_000, 219_000, 0.5, 5),
    ("Sonique Go Speaker", "Audio", "Speaker", 286_000, 429_000, 0.9, 6),
    ("Sonique Party Speaker", "Audio", "Speaker", 1_190_000, 1_649_000, 6.0, 1.5),
    ("Sonique Bar 200", "Audio", "Soundbar", 1_060_000, 1_399_000, 5.0, 1.5),
    ("Pulsera Band 3", "Wearables", "Fitness Band", 312_000, 449_000, 0.3, 8),
    ("Pulsera Band Pro", "Wearables", "Fitness Band", 560_000, 799_000, 0.3, 4),
    ("Pulsera Watch S", "Wearables", "Smartwatch", 1_160_000, 1_599_000, 0.4, 5),
    ("Pulsera Watch Active", "Wearables", "Smartwatch", 1_830_000, 2_499_000, 0.4, 3),
    ("Pulsera Watch Ultra", "Wearables", "Smartwatch", 3_720_000, 4_899_000, 0.5, 1),
    ("Pulsera Kids Watch", "Wearables", "Smartwatch", 468_000, 649_000, 0.3, 2),
    ("Arkadion Console X", "Gaming", "Console", 6_290_000, 6_899_000, 4.5, 2.5),
    ("Arkadion Handheld", "Gaming", "Console", 3_760_000, 4_199_000, 1.2, 2.5),
    ("Arkadion Wireless Controller", "Gaming", "Controller", 487_000, 699_000, 0.5, 6),
    ("Arkadion Mechanical Keyboard", "Gaming", "Peripheral", 520_000, 749_000, 1.2, 6),
    ("Arkadion RGB Mouse", "Gaming", "Peripheral", 208_000, 319_000, 0.3, 8),
    ("Arkadion Gaming Headset", "Gaming", "Peripheral", 455_000, 649_000, 0.7, 5),
    ("Arkadion Gaming Chair", "Gaming", "Furniture", 1_480_000, 1_949_000, 20.0, 1.2),
    ("Domora Smart Bulb", "Smart Home", "Lighting", 71_000, 109_000, 0.3, 8),
    ("Domora Smart Plug", "Smart Home", "Power", 98_000, 149_000, 0.3, 6),
    ("Domora Security Camera", "Smart Home", "Security", 318_000, 449_000, 0.6, 7),
    ("Domora Video Doorbell", "Smart Home", "Security", 742_000, 999_000, 0.7, 2),
    ("Domora Air Purifier", "Smart Home", "Appliance", 1_290_000, 1_599_000, 7.0, 3),
    ("Domora Robot Vacuum", "Smart Home", "Appliance", 2_890_000, 3_499_000, 6.0, 2),
    ("Domora Mesh Wi-Fi Kit", "Smart Home", "Networking", 1_020_000, 1_349_000, 1.6, 3),
    ("Voltiq 20W Charger", "Accessories", "Charging", 72_000, 129_000, 0.2, 10),
    ("Voltiq 65W GaN Charger", "Accessories", "Charging", 204_000, 349_000, 0.3, 6),
    ("Voltiq Power Bank 10K", "Accessories", "Charging", 149_000, 249_000, 0.4, 9),
    ("Voltiq Power Bank 20K", "Accessories", "Charging", 257_000, 409_000, 0.6, 6),
    ("Voltiq USB-C Cable", "Accessories", "Cable", 28_000, 59_000, 0.1, 12),
    ("Voltiq USB-C Hub 7-in-1", "Accessories", "Adapter", 226_000, 379_000, 0.3, 5),
    ("Shieldon Phone Case", "Accessories", "Protection", 42_000, 99_000, 0.1, 11),
    ("Shieldon Screen Protector", "Accessories", "Protection", 21_000, 59_000, 0.1, 11),
    ("Shieldon Laptop Sleeve", "Accessories", "Protection", 98_000, 189_000, 0.4, 5),
    ("Corvane Wireless Mouse", "Accessories", "Peripheral", 92_000, 159_000, 0.2, 9),
    ("Corvane Wireless Keyboard", "Accessories", "Peripheral", 189_000, 299_000, 0.8, 6),
    ("Datavo Portable SSD 1TB", "Accessories", "Storage", 912_000, 1_199_000, 0.2, 5),
    ("Datavo USB Drive 128GB", "Accessories", "Storage", 104_000, 169_000, 0.1, 7),
]
CATEGORIES = ["Smartphones & Tablets", "Laptops & Computers", "Audio", "Wearables",
              "Gaming", "Smart Home", "Accessories"]

# Share of orders whose main item comes from each category (order of CATEGORIES)
CATEGORY_MIX = {
    "Consumer": [0.27, 0.10, 0.17, 0.12, 0.12, 0.10, 0.12],
    "Small Business": [0.17, 0.33, 0.07, 0.03, 0.04, 0.14, 0.22],
    "Corporate": [0.16, 0.46, 0.06, 0.02, 0.01, 0.10, 0.19],
}
ADDON_MIX = [0.03, 0.03, 0.15, 0.07, 0.12, 0.12, 0.48]

# Monthly demand index by category (January..December)
CATEGORY_SEASON = {
    "Smartphones & Tablets": [.92, .90, 1.30, .95, .92, .95, .95, .95, 1.05, 1.05, 1.15, 1.10],
    "Laptops & Computers": [1.0, .95, .85, .90, .95, 1.10, 1.35, 1.25, 1.00, .95, 1.00, .95],
    "Audio": [.95, .95, 1.05, .95, .95, .95, .95, .95, 1.0, 1.05, 1.15, 1.20],
    "Wearables": [1.15, 1.0, 1.05, .95, .95, .95, .90, .95, 1.0, 1.0, 1.10, 1.10],
    "Gaming": [.90, .85, .85, .90, .95, 1.20, 1.10, .90, .95, 1.0, 1.25, 1.40],
    "Smart Home": [.95, .95, 1.10, 1.0, .95, .95, .95, 1.0, 1.0, 1.0, 1.05, 1.10],
    "Accessories": [1.0] * 12,
}

MONTH_INDEX = [.86, .84, 1.12, .84, .91, .97, 1.03, 1.01, 1.04, 1.07, 1.24, 1.30]
WEEKDAY_INDEX = [1.00, .97, .96, .98, 1.02, 1.08, 1.06]  # Monday..Sunday

# Online sale events common in Indonesian e-commerce: date -> demand multiplier
CAMPAIGNS = {
    "2025-03-03": 1.8, "2025-04-04": 1.4, "2025-05-05": 1.5, "2025-06-06": 1.6,
    "2025-07-07": 1.7, "2025-08-08": 1.7, "2025-08-17": 1.6, "2025-09-09": 2.1,
    "2025-10-10": 2.3, "2025-11-11": 3.4, "2025-11-12": 1.6, "2025-12-11": 1.7,
    "2025-12-12": 3.6,
}

REGION_SHARE = {"Java": .57, "Sumatra": .17, "Kalimantan": .08, "Sulawesi": .08,
                "Bali & Nusa Tenggara": .06, "Maluku & Papua": .04}
SHIP_BASE = {"Java": 9_000, "Sumatra": 16_000, "Kalimantan": 21_000, "Sulawesi": 23_000,
             "Bali & Nusa Tenggara": 17_000, "Maluku & Papua": 38_000}
SHIP_PER_KG = {"Java": 6_000, "Sumatra": 13_000, "Kalimantan": 18_000, "Sulawesi": 19_000,
               "Bali & Nusa Tenggara": 14_000, "Maluku & Papua": 42_000}

MALE = ["Adi", "Agus", "Andi", "Arif", "Bagas", "Bayu", "Budi", "Dedi", "Dimas", "Eko", "Fajar",
        "Galih", "Hendra", "Ilham", "Joko", "Kevin", "Lukman", "Made", "Nanda", "Reza", "Rizky",
        "Satria", "Teguh", "Wahyu", "Yusuf"]
FEMALE = ["Ayu", "Bella", "Citra", "Dewi", "Dian", "Eka", "Fitri", "Gita", "Hana", "Indah", "Intan",
          "Kartika", "Lestari", "Maya", "Mega", "Nadia", "Nurul", "Putri", "Rani", "Ratna", "Sari",
          "Siti", "Tiara", "Wulan", "Yuni"]
LAST = ["Anggraini", "Firmansyah", "Gunawan", "Hakim", "Halim", "Harahap", "Hartono", "Hidayat",
        "Irawan", "Kurniawan", "Kusuma", "Lubis", "Maulana", "Nasution", "Nugroho", "Permana",
        "Pratama", "Purnomo", "Rahman", "Ramadhan", "Santoso", "Saputra", "Setiawan", "Simanjuntak",
        "Siregar", "Suryadi", "Susanto", "Utama", "Wibowo", "Wijaya"]


def _norm(weights):
    weights = np.asarray(weights, dtype=float)
    return weights / weights.sum()


# --------------------------------------------------------------------------
# Step 1: consistent tables
# --------------------------------------------------------------------------
def build_products():
    df = pd.DataFrame(PRODUCTS, columns=["product_name", "category", "subcategory", "unit_cost",
                                         "selling_price", "weight_kg", "popularity"])
    df.insert(0, "product_id", [f"PRD-{i:03d}" for i in range(1, len(df) + 1)])
    return df


def build_customers(rng):
    n = cfg.N_CUSTOMERS
    segment = rng.choice(cfg.SEGMENTS, n, p=[.80, .14, .06])
    region = rng.choice(list(REGION_SHARE), n, p=list(REGION_SHARE.values()))
    # The first city in each list is the largest market
    city = np.empty(n, dtype=object)
    for name, cities in cfg.REGION_CITIES.items():
        mask = region == name
        city[mask] = rng.choice(cities, mask.sum(), p=_norm(1 / np.arange(1, len(cities) + 1) ** .7))

    gender = rng.choice(["Male", "Female"], n, p=[.54, .46])
    first = np.where(gender == "Male", rng.choice(MALE, n), rng.choice(FEMALE, n))
    names = [f"{f} {l}" for f, l in zip(first, rng.choice(LAST, n))]
    consumer_age = rng.choice(cfg.AGE_GROUPS, n, p=[.24, .37, .22, .11, .06])
    business_age = rng.choice(cfg.AGE_GROUPS, n, p=[.05, .33, .35, .20, .07])
    age = np.where(segment == "Consumer", consumer_age, business_age)

    # 62% registered in 2023-2024, 38% joined during 2025
    before = rng.random(n) < .62
    old_day = rng.integers(0, 731, n)
    new_day = 731 + np.floor(365 * rng.beta(1.15, 1.0, n)).astype(int).clip(0, 364)
    registered = pd.Timestamp("2023-01-01") + pd.to_timedelta(np.where(before, old_day, new_day), unit="D")

    df = pd.DataFrame({"customer_name": names, "gender": gender, "age_group": age,
                       "customer_segment": segment, "city": city, "region": region,
                       "registration_date": registered})
    df = df.sort_values("registration_date", kind="stable").reset_index(drop=True)
    df.insert(0, "customer_id", [f"CUST-{i:05d}" for i in range(1, n + 1)])
    return df


def _order_dates(rng):
    days = pd.date_range(cfg.START_DATE, cfg.END_DATE)
    weight = np.array(MONTH_INDEX)[days.month - 1] / days.days_in_month
    weight = weight * np.array(WEEKDAY_INDEX)[days.dayofweek]
    weight = weight * np.where((days.day >= 25) | (days.day <= 2), 1.12, 1.0)  # payday period
    # Holiday-bonus shopping before Eid al-Fitr, then a slowdown during the holiday
    weight = weight * np.where((days >= "2025-03-14") & (days <= "2025-03-26"), 1.35, 1.0)
    weight = weight * np.where((days >= "2025-03-29") & (days <= "2025-04-06"), .60, 1.0)
    for date, multiplier in CAMPAIGNS.items():
        weight = weight * np.where(days == date, multiplier, 1.0)
    return days[np.sort(rng.choice(len(days), cfg.N_ORDERS, p=_norm(weight)))]


def _assign_customers(rng, dates, customers):
    """Pick a buyer for each order among customers who are registered and still active."""
    n = len(customers)
    propensity = rng.gamma(1.3, 1.0, n) + .05
    propensity *= customers["customer_segment"].map(
        {"Consumer": 1.0, "Small Business": 1.35, "Corporate": 1.6}).to_numpy()
    registered = customers["registration_date"].to_numpy()
    lifetime = rng.exponential(1_500, n) + 30
    picks = np.empty(len(dates), dtype=int)
    for day in dates.unique():
        age = (np.datetime64(day) - registered) / np.timedelta64(1, "D")
        weight = propensity * (age >= 0) * (age <= lifetime)
        weight = weight * np.where(age <= 30, 3.0, 1.0)  # new accounts buy soon after joining
        mask = dates == day
        picks[mask] = rng.choice(n, mask.sum(), p=_norm(weight))
    return picks


def _build_items(rng, dates, segment, products):
    """Create order lines: one main item plus optional add-ons, without repeated products."""
    by_category = {}
    for i, name in enumerate(CATEGORIES):
        idx = np.flatnonzero(products["category"] == name)
        by_category[i] = (idx, _norm(products["popularity"].to_numpy()[idx]))
    season = np.array([CATEGORY_SEASON[c] for c in CATEGORIES])
    price = products["selling_price"].to_numpy()
    extra_probability = {"Consumer": [.63, .26, .09, .02], "Small Business": [.45, .32, .16, .07],
                         "Corporate": [.38, .33, .19, .10]}
    lines = []
    for order, (month, seg) in enumerate(zip(dates.month, segment)):
        chosen = []
        for position in range(1 + rng.choice(4, p=extra_probability[seg])):
            mix = CATEGORY_MIX[seg] if position == 0 else ADDON_MIX
            cat = rng.choice(len(CATEGORIES), p=_norm(np.array(mix) * season[:, month - 1]))
            idx, popularity = by_category[cat]
            product = rng.choice(idx, p=popularity)
            if product in chosen:
                continue
            chosen.append(product)
            cheap = price[product] < 500_000
            if seg == "Consumer":
                quantity = 1 + (rng.random() < (.22 if cheap else .03)) + (rng.random() < (.06 if cheap else 0))
            elif seg == "Small Business":
                quantity = 1 + rng.poisson(1.6 if cheap else .55)
            else:
                quantity = 1 + rng.poisson(5.0 if cheap else 1.7)
            lines.append((order, product, int(quantity)))
    return pd.DataFrame(lines, columns=["order", "product", "quantity"])


def build_clean_tables(seed=cfg.RANDOM_SEED):
    """Return the four consistent tables, before any quality issue is added."""
    rng = np.random.default_rng(seed)
    products = build_products()
    customers = build_customers(rng)
    dates = _order_dates(rng)
    buyer = _assign_customers(rng, dates, customers)
    segment = customers["customer_segment"].to_numpy()[buyer]
    items = _build_items(rng, dates, segment, products)
    n = len(dates)

    # Price and cost at the time of sale. Supplier costs rise slowly during the year and
    # list prices follow later. PRODUCTS stores the current (Q4) values.
    quarter = dates.quarter.to_numpy()[items["order"]] - 1
    list_price = products["selling_price"].to_numpy()[items["product"]]
    list_cost = products["unit_cost"].to_numpy()[items["product"]]
    price_index = np.array([.985, .985, .990, 1.0])[quarter]
    cost_index = np.array([.970, .982, .995, 1.0])[quarter]
    items["unit_price"] = (np.round(list_price * price_index / 1000) * 1000).astype(int)
    items["unit_cost"] = (np.round(list_cost * cost_index / 1000) * 1000).astype(int)
    items["gross"] = items["quantity"] * items["unit_price"]
    items["weight"] = items["quantity"] * products["weight_kg"].to_numpy()[items["product"]]
    gross = items.groupby("order")["gross"].sum().to_numpy()
    weight = items.groupby("order")["weight"].sum().to_numpy()
    main_category = products["category"].to_numpy()[items.groupby("order")["product"].first()]

    # Delivery: about 4% of orders go to a region other than the customer's own
    region = customers["region"].to_numpy()[buyer].copy()
    elsewhere = rng.random(n) < .04
    region[elsewhere] = rng.choice(cfg.REGIONS, elsewhere.sum(), p=list(REGION_SHARE.values()))

    business = segment != "Consumer"
    payment = np.where(
        business,
        rng.choice(cfg.PAYMENT_METHODS, n, p=[.62, .06, .06, .20, .05, .01]),
        rng.choice(cfg.PAYMENT_METHODS, n, p=[.20, .29, .17, .11, .13, .10]))

    # Discounts: capped vouchers for consumers, negotiated volume discounts for businesses
    day_text = dates.strftime("%Y-%m-%d")
    campaign = np.isin(day_text, list(CAMPAIGNS))
    has_voucher = rng.random(n) < np.where(campaign, .78, np.where(dates.month.isin([3, 11, 12]), .42, .30))
    rate = np.where(campaign, rng.choice([.08, .10, .15, .20], n), rng.choice([.05, .08, .10], n))
    voucher = np.minimum(gross * rate, np.where(campaign, 400_000, 200_000)) * has_voucher
    has_deal = rng.random(n) < np.where(segment == "Corporate", .60, .35)
    deal = gross * rng.uniform(.02, .06, n) * has_deal
    discount = (np.floor(np.where(business, deal, voucher) / 500) * 500).astype(int)

    cancel_p = pd.Series(payment).map({"Bank Transfer": .075, "E-Wallet": .045, "QRIS": .045,
                                       "Credit Card": .04, "PayLater": .07, "Cash on Delivery": .16}).to_numpy()
    return_p = pd.Series(main_category).map({"Smartphones & Tablets": .045, "Laptops & Computers": .04,
                                             "Audio": .06, "Wearables": .085, "Gaming": .045,
                                             "Smart Home": .055, "Accessories": .03}).to_numpy()
    draw = rng.random(n)
    status = np.where(draw < cancel_p, "Cancelled", np.where(draw < cancel_p + return_p, "Returned", "Completed"))

    base = pd.Series(region).map(SHIP_BASE).to_numpy()
    per_kg = pd.Series(region).map(SHIP_PER_KG).to_numpy()
    shipping = (base + per_kg * np.ceil(weight)) * rng.uniform(.93, 1.07, n)
    shipping = np.where(status == "Cancelled", 0, np.round(shipping / 500) * 500).astype(int)

    order_ids = np.array([f"ORD-2025-{i:05d}" for i in range(1, n + 1)])
    orders = pd.DataFrame({
        "order_id": order_ids, "customer_id": customers["customer_id"].to_numpy()[buyer],
        "order_date": dates, "order_status": status, "payment_method": payment,
        "shipping_region": region, "shipping_cost": shipping, "discount_amount": discount})
    order_items = pd.DataFrame({
        "order_item_id": [f"ITM-{i:06d}" for i in range(1, len(items) + 1)],
        "order_id": order_ids[items["order"]],
        "product_id": products["product_id"].to_numpy()[items["product"]],
        "quantity": items["quantity"], "unit_price": items["unit_price"], "unit_cost": items["unit_cost"]})
    return {"customers": customers, "products": products.drop(columns=["weight_kg", "popularity"]),
            "orders": orders, "order_items": order_items}


# --------------------------------------------------------------------------
# Step 2: documented quality issues
# --------------------------------------------------------------------------
def inject_quality_issues(tables, seed=cfg.RANDOM_SEED + 1):
    """Return raw-style copies of the tables with known defects, plus a log of each defect."""
    rng = np.random.default_rng(seed)
    customers, products, orders, items = (tables[t].copy() for t in cfg.TABLES)
    log = []

    def pick(frame, size, mask=None):
        pool = frame.index if mask is None else frame.index[mask]
        return rng.choice(pool.to_numpy(), size, replace=False)

    def note(table, column, issue, rows):
        log.append({"table": table, "column": column, "issue": issue, "rows": rows})

    # Customers
    customers["registration_date"] = customers["registration_date"].dt.strftime("%Y-%m-%d")
    customers.loc[pick(customers, 140), "gender"] = None
    note("customers", "gender", "missing", 140)
    customers.loc[pick(customers, 210), "age_group"] = None
    note("customers", "age_group", "missing", 210)
    rows = pick(customers, 180)
    customers.loc[rows[:90], "city"] = customers.loc[rows[:90], "city"].str.upper()
    customers.loc[rows[90:], "city"] = customers.loc[rows[90:], "city"] + " "
    note("customers", "city", "inconsistent text", 180)

    # Orders
    rows = pick(orders, 600)
    text_date = orders["order_date"].dt.strftime("%Y-%m-%d")
    text_date.loc[rows] = orders.loc[rows, "order_date"].dt.strftime("%d/%m/%Y")
    orders["order_date"] = text_date
    note("orders", "order_date", "DD/MM/YYYY format", 600)
    rows = pick(orders, 450)
    orders.loc[rows[:225], "payment_method"] = orders.loc[rows[:225], "payment_method"].str.lower()
    orders.loc[rows[225:], "payment_method"] = " " + orders.loc[rows[225:], "payment_method"]
    note("orders", "payment_method", "inconsistent text", 450)
    orders.loc[pick(orders, 120), "shipping_region"] = None
    note("orders", "shipping_region", "missing", 120)
    orders["shipping_cost"] = orders["shipping_cost"].astype("Int64")
    orders.loc[pick(orders, 100, orders["order_status"] != "Cancelled"), "shipping_cost"] = pd.NA
    note("orders", "shipping_cost", "missing", 100)
    orders["discount_amount"] = orders["discount_amount"].astype("Int64")
    orders.loc[pick(orders, 900, orders["discount_amount"] == 0), "discount_amount"] = pd.NA
    note("orders", "discount_amount", "blank instead of 0", 900)
    orders = pd.concat([orders, orders.loc[pick(orders, 75)]]).sort_index(kind="stable")
    note("orders", "all", "exact duplicate row", 75)

    # Order items
    rows = pick(items, 40)
    items.loc[rows, "unit_price"] = items.loc[rows, "unit_price"] * 10
    note("order_items", "unit_price", "extra zero (10x price)", 40)
    items = pd.concat([items, items.loc[pick(items, 110)]]).sort_index(kind="stable")
    note("order_items", "all", "exact duplicate row", 110)

    raw = {"customers": customers, "products": products, "orders": orders, "order_items": items}
    return {k: v.reset_index(drop=True) for k, v in raw.items()}, pd.DataFrame(log)


def main():
    raw, log = inject_quality_issues(build_clean_tables())
    for folder in (cfg.RAW_DIR, cfg.REPORTS_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    for name, frame in raw.items():
        frame.to_csv(cfg.RAW_DIR / f"{name}.csv", index=False, encoding="utf-8", lineterminator="\n")
        print(f"{name:<12} {len(frame):>7,} rows")
    log.to_csv(cfg.REPORTS_DIR / "injected_issues_log.csv", index=False, lineterminator="\n")
    print(f"Raw files saved to {cfg.RAW_DIR}")


if __name__ == "__main__":
    main()
