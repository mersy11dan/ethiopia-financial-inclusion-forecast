# Data Enrichment Log

This log documents every record added to the Ethiopia financial-inclusion
dataset during external enrichment. The original raw workbook was **not**
modified; all additions were written to a separate file.

- **Source file (unchanged):** `data/raw/.../ethiopia_fi_unified_data.xlsx`
- **Enriched output:** `data/processed/ethiopia_fi_enriched.xlsx`
- **Enrichment script:** `src/data/enrich_dataset.py`
- **Collection date (all new records):** 2026-07-23
- **Collected by:** Data Enrichment (Cursor)

**Summary of additions**

| Record type | Count | ID range |
|-------------|-------|----------|
| Observation | 9 | `REC_0034` – `REC_0042` |
| Event | 2 | `EVT_0011` – `EVT_0012` |
| Impact link | 5 | `IMP_0015` – `IMP_0019` |
| **Total** | **16** | |

Confidence follows source reliability: `high` = primary/official source
(operator reports, IMF, NBE); `medium` = secondary source, cross-referenced
(news / trade press).

---

## 1. Added Observations

| record_id | Indicator (code) | Value | Date | Why it was added | Source | source_url | Confidence | Collection date |
|-----------|------------------|-------|------|------------------|--------|-----------|------------|-----------------|
| `REC_0034` | Telebirr Registered Users (`USG_TELEBIRR_USERS`) | 20.94M | 2022-06-30 | Adds an early historical point for Telebirr adoption (end of BRIDGE strategy), extending the usage time series backward. | Ethio Telecom LEAD Strategy Report | https://www.ethiotelecom.et/2024-25-fiscal-year-annual-performance-and-three-year-lead-growth-strategy-performance/ | high | 2026-07-23 |
| `REC_0035` | Telebirr Registered Users (`USG_TELEBIRR_USERS`) | 47.5M | 2024-06-30 | Fills the FY2023/24 gap between existing points, densifying the Telebirr adoption curve. | Ethio Telecom 2023/24 Annual Report | https://www.ethiotelecom.et/ethio-telecom-2023-2024-annual-business-performance-report/ | high | 2026-07-23 |
| `REC_0036` | Telebirr Transaction Value (`USG_TELEBIRR_VALUE`) | 1.81T ETB | 2024-06-30 | Adds a prior-year value point so Telebirr transaction value has more than one observation. | Ethio Telecom 2023/24 Annual Report | https://www.ethiotelecom.et/ethio-telecom-2023-2024-annual-business-performance-report/ | high | 2026-07-23 |
| `REC_0037` | M-Pesa Registered Users (`USG_MPESA_USERS`) | 3.1M | 2023-12-31 | Establishes the M-Pesa Ethiopia baseline shortly after launch (Dec 2023), before rapid growth. | Safaricom Ethiopia (via Techpression) | https://techpression.com/safaricom-ethiopia-crosses-10-8m-subscriber/ | medium | 2026-07-23 |
| `REC_0038` | M-Pesa Registered Users (`USG_MPESA_USERS`) | 16.74M | 2025-06-30 | Adds the most recent cumulative M-Pesa registration figure, extending the series to mid-2025. | Safaricom Ethiopia Q1 FY26 Report | https://www.safaricom.co.ke/images/Downloads/Safaricom-Ethiopia-Quarterly-Q1-FY26.pdf | high | 2026-07-23 |
| `REC_0039` | Fayda Digital ID Enrollment (`ACC_FAYDA`) | 46.5M | 2026-07-01 | Adds the latest digital-ID enrollment milestone (foundational for eKYC/account access), extending the series to 2026. | National ID Program (NIDP) via Biometric Update | https://www.biometricupdate.com/202607/ethiopia-partners-with-safaricom-to-run-digital-id-enrollment-in-7-regions | medium | 2026-07-23 |
| `REC_0040` | Interoperable Transaction Value (`USG_INTEROP_VALUE`) | 92.4B ETB | 2023-11-24 | Introduces payment-system interoperability as a measured usage dimension, with an early (2023) baseline. | EthSwitch (via Shega) | https://shega.co/news/ethswitch-facilitates-over-92-billion-birr-in-interoperable-transactions | medium | 2026-07-23 |
| `REC_0041` | Interoperable Transaction Count (`USG_INTEROP_COUNT`) | 287.4M | 2025-06-30 | Captures national interoperable transaction volume for FY2024/25, a key cashless-economy usage signal. | EthSwitch Annual Report 2024/25 (via Capital) | https://capitalethiopia.com/2025/11/02/ethswitch-reports-historic-growth-as-p2p-payments-surpass-atm-withdrawals/ | medium | 2026-07-23 |
| `REC_0042` | Interoperable Transaction Value (`USG_INTEROP_VALUE`) | 741.1B ETB | 2025-06-30 | Provides the FY2024/25 interoperable value point, pairing with the 2023 baseline to show growth. | EthSwitch Annual Report 2024/25 (via Capital) | https://capitalethiopia.com/2025/11/02/ethswitch-reports-historic-growth-as-p2p-payments-surpass-atm-withdrawals/ | medium | 2026-07-23 |

---

## 2. Added Events

Events are neutral records: `category` is set and `pillar` is intentionally left
empty (per the dataset design). Effects are captured via impact links (Section 3).

| record_id | Event (code) | Category | Date | Why it was added | Source | source_url | Confidence | Collection date |
|-----------|--------------|----------|------|------------------|--------|-----------|------------|-----------------|
| `EVT_0011` | IMF Extended Credit Facility Approved for Ethiopia (`EVT_IMF_ECF`) | economic | 2024-07-29 | Major macro-reform program that catalysed the July 2024 FX liberalization and financial-sector modernization — a plausible systemic driver of financial inclusion. | IMF | https://www.imf.org/en/Countries/ETH | high | 2026-07-23 |
| `EVT_0012` | Interoperable QR Payment (ETHQR) Mandate (`EVT_QR_MANDATE`) | regulation | 2024-12-01 | Regulatory mandate requiring all payment providers to implement interoperable QR payments — a direct driver of digital P2P/merchant usage. | National Bank of Ethiopia / EthSwitch | https://ethswitch.com/2024/11/30/workshop-on-accelerating-the-adoption-of-ethiopian-interoperable-qr-payment/ | high | 2026-07-23 |

---

## 3. Added Impact Links

Each impact link connects an event (`parent_id`) to an affected indicator
(`related_indicator`), with a direction, magnitude and evidence basis.

| record_id | parent_id (event) | Affected indicator | Direction / Magnitude | Why it was added | Source | source_url | Confidence | Collection date |
|-----------|-------------------|--------------------|-----------------------|------------------|--------|-----------|------------|-----------------|
| `IMP_0015` | `EVT_0011` (IMF ECF) | `ACC_OWNERSHIP` (ACCESS) | increase / low (enabling) | Documents the medium-term enabling effect of macro stabilization on account ownership. | IMF | https://www.imf.org/en/Countries/ETH | medium | 2026-07-23 |
| `IMP_0016` | `EVT_0012` (QR mandate) | `USG_P2P_COUNT` (USAGE) | increase / high (direct) | Links the interoperable QR mandate to the surge in P2P transactions (P2P surpassed ATM withdrawals). | EthSwitch / Capital | https://capitalethiopia.com/2025/11/02/ethswitch-reports-historic-growth-as-p2p-payments-surpass-atm-withdrawals/ | medium | 2026-07-23 |
| `IMP_0017` | `EVT_0012` (QR mandate) | `USG_CROSSOVER` (USAGE) | increase / medium (enabling) | Captures how interoperability accelerates the shift from ATM cash-out to digital P2P (crossover ratio). | EthSwitch | https://ethswitch.com/2024/11/30/workshop-on-accelerating-the-adoption-of-ethiopian-interoperable-qr-payment/ | medium | 2026-07-23 |
| `IMP_0018` | `EVT_0003` (M-Pesa launch) | `USG_MPESA_ACTIVE` (USAGE) | increase / high (direct) | Adds a missing link between the M-Pesa launch and active mobile-money usage, backed by cross-country evidence. | GSMA State of the Industry Report 2024 | https://www.gsma.com/sotir/wp-content/uploads/2024/03/GSMA-SOTIR-2024_Report.pdf | medium | 2026-07-23 |
| `IMP_0019` | `EVT_0004` (Fayda rollout) | `ACC_MM_ACCOUNT` (ACCESS) | increase / medium (enabling) | Documents how Fayda eKYC (now integrated with EthSwitch) lowers onboarding friction for mobile wallets. | EthSwitch / Capital | https://capitalethiopia.com/2025/11/02/ethswitch-reports-historic-growth-as-p2p-payments-surpass-atm-withdrawals/ | medium | 2026-07-23 |

---

## 4. Sources Referenced

| Source | Type | Reliability |
|--------|------|-------------|
| Ethio Telecom (annual & LEAD strategy reports) | operator | high |
| Safaricom Ethiopia (Q1 FY26 quarterly report) | operator | high |
| IMF (Ethiopia country page) | research | high |
| National Bank of Ethiopia / EthSwitch (QR mandate) | regulator | high |
| GSMA (State of the Industry Report 2024) | research | medium |
| EthSwitch via Capital Ethiopia | operator/news | medium |
| EthSwitch via Shega | news | medium |
| Safaricom Ethiopia via Techpression | news | medium |
| National ID Program (NIDP) via Biometric Update | news | medium |
| World Bank Global Findex (context/baseline reference) | survey | high |

> Note: World Bank Global Findex underpins the existing account-ownership
> baselines already present in the original dataset; it is listed here for
> completeness as a consulted source during enrichment.
