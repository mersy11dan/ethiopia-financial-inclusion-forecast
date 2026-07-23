"""Enrich the Ethiopia financial-inclusion dataset with additional sourced records.

This script reads the ORIGINAL unified workbook (read-only), appends a set of
new, externally-sourced records, and writes the combined result to a SEPARATE
file under ``data/processed/``. The original raw data is never modified.

New records are drawn from reliable public sources (World Bank Global Findex,
IMF, GSMA, National Bank of Ethiopia, Ethio Telecom, Safaricom Ethiopia,
EthSwitch and Shega). Every new record carries a ``source_url``, ``confidence``,
``collection_date`` and ``notes`` value, as required.

Run from the project root:

    python src/data/enrich_dataset.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

MAIN_SHEET = "ethiopia_fi_unified_data"
IMPACT_SHEET = "Impact_sheet"

# Date the external data was gathered for this enrichment pass.
COLLECTION_DATE = pd.Timestamp("2026-07-23")
COLLECTED_BY = "Data Enrichment (Cursor)"

# Source URLs (kept as constants so they are easy to audit/update).
URL_ETHIO_LEAD = "https://www.ethiotelecom.et/2024-25-fiscal-year-annual-performance-and-three-year-lead-growth-strategy-performance/"
URL_ETHIO_2324 = "https://www.ethiotelecom.et/ethio-telecom-2023-2024-annual-business-performance-report/"
URL_SAFARICOM_Q1FY26 = "https://www.safaricom.co.ke/images/Downloads/Safaricom-Ethiopia-Quarterly-Q1-FY26.pdf"
URL_TECHPRESSION_MPESA = "https://techpression.com/safaricom-ethiopia-crosses-10-8m-subscriber/"
URL_BIOMETRIC_FAYDA = "https://www.biometricupdate.com/202607/ethiopia-partners-with-safaricom-to-run-digital-id-enrollment-in-7-regions"
URL_CAPITAL_ETHSWITCH = "https://capitalethiopia.com/2025/11/02/ethswitch-reports-historic-growth-as-p2p-payments-surpass-atm-withdrawals/"
URL_SHEGA_ETHSWITCH = "https://shega.co/news/ethswitch-facilitates-over-92-billion-birr-in-interoperable-transactions"
URL_IMF_ETH = "https://www.imf.org/en/Countries/ETH"
URL_GSMA_SOTIR = "https://www.gsma.com/sotir/wp-content/uploads/2024/03/GSMA-SOTIR-2024_Report.pdf"
URL_ETHSWITCH_QR = "https://ethswitch.com/2024/11/30/workshop-on-accelerating-the-adoption-of-ethiopian-interoperable-qr-payment/"


# ---------------------------------------------------------------------------
# New records
# ---------------------------------------------------------------------------
# Observations, events and targets live on the main sheet.
NEW_MAIN_RECORDS: list[dict] = [
    # --- Observations: Telebirr history (Ethio Telecom, primary/operator) ---
    {
        "record_id": "REC_0034",
        "record_type": "observation",
        "pillar": "USAGE",
        "indicator": "Telebirr Registered Users",
        "indicator_code": "USG_TELEBIRR_USERS",
        "indicator_direction": "higher_better",
        "value_numeric": 20_940_000,
        "value_type": "count",
        "observation_date": pd.Timestamp("2022-06-30"),
        "fiscal_year": "FY2021/22",
        "gender": "all",
        "location": "national",
        "source_name": "Ethio Telecom LEAD Strategy Report",
        "source_type": "operator",
        "source_url": URL_ETHIO_LEAD,
        "confidence": "high",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "Telebirr users at end of BRIDGE strategy (June 2022), per Ethio Telecom LEAD report.",
    },
    {
        "record_id": "REC_0035",
        "record_type": "observation",
        "pillar": "USAGE",
        "indicator": "Telebirr Registered Users",
        "indicator_code": "USG_TELEBIRR_USERS",
        "indicator_direction": "higher_better",
        "value_numeric": 47_500_000,
        "value_type": "count",
        "observation_date": pd.Timestamp("2024-06-30"),
        "fiscal_year": "FY2023/24",
        "gender": "all",
        "location": "national",
        "source_name": "Ethio Telecom 2023/24 Annual Report",
        "source_type": "operator",
        "source_url": URL_ETHIO_2324,
        "confidence": "high",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "Telebirr reached 47.5M subscribers in FY2023/24 (107% of target).",
    },
    {
        "record_id": "REC_0036",
        "record_type": "observation",
        "pillar": "USAGE",
        "indicator": "Telebirr Transaction Value",
        "indicator_code": "USG_TELEBIRR_VALUE",
        "indicator_direction": "higher_better",
        "value_numeric": 1_810_000_000_000,
        "value_type": "currency_etb",
        "unit": "ETB",
        "observation_date": pd.Timestamp("2024-06-30"),
        "fiscal_year": "FY2023/24",
        "gender": "all",
        "location": "national",
        "source_name": "Ethio Telecom 2023/24 Annual Report",
        "source_type": "operator",
        "source_url": URL_ETHIO_2324,
        "confidence": "high",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "1.81 trillion birr transacted through Telebirr during FY2023/24.",
    },
    # --- Observations: M-Pesa Ethiopia (Safaricom / secondary) ---
    {
        "record_id": "REC_0037",
        "record_type": "observation",
        "pillar": "USAGE",
        "indicator": "M-Pesa Registered Users",
        "indicator_code": "USG_MPESA_USERS",
        "indicator_direction": "higher_better",
        "value_numeric": 3_100_000,
        "value_type": "count",
        "observation_date": pd.Timestamp("2023-12-31"),
        "fiscal_year": 2023,
        "gender": "all",
        "location": "national",
        "source_name": "Safaricom Ethiopia (via Techpression)",
        "source_type": "news",
        "source_url": URL_TECHPRESSION_MPESA,
        "confidence": "medium",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "M-Pesa registered users at Dec 2023 (baseline before 245% YoY growth).",
    },
    {
        "record_id": "REC_0038",
        "record_type": "observation",
        "pillar": "USAGE",
        "indicator": "M-Pesa Registered Users",
        "indicator_code": "USG_MPESA_USERS",
        "indicator_direction": "higher_better",
        "value_numeric": 16_740_000,
        "value_type": "count",
        "observation_date": pd.Timestamp("2025-06-30"),
        "fiscal_year": "FY2024/25",
        "gender": "all",
        "location": "national",
        "source_name": "Safaricom Ethiopia Q1 FY26 Report",
        "source_type": "operator",
        "source_url": URL_SAFARICOM_Q1FY26,
        "confidence": "high",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "Cumulative registered M-Pesa customers since Aug 2023 launch, as of June 2025.",
    },
    # --- Observation: Fayda digital ID (NIDP via Biometric Update) ---
    {
        "record_id": "REC_0039",
        "record_type": "observation",
        "pillar": "ACCESS",
        "indicator": "Fayda Digital ID Enrollment",
        "indicator_code": "ACC_FAYDA",
        "indicator_direction": "higher_better",
        "value_numeric": 46_500_000,
        "value_type": "count",
        "observation_date": pd.Timestamp("2026-07-01"),
        "fiscal_year": 2026,
        "gender": "all",
        "location": "national",
        "source_name": "National ID Program (NIDP) via Biometric Update",
        "source_type": "news",
        "source_url": URL_BIOMETRIC_FAYDA,
        "confidence": "medium",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "Fayda enrollment reached 46.5M (up from 16.4M in June 2025); target 90M by 2027.",
    },
    # --- Observations: EthSwitch interoperability (EthSwitch / Shega / Capital) ---
    {
        "record_id": "REC_0040",
        "record_type": "observation",
        "pillar": "USAGE",
        "indicator": "Interoperable Transaction Value",
        "indicator_code": "USG_INTEROP_VALUE",
        "indicator_direction": "higher_better",
        "value_numeric": 92_400_000_000,
        "value_type": "currency_etb",
        "unit": "ETB",
        "observation_date": pd.Timestamp("2023-11-24"),
        "fiscal_year": 2023,
        "gender": "all",
        "location": "national",
        "source_name": "EthSwitch (via Shega)",
        "source_type": "news",
        "source_url": URL_SHEGA_ETHSWITCH,
        "confidence": "medium",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "EthSwitch facilitated 92.4B birr in interoperable transactions (reported Nov 2023).",
    },
    {
        "record_id": "REC_0041",
        "record_type": "observation",
        "pillar": "USAGE",
        "indicator": "Interoperable Transaction Count",
        "indicator_code": "USG_INTEROP_COUNT",
        "indicator_direction": "higher_better",
        "value_numeric": 287_400_000,
        "value_type": "count",
        "observation_date": pd.Timestamp("2025-06-30"),
        "fiscal_year": "FY2024/25",
        "gender": "all",
        "location": "national",
        "source_name": "EthSwitch Annual Report 2024/25 (via Capital)",
        "source_type": "operator",
        "source_url": URL_CAPITAL_ETHSWITCH,
        "confidence": "medium",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "EthSwitch processed 287.4M interoperable transactions in FY ending June 2025.",
    },
    {
        "record_id": "REC_0042",
        "record_type": "observation",
        "pillar": "USAGE",
        "indicator": "Interoperable Transaction Value",
        "indicator_code": "USG_INTEROP_VALUE",
        "indicator_direction": "higher_better",
        "value_numeric": 741_100_000_000,
        "value_type": "currency_etb",
        "unit": "ETB",
        "observation_date": pd.Timestamp("2025-06-30"),
        "fiscal_year": "FY2024/25",
        "gender": "all",
        "location": "national",
        "source_name": "EthSwitch Annual Report 2024/25 (via Capital)",
        "source_type": "operator",
        "source_url": URL_CAPITAL_ETHSWITCH,
        "confidence": "medium",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "EthSwitch interoperable transaction value of 741.1B birr (~$12.8B) in FY2024/25.",
    },
    # --- Events (neutral: category set, pillar left empty) ---
    {
        "record_id": "EVT_0011",
        "record_type": "event",
        "category": "economic",
        "indicator": "IMF Extended Credit Facility Approved for Ethiopia",
        "indicator_code": "EVT_IMF_ECF",
        "value_text": "Approved",
        "value_type": "categorical",
        "observation_date": pd.Timestamp("2024-07-29"),
        "fiscal_year": 2024,
        "gender": "all",
        "location": "national",
        "source_name": "IMF",
        "source_type": "research",
        "source_url": URL_IMF_ETH,
        "confidence": "high",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "original_text": "IMF approved a multi-year Extended Credit Facility for Ethiopia, catalysing the July 2024 FX liberalization and macro-financial reform.",
        "notes": "Macro-reform program enabling exchange-rate liberalization and financial-sector modernization.",
    },
    {
        "record_id": "EVT_0012",
        "record_type": "event",
        "category": "regulation",
        "indicator": "Interoperable QR Payment (ETHQR) Mandate",
        "indicator_code": "EVT_QR_MANDATE",
        "value_text": "Mandated",
        "value_type": "categorical",
        "observation_date": pd.Timestamp("2024-12-01"),
        "fiscal_year": "FY2024/25",
        "gender": "all",
        "location": "national",
        "source_name": "National Bank of Ethiopia / EthSwitch",
        "source_type": "regulator",
        "source_url": URL_ETHSWITCH_QR,
        "confidence": "high",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "original_text": "NBE mandated all payment service providers to implement the interoperable QR (ETHQR) scheme from 1 December 2024.",
        "notes": "Interoperable QR scheme rule approved FY2023/24; mandatory implementation from Dec 1, 2024.",
    },
]


# Impact links live on the Impact_sheet (and carry a parent_id -> event).
NEW_IMPACT_RECORDS: list[dict] = [
    {
        "record_id": "IMP_0015",
        "parent_id": "EVT_0011",
        "record_type": "impact_link",
        "pillar": "ACCESS",
        "indicator": "IMF ECF / FX reform effect on Account Ownership",
        "value_numeric": 3,
        "value_type": "percentage",
        "unit": "%",
        "gender": "all",
        "location": "national",
        "source_name": "IMF",
        "source_type": "research",
        "source_url": URL_IMF_ETH,
        "confidence": "medium",
        "related_indicator": "ACC_OWNERSHIP",
        "relationship_type": "enabling",
        "impact_direction": "increase",
        "impact_magnitude": "low",
        "impact_estimate": 3,
        "lag_months": 24,
        "evidence_basis": "theoretical",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "Macro stabilization from the IMF program creates enabling conditions for DFS expansion over the medium term.",
    },
    {
        "record_id": "IMP_0016",
        "parent_id": "EVT_0012",
        "record_type": "impact_link",
        "pillar": "USAGE",
        "indicator": "Interoperable QR mandate effect on P2P Transactions",
        "value_numeric": 20,
        "value_type": "percentage",
        "unit": "%",
        "gender": "all",
        "location": "national",
        "source_name": "EthSwitch / Capital",
        "source_type": "news",
        "source_url": URL_CAPITAL_ETHSWITCH,
        "confidence": "medium",
        "related_indicator": "USG_P2P_COUNT",
        "relationship_type": "direct",
        "impact_direction": "increase",
        "impact_magnitude": "high",
        "impact_estimate": 20,
        "lag_months": 12,
        "evidence_basis": "empirical",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "Mandatory interoperable QR coincided with P2P transactions surpassing ATM withdrawals in volume.",
    },
    {
        "record_id": "IMP_0017",
        "parent_id": "EVT_0012",
        "record_type": "impact_link",
        "pillar": "USAGE",
        "indicator": "Interoperable QR mandate effect on P2P/ATM crossover",
        "value_numeric": 10,
        "value_type": "percentage",
        "unit": "%",
        "gender": "all",
        "location": "national",
        "source_name": "EthSwitch",
        "source_type": "operator",
        "source_url": URL_ETHSWITCH_QR,
        "confidence": "medium",
        "related_indicator": "USG_CROSSOVER",
        "relationship_type": "enabling",
        "impact_direction": "increase",
        "impact_magnitude": "medium",
        "impact_estimate": 10,
        "lag_months": 12,
        "evidence_basis": "empirical",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "Interoperability lowers friction for digital P2P, accelerating the shift away from ATM cash-out.",
    },
    {
        "record_id": "IMP_0018",
        "parent_id": "EVT_0003",
        "record_type": "impact_link",
        "pillar": "USAGE",
        "indicator": "M-Pesa launch effect on active mobile-money users",
        "value_numeric": 15,
        "value_type": "percentage",
        "unit": "%",
        "gender": "all",
        "location": "national",
        "source_name": "GSMA State of the Industry Report 2024",
        "source_type": "research",
        "source_url": URL_GSMA_SOTIR,
        "confidence": "medium",
        "related_indicator": "USG_MPESA_ACTIVE",
        "relationship_type": "direct",
        "impact_direction": "increase",
        "impact_magnitude": "high",
        "impact_estimate": 15,
        "lag_months": 18,
        "evidence_basis": "literature",
        "comparable_country": "Kenya",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "GSMA evidence shows new MNO-led wallets drive active mobile-money usage; mirrors Kenya's M-Pesa trajectory.",
    },
    {
        "record_id": "IMP_0019",
        "parent_id": "EVT_0004",
        "record_type": "impact_link",
        "pillar": "ACCESS",
        "indicator": "Fayda eKYC effect on mobile-money account access",
        "value_numeric": 8,
        "value_type": "percentage",
        "unit": "%",
        "gender": "all",
        "location": "national",
        "source_name": "EthSwitch / Capital",
        "source_type": "news",
        "source_url": URL_CAPITAL_ETHSWITCH,
        "confidence": "medium",
        "related_indicator": "ACC_MM_ACCOUNT",
        "relationship_type": "enabling",
        "impact_direction": "increase",
        "impact_magnitude": "medium",
        "impact_estimate": 8,
        "lag_months": 24,
        "evidence_basis": "expert",
        "collected_by": COLLECTED_BY,
        "collection_date": COLLECTION_DATE,
        "notes": "Fayda digital-ID eKYC (now integrated with EthSwitch) lowers onboarding friction for mobile wallets.",
    },
]


def _align(records: list[dict], columns: list[str]) -> pd.DataFrame:
    """Build a DataFrame with exactly `columns`, filling absent fields with NA."""
    return pd.DataFrame(records).reindex(columns=columns)


def enrich() -> Path:
    """Read the original workbook, append new records, and save a new workbook."""
    source_path = sorted(RAW_DIR.rglob("ethiopia_fi_unified_data.xlsx"))
    if not source_path:
        raise FileNotFoundError(f"ethiopia_fi_unified_data.xlsx not found under {RAW_DIR}")
    source_path = source_path[0]

    main = pd.read_excel(source_path, sheet_name=MAIN_SHEET)
    impact = pd.read_excel(source_path, sheet_name=IMPACT_SHEET)

    new_main = _align(NEW_MAIN_RECORDS, list(main.columns))
    new_impact = _align(NEW_IMPACT_RECORDS, list(impact.columns))

    # Guard against accidental duplicate record_ids.
    existing_ids = set(main["record_id"]) | set(impact["record_id"])
    added_ids = set(new_main["record_id"]) | set(new_impact["record_id"])
    clashes = existing_ids & added_ids
    if clashes:
        raise ValueError(f"New records reuse existing record_id(s): {sorted(clashes)}")

    enriched_main = pd.concat([main, new_main], ignore_index=True)
    enriched_impact = pd.concat([impact, new_impact], ignore_index=True)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "ethiopia_fi_enriched.xlsx"
    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        enriched_main.to_excel(writer, sheet_name=MAIN_SHEET, index=False)
        enriched_impact.to_excel(writer, sheet_name=IMPACT_SHEET, index=False)

    print(f"Source (unchanged): {source_path}")
    print(f"Enriched output   : {out_path}")
    print(f"Main sheet   : {len(main)} -> {len(enriched_main)} (+{len(new_main)})")
    print(f"Impact sheet : {len(impact)} -> {len(enriched_impact)} (+{len(new_impact)})")
    return out_path


if __name__ == "__main__":
    enrich()
