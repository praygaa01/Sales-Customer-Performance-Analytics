"""Project-wide paths and constants. Every other script imports from here."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
POWERBI_DATA_DIR = ROOT / "data" / "powerbi"
REPORTS_DIR = ROOT / "data" / "reports"
TABLES_DIR = ROOT / "reports" / "tables"
FIGURES_DIR = ROOT / "reports" / "figures"

RANDOM_SEED = 2025
START_DATE = "2025-01-01"
END_DATE = "2025-12-31"
N_ORDERS = 25_000
N_CUSTOMERS = 15_000
CURRENCY = "IDR"

TABLES = ["customers", "products", "orders", "order_items"]
PRIMARY_KEYS = {
    "customers": "customer_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "order_item_id",
}

ORDER_STATUSES = ["Completed", "Cancelled", "Returned"]
SEGMENTS = ["Consumer", "Small Business", "Corporate"]
PAYMENT_METHODS = [
    "Bank Transfer", "E-Wallet", "QRIS", "Credit Card", "PayLater", "Cash on Delivery",
]
AGE_GROUPS = ["18-24", "25-34", "35-44", "45-54", "55+"]

REGION_CITIES = {
    "Java": ["Jakarta", "Surabaya", "Bandung", "Semarang", "Yogyakarta", "Malang", "Bekasi", "Tangerang"],
    "Sumatra": ["Medan", "Palembang", "Pekanbaru", "Padang", "Bandar Lampung"],
    "Kalimantan": ["Balikpapan", "Samarinda", "Banjarmasin", "Pontianak"],
    "Sulawesi": ["Makassar", "Manado", "Palu", "Kendari"],
    "Bali & Nusa Tenggara": ["Denpasar", "Mataram", "Kupang"],
    "Maluku & Papua": ["Ambon", "Jayapura", "Sorong"],
}
REGIONS = list(REGION_CITIES)
