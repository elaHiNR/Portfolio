"""
Cloud Lakehouse & Retail Analytics - Medallion ELT Pipeline (Bronze -> Silver -> Gold)
Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

from datetime import datetime, timezone
from pathlib import Path
import pandas as pd


class RetailLakehouseELT:
    """Implements Bronze -> Silver -> Gold ELT transformations for omnichannel retail data."""

    def __init__(self, base_path: str = "."):
        self.base_path = Path(base_path)
        self.raw_dir = self.base_path / "data" / "sample"

    def ingest_bronze(self) -> dict[str, pd.DataFrame]:
        """Step 1 (Bronze): Ingest raw POS, E-Commerce, and Product Master feeds with audit metadata."""
        ingestion_ts = datetime.now(timezone.utc).isoformat()

        pos_df = pd.read_csv(self.raw_dir / "pos_transactions_sample.csv")
        ecom_df = pd.read_csv(self.raw_dir / "ecom_orders_sample.csv")
        prod_df = pd.read_csv(self.raw_dir / "product_master_sample.csv")

        for name, df in [("pos", pos_df), ("ecom", ecom_df), ("prod", prod_df)]:
            df["_ingested_at_utc"] = ingestion_ts
            df["_source_system"] = name

        return {"bronze_pos": pos_df, "bronze_ecom": ecom_df, "bronze_products": prod_df}

    def transform_silver(self, bronze: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
        """Step 2 (Silver): Cleanse, deduplicate, and conform omnichannel sales and product master data."""
        pos = bronze["bronze_pos"].copy()
        ecom = bronze["bronze_ecom"].copy()
        products = bronze["bronze_products"].drop_duplicates(subset=["sku_id"]).copy()

        # Standardize POS schema
        pos_clean = pd.DataFrame({
            "transaction_id": pos["receipt_id"].astype(str),
            "channel_id": "POS",
            "store_or_region": pos["store_id"].astype(str),
            "order_timestamp": pd.to_datetime(pos["tx_timestamp"], utc=True),
            "sku_id": pos["sku_id"].astype(str),
            "quantity": pos["qty"].astype(int),
            "unit_price_eur": pos["unit_price"].astype(float),
            "discount_eur": pos["discount"].fillna(0.0).astype(float),
        })

        # Standardize E-Commerce schema
        ecom_clean = pd.DataFrame({
            "transaction_id": ecom["order_id"].astype(str),
            "channel_id": "ECOM",
            "store_or_region": ecom["shipping_region"].astype(str),
            "order_timestamp": pd.to_datetime(ecom["order_created_at"], utc=True),
            "sku_id": ecom["sku_id"].astype(str),
            "quantity": ecom["quantity"].astype(int),
            "unit_price_eur": ecom["gross_unit_price"].astype(float),
            "discount_eur": ecom["promo_discount"].fillna(0.0).astype(float),
        })

        silver_sales = (
            pd.concat([pos_clean, ecom_clean], ignore_index=True)
            .drop_duplicates(subset=["transaction_id", "sku_id"])
        )
        silver_sales["net_revenue_eur"] = (
            silver_sales["quantity"] * silver_sales["unit_price_eur"] - silver_sales["discount_eur"]
        ).round(2)

        return {"silver_sales": silver_sales, "silver_products": products}

    def build_gold_star_schema(self, silver: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
        """Step 3 (Gold): Build Star Schema dimensions, fact table, and Demand Forecasting aggregate."""
        sales = silver["silver_sales"].copy()
        products = silver["silver_products"].copy()

        # Dimension: dim_product
        dim_product = products[["sku_id", "product_name", "category", "brand", "unit_cost_eur"]].copy()

        # Dimension: dim_date
        sales["date_key"] = sales["order_timestamp"].dt.strftime("%Y%m%d").astype(int)
        dim_date = (
            sales[["date_key", "order_timestamp"]]
            .drop_duplicates(subset=["date_key"])
            .assign(
                calendar_date=lambda d: d["order_timestamp"].dt.date,
                year=lambda d: d["order_timestamp"].dt.year,
                month=lambda d: d["order_timestamp"].dt.month,
                day_of_week=lambda d: d["order_timestamp"].dt.day_name(),
            )[["date_key", "calendar_date", "year", "month", "day_of_week"]]
        )

        # Fact: fact_omnichannel_sales
        fact_sales = sales.merge(dim_product[["sku_id", "unit_cost_eur"]], on="sku_id", how="left")
        fact_sales["gross_margin_eur"] = (
            fact_sales["net_revenue_eur"] - (fact_sales["quantity"] * fact_sales["unit_cost_eur"])
        ).round(2)

        fact_omnichannel_sales = fact_sales[[
            "transaction_id", "date_key", "channel_id", "store_or_region",
            "sku_id", "quantity", "net_revenue_eur", "gross_margin_eur"
        ]]

        # Gold Data Product: Daily Demand Forecasting Feature Table
        gold_demand_forecast_features = (
            fact_omnichannel_sales
            .groupby(["date_key", "channel_id", "sku_id"], as_index=False)
            .agg(
                daily_units_sold=("quantity", "sum"),
                daily_net_revenue_eur=("net_revenue_eur", "sum"),
                daily_gross_margin_eur=("gross_margin_eur", "sum"),
            )
        )

        return {
            "dim_product": dim_product,
            "dim_date": dim_date,
            "fact_omnichannel_sales": fact_omnichannel_sales,
            "gold_demand_forecast_features": gold_demand_forecast_features,
        }


if __name__ == "__main__":
    elt = RetailLakehouseELT()
    bronze_tables = elt.ingest_bronze()
    silver_tables = elt.transform_silver(bronze_tables)
    gold_tables = elt.build_gold_star_schema(silver_tables)
    for table_name, df in gold_tables.items():
        print(f"=== {table_name} ({len(df)} rows) ===")
        print(df.head(), "
")
