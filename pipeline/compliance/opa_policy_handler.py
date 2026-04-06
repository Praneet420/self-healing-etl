# """
# opa_policy_handler.py
# Compliance enforcement module using OPA (Open Policy Agent) and Vault policies.

# Applies:
# - Field-level masking (GDPR, HIPAA)
# - Role-based access
# - Vault-secured secrets
# - In-pipeline compliance tagging

# Author: Praneet Patnaik
# SRH Hochschule Heidelberg
# """

# import json
# import logging
# import pandas as pd
# import requests
# import os
# from typing import List

# logger = logging.getLogger("Compliance")
# logging.basicConfig(level=logging.INFO)

# # Simulated OPA endpoint
# OPA_URL = "http://localhost:8181/v1/data/compliance/rules"
# VAULT_SIMULATED_SECRET_PATH = "config/.vault/gdpr_fields.json"

# def load_vault_pii_fields() -> List[str]:
#     """
#     Loads list of sensitive fields from simulated Vault file.
#     """
#     if not os.path.exists(VAULT_SIMULATED_SECRET_PATH):
#         logger.warning("Vault PII field config not found, defaulting to empty.")
#         return []

#     with open(VAULT_SIMULATED_SECRET_PATH, "r") as f:
#         pii_fields = json.load(f)
#     return pii_fields.get("fields", [])

# def mask_sensitive_data(df: pd.DataFrame, pii_fields: List[str]) -> pd.DataFrame:
#     """
#     Replaces sensitive PII values with SHA-hashed or masked values.
#     """
#     for col in pii_fields:
#         if col in df.columns:
#             df[col] = df[col].apply(lambda x: "*****" if isinstance(x, str) else None)
#             logger.info(f"🔒 Masked field: {col}")
#     return df

# def evaluate_opa_policy(data_row: dict) -> bool:
#     """
#     Sends a single row to OPA for compliance evaluation.
#     """
#     try:
#         response = requests.post(OPA_URL, json={"input": data_row})
#         if response.status_code == 200:
#             decision = response.json().get("result", {}).get("allow", False)
#             return decision
#         else:
#             logger.error(f"OPA error: {response.status_code}")
#             return False
#     except Exception as e:
#         logger.error(f"OPA evaluation failed: {str(e)}")
#         return False

# def enforce_compliance(input_csv="data/raw/sample_tabular.csv") -> bool:
#     """
#     Full compliance pipeline: load → evaluate → mask → enforce
#     """
#     try:
#         logger.info("🔐 Enforcing compliance policies...")

#         df = pd.read_csv(input_csv)
#         pii_fields = load_vault_pii_fields()

#         logger.info(f"Evaluating {len(df)} records for compliance...")
#         violations = 0
#         for i, row in df.iterrows():
#             if not evaluate_opa_policy(row.to_dict()):
#                 violations += 1

#         logger.info(f"🚫 Non-compliant records detected: {violations}")

#         if violations > 0:
#             df = mask_sensitive_data(df, pii_fields)
#             df.to_csv("data/processed/compliant_output.csv", index=False)
#             logger.info("✅ Masked and saved compliant dataset.")

#         return violations == 0

#     except Exception as e:
#         logger.error(f"❌ Compliance enforcement failed: {str(e)}")
#         return False






"""
opa_policy_handler.py
Compliance enforcement module using OPA (Open Policy Agent) and Vault.

Applies:
- Field-level masking (GDPR, HIPAA)
- Role-based access
- Vault-secured secrets

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import List

import pandas as pd
import requests

logger = logging.getLogger("Compliance")
logging.basicConfig(level=logging.INFO)

OPA_URL = "http://localhost:8181/v1/data/compliance/rules"
VAULT_FILE = Path("config/.vault/gdpr_fields.json")


# ────────────────────────────────────────────────────────────────
def load_vault_pii_fields() -> List[str]:
    """Return list of sensitive fields ('*****' masking)."""
    if not VAULT_FILE.exists():
        logger.warning("Vault PII field list not found – default empty list.")
        return []
    return json.loads(VAULT_FILE.read_text(encoding="utf8")).get("fields", [])


def mask_sensitive_data(df: pd.DataFrame, pii_cols: List[str]) -> pd.DataFrame:
    for col in pii_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).map(lambda _: "*****")
            logger.info("🔒 Masked column: %s", col)
    return df


def evaluate_opa_policy(row: dict) -> bool:
    """Ask OPA; on network error → treat as NOT allowed."""
    try:
        resp = requests.post(OPA_URL, json={"input": row}, timeout=2.0)
        resp.raise_for_status()
        return resp.json().get("result", {}).get("allow", False)
    except Exception as err:  # noqa: BLE001
        logger.error("OPA unreachable – soft-fail (%s)", err)
        return False


def enforce_compliance(csv_in: str = "data/raw/sample_tabular.csv") -> bool:
    """Load → check every row → mask if needed → save."""
    try:
        logger.info("🔐 Enforcing compliance …")
        df = pd.read_csv(csv_in)
        pii_cols = load_vault_pii_fields()

        viol = sum(not evaluate_opa_policy(r) for _, r in df.iterrows())
        logger.info("🚫 Non-compliant records: %s", viol)

        if viol:
            df = mask_sensitive_data(df, pii_cols)
            out = Path("data/processed/compliant_output.csv")
            out.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(out, index=False)
            logger.info("✅ Masked & saved → %s", out)
        return viol == 0

    except Exception as err:  # noqa: BLE001
        logger.error("Compliance module failed: %s", err)
        return False
