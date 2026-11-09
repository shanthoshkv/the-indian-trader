# SEBI equity F&O rules in force

Snapshot reviewed 2026-11-09. Source: SEBI circular SEBI/HO/MRD/TPD-1/P/CIR/2024/132 dated 1 October 2024, and the NSE and BSE expiry-day circulars of 2025. Quote the circular, not this file, when a rule decides a trade. Any SEBI circular dated after the review date overrides this page.

| Rule | In force from | What it means here |
| --- | --- | --- |
| One weekly expiry per exchange | 20 Nov 2024 | Weekly contracts only on Nifty (NSE) and Sensex (BSE). `expiry` already follows this. |
| Minimum contract value ₹15 lakh at introduction | 20 Nov 2024 | Lot sizes changed. Read the lot from the contract file, never from memory. |
| Extra 2% ELM on short options on expiry day | 20 Nov 2024 | Expiry-day short option margin is higher. risk-gate already flags expiry day. |
| Upfront collection of option premium from buyers | 1 Feb 2025 | No intraday leverage on bought options. |
| No calendar-spread margin benefit on expiry day | 1 Feb 2025 | Spread margin rises on the expiring leg's day. |
| Intraday monitoring of position limits | 1 Apr 2025 | At least four snapshots a day count toward the index limit. |
| Expiry day: NSE Tuesday, BSE Thursday | Sep 2025 | Held in `src/indian_market/expiry.py`. A holiday moves expiry to the previous trading day. |

Ask: "what changed for F&O", "contract size", "ELM", "upfront premium". Answer from this table and name the circular.
