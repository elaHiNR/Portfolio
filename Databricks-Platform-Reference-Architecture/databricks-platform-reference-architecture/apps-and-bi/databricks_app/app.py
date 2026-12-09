"""Databricks App: Self-Service Data Product, Semantic Glossary & Quality Explorer.

Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
"""

from pathlib import Path
import pandas as pd
import streamlit as st
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = REPO_ROOT / "semantics-and-contracts" / "data_contract.yaml"
SEMANTIC_PATH = REPO_ROOT / "semantics-and-contracts" / "semantic_model.yaml"

st.set_page_config(page_title="Databricks Data Product Explorer", layout="wide")

st.title("Databricks Data Product & Semantic Explorer")
st.caption(
    "Reference Platform App | Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)"
)

contract = yaml.safe_load(CONTRACT_PATH.read_text(encoding="utf-8"))
semantic = yaml.safe_load(SEMANTIC_PATH.read_text(encoding="utf-8"))["semanticModel"]

col1, col2, col3 = st.columns(3)
col1.metric("Data Product", contract["info"]["title"])
col2.metric("Contract Version", contract["info"]["version"])
col3.metric("Freshness SLA", contract["servicelevels"]["freshness"]["threshold"])

st.subheader("1. Curated Gold Data Preview (Sample)")
sample_data = pd.DataFrame(
    [
        {"sector": "Energy", "esg_rating": "AA", "counterparty_count": 14, "facility_count": 29, "total_exposure_eur": 48500000.0, "avg_probability_of_default": 0.0115},
        {"sector": "Mobility", "esg_rating": "A", "counterparty_count": 22, "facility_count": 41, "total_exposure_eur": 73200000.0, "avg_probability_of_default": 0.0162},
        {"sector": "Manufacturing", "esg_rating": "BBB", "counterparty_count": 18, "facility_count": 35, "total_exposure_eur": 54900000.0, "avg_probability_of_default": 0.0238},
    ]
)

selected_sector = st.multiselect(
    "Filter by Industry Sector",
    options=sample_data["sector"].unique().tolist(),
    default=sample_data["sector"].unique().tolist(),
)
st.dataframe(sample_data[sample_data["sector"].isin(selected_sector)], use_container_width=True)

st.subheader("2. Semantic Definitions & Ontology Mapping")
tab_dims, tab_measures, tab_contract = st.tabs(["Dimensions", "Measures", "Data Contract Fields"])

with tab_dims:
    st.table(pd.DataFrame(semantic["dimensions"]))

with tab_measures:
    st.table(pd.DataFrame(semantic["measures"]))

with tab_contract:
    fields = contract["models"]["gold_portfolio_esg_summary"]["fields"]
    rows = [{"field": k, **v} for k, v in fields.items()]
    st.table(pd.DataFrame(rows))
