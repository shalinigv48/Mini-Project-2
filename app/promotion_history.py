"""Promotion + sales history view.

New data-layer module. Reads the UAT-locked ingestion contract; does not modify
data_ingestion.py. Raw rows use the ingestion schema (sku, store_id, date,
units_sold, promo_flag).
"""
from app.data_ingestion import ingest_batch
from app.shared_utils import date_range

STORE_CLUSTERS = {
    "CL-NORTH": ["S001", "S002", "S003"],
    "CL-SOUTH": ["S010", "S011"],
    "CL-EAST": ["S020"],
}

# Known-answer windows used by tests and the Day 5 demo.
PROMO_START = "2026-03-02"
PROMO_END = "2026-03-08"


def _add(rows, sku, store_ids, start, end, units_sold, promo_flag=False):
    for store_id in store_ids:
        for day in date_range(start, end):
            rows.append(
                {
                    "sku": sku,
                    "store_id": store_id,
                    "date": day,
                    "units_sold": units_sold,
                    "promo_flag": promo_flag,
                }
            )


def _build_raw_catalog():
    rows = []
    north = STORE_CLUSTERS["CL-NORTH"]
    south = STORE_CLUSTERS["CL-SOUTH"]
    # SKU-MILK: true incremental lift (adjacent days stay on baseline).
    _add(rows, "SKU-MILK", north, "2026-02-01", "2026-03-01", 10, False)
    _add(rows, "SKU-MILK", north, PROMO_START, PROMO_END, 20, True)
    _add(rows, "SKU-MILK", north, "2026-03-09", "2026-03-22", 10, False)
    # SKU-CHIPS: pantry-loading (post-promo trough).
    _add(rows, "SKU-CHIPS", south, "2026-02-01", "2026-03-01", 10, False)
    _add(rows, "SKU-CHIPS", south, PROMO_START, PROMO_END, 25, True)
    _add(rows, "SKU-CHIPS", south, "2026-03-09", "2026-03-22", 4, False)
    return rows


_RAW_CATALOG = _build_raw_catalog()


def store_ids_for_cluster(store_cluster: str):
    """Return store ids for a cluster, or None if the cluster is unknown."""
    return STORE_CLUSTERS.get(store_cluster)


def query_promotion_sales(sku: str, store_cluster: str) -> list | None:
    """Normalized sales+promo rows for one SKU in one store cluster.

    Uses data_ingestion.ingest_batch so SKU casing and field names match the
    locked dashboard pipeline. Returns [] when the cluster exists but the SKU
    has no history (e.g. SKU-SOAP / CL-EAST).
    """
    stores = store_ids_for_cluster(store_cluster)
    if stores is None:
        return None
    wanted = sku.strip().upper()
    records = ingest_batch(_RAW_CATALOG)
    return [row for row in records if row["sku"] == wanted and row["store_id"] in stores]
