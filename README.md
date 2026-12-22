# does-it-add-up

A streaming Python arithmetic auditor testing whether US public retirement-plan annual reports (Department of Labor Form 5500, Schedule H, Schedule I, and Form 5500-SF) agree with their own totals and with the prior year's closing balances.

## Key Findings (2024 Form 5500 Public Datasets)

Every identity was evaluated within a $1 rounding tolerance across the full US Department of Labor Employee Benefits Security Administration (EBSA) 2024 and 2023 public FOIA CSV datasets:

- **Internal arithmetic (2024 "Latest", 949,472 filings):** **307 filings (0.032%)** fail at least one of 29 balance-sheet, income/expense, or net-asset identities; 167 are off by more than $1,000. On Schedule H, asset, liability, income, and benefit subtotals fail in zero filings because EFAST2 enforces basic subtotals on intake.
- **Past-year late filings fail ~200x more often:** 182 of 7,118 late filings for past plan years fail (2.6%), compared with 125 of 942,354 filings for plan years beginning in 2024 or later (0.013%; 120 of those 125 are off by $2 to $5).
- **Including error-status and replaced filings (2024 "All", 979,933 filings):** Error-status filings fail arithmetic 6.6% of the time (~180x the accepted rate); overall failure across all filings is 853 of 979,933 (0.087%).
- **Cross-year roll-forward mismatches (820,274 paired 2023–2024 plans):** **4,940 paired plans (0.60%)** open 2024 at a different total-assets or net-assets balance than where 2023 closed; 3,547 are off by more than $1,000.
- **Independent PDF hand-verification (60 sampled source PDFs, 0% false alarms):**
  - **30 internal-mismatch PDFs** ([results/hand-check-30.csv](results/hand-check-30.csv)): all 30 match the public CSV and break the printed form arithmetic rule (0 false alarms).
  - **30 cross-year mismatch pairs** ([results/hand-check-across-30.csv](results/hand-check-across-30.csv), 60 PDFs total): all 30 are real disagreements between the 2023 closing and 2024 opening filings — 10 plain errors on the face of the filing (zero opening balance, dropped liability, swapped digits), 3 basis/reclassification changes documented in attached audited statements, and 17 small plans without attached audited statements.

## Repository Layout

- `code/identity_count.py` — Streaming checker evaluating 29 internal arithmetic identities across Schedule H, Schedule I, and Form 5500-SF, broken down by plan year and filing status.
- `code/across_years.py` — Streaming checker pairing 2024 opening assets and net assets against 2023 closing figures for the same EIN and plan number.
- `code/first_count.py` — Minimal initial check of the core balance-sheet and net-asset roll-forward identities.
- `sources/README.md` — Exact US DOL EBSA FOIA dataset URLs, byte sizes, row counts, and SHA-256 checksums for reproducing the raw downloads (`sources/data/` is gitignored).
- `results/hand-check-30.csv` & `results/hand-check-across-30.csv` — Public EFAST2 PDF URLs and line-by-line audit classifications for all 60 sampled cases.

## Reproduction

Download and unzip the public DOL Form 5500 CSVs listed in [sources/README.md](sources/README.md) into `sources/data/form-5500-2024/` and `sources/data/form-5500-2023/` (Python 3.11+ standard library only, zero external packages):

```bash
python3 -I code/identity_count.py sources/data/form-5500-2024 /tmp/f5500-out-2024
python3 -I code/across_years.py sources/data/form-5500-2024 sources/data/form-5500-2023 /tmp/f5500-out-across
```

## License

MIT — see [LICENSE](LICENSE).
