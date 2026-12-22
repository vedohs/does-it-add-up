"""Rough first count of Form 5500 filings (Schedule H, Schedule I, 5500-SF) that fail the two main balance identities, within one dollar; run as: python3 -I first_count.py <folder with the unzipped 2024 CSVs>."""

import csv
import sys
from pathlib import Path

TOLERANCE_DOLLARS = 1

SCHEDULES = [
    {
        "label": "Schedule H (large plans)",
        "file": "F_SCH_H_2024_latest.csv",
        "filer_id": "SCH_H_EIN",
        "assets_eoy": "TOT_ASSETS_EOY_AMT",
        "liabilities_eoy": "TOT_LIABILITIES_EOY_AMT",
        "net_assets_boy": "NET_ASSETS_BOY_AMT",
        "net_assets_eoy": "NET_ASSETS_EOY_AMT",
        "net_income": "NET_INCOME_AMT",
        "transfers_in": ["TOT_TRANSFERS_TO_AMT"],
        "transfers_out": ["TOT_TRANSFERS_FROM_AMT"],
    },
    {
        "label": "Schedule I (small plans)",
        "file": "F_SCH_I_2024_latest.csv",
        "filer_id": "SCH_I_EIN",
        "assets_eoy": "SMALL_TOT_ASSETS_EOY_AMT",
        "liabilities_eoy": "SMALL_TOT_LIABILITIES_EOY_AMT",
        "net_assets_boy": "SMALL_NET_ASSETS_BOY_AMT",
        "net_assets_eoy": "SMALL_NET_ASSETS_EOY_AMT",
        "net_income": "SMALL_NET_INCOME_AMT",
        "transfers_in": ["SMALL_TOT_PLAN_TRANSFERS_AMT"],
        "transfers_out": [],
    },
    {
        "label": "Form 5500-SF (short form)",
        "file": "f_5500_sf_2024_latest.csv",
        "filer_id": "SF_SPONS_EIN",
        "assets_eoy": "SF_TOT_ASSETS_EOY_AMT",
        "liabilities_eoy": "SF_TOT_LIABILITIES_EOY_AMT",
        "net_assets_boy": "SF_NET_ASSETS_BOY_AMT",
        "net_assets_eoy": "SF_NET_ASSETS_EOY_AMT",
        "net_income": "SF_NET_INCOME_AMT",
        "transfers_in": ["SF_TOT_PLAN_TRANSFERS_AMT"],
        "transfers_out": [],
    },
]


def amount(row, field):
    text = row[field].strip()
    return float(text) if text else 0.0


def is_blank(row, field):
    return not row[field].strip()


def find_file(folder, name):
    matches = [p for p in folder.iterdir() if p.name.lower() == name.lower()]
    if not matches:
        sys.exit(f"missing {name} in {folder}")
    return matches[0]


def check_schedule(folder, spec, examples):
    counts = {"rows": 0, "balance_checked": 0, "balance_fails": 0,
              "rollforward_checked": 0, "rollforward_fails": 0,
              "either_fails": 0, "big_fails": 0}
    with open(find_file(folder, spec["file"]), newline="", encoding="latin-1") as handle:
        for row in csv.DictReader(handle):
            counts["rows"] += 1
            failed = []

            if not (is_blank(row, spec["assets_eoy"]) and is_blank(row, spec["net_assets_eoy"])):
                counts["balance_checked"] += 1
                stated = amount(row, spec["net_assets_eoy"])
                computed = amount(row, spec["assets_eoy"]) - amount(row, spec["liabilities_eoy"])
                if abs(stated - computed) > TOLERANCE_DOLLARS:
                    counts["balance_fails"] += 1
                    failed.append(("assets - liabilities = net assets (end of year)", stated, computed))

            if not (is_blank(row, spec["net_assets_boy"]) and is_blank(row, spec["net_assets_eoy"])):
                counts["rollforward_checked"] += 1
                stated = amount(row, spec["net_assets_eoy"])
                computed = (amount(row, spec["net_assets_boy"]) + amount(row, spec["net_income"])
                            + sum(amount(row, f) for f in spec["transfers_in"])
                            - sum(amount(row, f) for f in spec["transfers_out"]))
                if abs(stated - computed) > TOLERANCE_DOLLARS:
                    counts["rollforward_fails"] += 1
                    failed.append(("start net assets + net income + transfers = end net assets", stated, computed))

            if failed:
                counts["either_fails"] += 1
                if any(abs(s - c) > 1000 for _, s, c in failed):
                    counts["big_fails"] += 1
                examples.setdefault(spec["label"], [])
                if len(examples[spec["label"]]) < 10:
                    examples[spec["label"]].append((row["ACK_ID"], row[spec["filer_id"]], failed))
    return counts


def share(part, whole):
    return f"{100 * part / whole:.3f}%" if whole else "n/a"


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 -I first_count.py <data folder>")
    folder = Path(sys.argv[1])
    examples = {}
    totals = {"rows": 0, "either_fails": 0, "big_fails": 0}
    print(f"ROUGH FIRST COUNT, not a finding. Tolerance: {TOLERANCE_DOLLARS} dollar. Blank amounts read as zero.\n")
    for spec in SCHEDULES:
        c = check_schedule(folder, spec, examples)
        for key in totals:
            totals[key] += c[key]
        print(spec["label"], f"({spec['file']}): {c['rows']} filings")
        print(f"  assets - liabilities = net assets (EOY): {c['balance_fails']} fail of {c['balance_checked']} checked ({share(c['balance_fails'], c['balance_checked'])})")
        print(f"  net assets roll-forward:                 {c['rollforward_fails']} fail of {c['rollforward_checked']} checked ({share(c['rollforward_fails'], c['rollforward_checked'])})")
        print(f"  either identity fails: {c['either_fails']} ({share(c['either_fails'], c['rows'])}); of these, off by more than $1,000: {c['big_fails']}\n")
    print(f"All three: {totals['either_fails']} of {totals['rows']} filings fail at least one identity ({share(totals['either_fails'], totals['rows'])}); off by more than $1,000: {totals['big_fails']} ({share(totals['big_fails'], totals['rows'])})\n")

    print("Ten examples (round-robin across schedules; stated = value on the form, computed = from its parts):")
    queues = [list(v) for v in examples.values()]
    labels = list(examples.keys())
    shown = 0
    while shown < 10 and any(queues):
        for label, queue in zip(labels, queues):
            if queue and shown < 10:
                ack_id, filer_ein, failed = queue.pop(0)
                for name, stated, computed in failed:
                    print(f"  {label} | filing {ack_id} | EIN {filer_ein} | {name}: stated {stated:,.0f}, computed {computed:,.0f}, gap {stated - computed:,.0f}")
                shown += 1


if __name__ == "__main__":
    main()
