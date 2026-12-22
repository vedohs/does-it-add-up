"""Rough count, per arithmetic identity and by plan year and filing status, of 2024 Form 5500 filings (Schedule H, Schedule I, 5500-SF) whose stated total differs from the sum of its parts by more than one dollar; run as: python3 -I identity_count.py <folder with the unzipped 2024 CSVs, "Latest" or "All"> <output folder>."""

import csv
import re
import sys
from pathlib import Path

TOLERANCE_DOLLARS = 1
BIG_GAP_DOLLARS = 1000
EXAMPLES_PER_IDENTITY = 10
FORM_YEAR = "2024"
PAST_YEAR = f"plan year begins before {FORM_YEAR}"
FORM_YEAR_OR_LATER = f"plan year begins in {FORM_YEAR} or later"
MAIN_FORM_FILE = r"f_5500_\d{4}_[a-z]+\.csv"

TOTAL_BLANK = "total blank, parts filled"
PARTS_BLANK = "total filled, parts all blank"
BOTH_FILLED = "total and parts filled, disagree"


def identity(name, total, plus, minus=()):
    return {"name": name, "total": total, "plus": list(plus), "minus": list(minus)}


def at_both_year_ends(name, total, plus, minus=(), prefix=""):
    return [identity(f"{name}, {when}", f"{prefix}{total}_{year}_AMT",
                     [f"{prefix}{field}_{year}_AMT" for field in plus],
                     [f"{prefix}{field}_{year}_AMT" for field in minus])
            for year, when in (("BOY", "start of year"), ("EOY", "end of year"))]


def amounts(*names, prefix=""):
    return [f"{prefix}{name}_AMT" for name in names]


SCHEDULE_H_ASSET_LINES = [
    "NON_INT_BEAR_CASH", "EMPLR_CONTRIB", "PARTCP_CONTRIB", "OTHER_RECEIVABLES", "INT_BEAR_CASH", "GOVT_SEC",
    "CORP_DEBT_PREFERRED", "CORP_DEBT_OTHER", "PREF_STOCK", "COMMON_STOCK", "JOINT_VENTURE", "REAL_ESTATE",
    "OTHER_LOANS", "PARTCP_LOANS", "INT_COMMON_TR", "INT_POOL_SEP_ACCT", "INT_MASTER_TR", "INT_103_12_INVST",
    "INT_REG_INVST_CO", "INS_CO_GEN_ACCT", "OTH_INVST", "EMPLR_SEC", "EMPLR_PROP", "BLDGS_USED"]

FORMS = [
    {
        "label": "Schedule H",
        "file": r"f_sch_h_\d{4}_[a-z]+\.csv",
        "filer_id": "SCH_H_EIN",
        "plan_number": "SCH_H_PN",
        "plan_year_begin": "SCH_H_PLAN_YEAR_BEGIN_DATE",
        "identities": [
            *at_both_year_ends("total assets = sum of asset lines", "TOT_ASSETS", SCHEDULE_H_ASSET_LINES),
            *at_both_year_ends("total liabilities = sum of liability lines", "TOT_LIABILITIES",
                               ["BNFTS_PAYABLE", "OPRTNG_PAYABLE", "ACQUIS_INDBT", "OTHER_LIAB"]),
            *at_both_year_ends("net assets = assets - liabilities", "NET_ASSETS", ["TOT_ASSETS"], ["TOT_LIABILITIES"]),
            identity("total contributions = sum of contribution lines", "TOT_CONTRIB_AMT",
                     amounts("EMPLR_CONTRIB_INCOME", "PARTICIPANT_CONTRIB", "OTH_CONTRIB_RCVD", "NON_CASH_CONTRIB_BS")),
            identity("total interest = sum of interest lines", "TOTAL_INTEREST_AMT",
                     amounts("INT_BEAR_CASH", "INT_ON_GOVT_SEC", "INT_ON_CORP_DEBT", "INT_ON_OTH_LOANS",
                             "INT_ON_PARTCP_LOANS", "INT_ON_OTH_INVST")),
            identity("total dividends = sum of dividend lines", "TOTAL_DIVIDENDS_AMT",
                     amounts("DIVND_PREF_STOCK", "DIVND_COMMON_STOCK", "REGISTERED_INVST")),
            identity("gain on sale of assets = proceeds - cost", "TOT_GAIN_LOSS_SALE_AST_AMT",
                     amounts("AGGREGATE_PROCEEDS"), amounts("AGGREGATE_COSTS")),
            identity("unrealized appreciation = real estate + other", "TOT_UNREALZD_APPRCTN_AMT",
                     amounts("UNREALZD_APPRCTN_RE", "UNREALZD_APPRCTN_OTH")),
            identity("total income = sum of income lines", "TOT_INCOME_AMT",
                     amounts("TOT_CONTRIB", "TOTAL_INTEREST", "TOTAL_DIVIDENDS", "TOTAL_RENTS", "TOT_GAIN_LOSS_SALE_AST",
                             "TOT_UNREALZD_APPRCTN", "GAIN_LOSS_COM_TRUST", "GAIN_LOSS_POOL_SEP", "GAIN_LOSS_MASTER_TR",
                             "GAIN_LOSS_103_12_INVST", "GAIN_LOSS_REG_INVST", "OTHER_INCOME")),
            identity("total benefit payments = sum of benefit lines", "TOT_DISTRIB_BNFT_AMT",
                     amounts("DISTRIB_DRT_PARTCP", "INS_CARRIER_BNFTS", "OTH_BNFT_PAYMENT")),
            identity("total administrative expenses = sum of the eleven expense lines", "TOT_ADMIN_EXPENSES_AMT",
                     amounts("SALARIES_ALLOWANCES", "CONTRACT_ADMIN_FEES", "OTH_RECORDKEEPING_FEES", "IQPA_AUDIT_FEES",
                             "INVST_MGMT_FEES", "TRUSTEE_CUSTODIAL_FEES", "ACTUARIAL_FEES", "LEGAL_FEES",
                             "VALUATION_APPRAISAL_FEES", "OTHER_TRUSTEE_FEES_EXPENSES", "OTHER_ADMIN_FEES")),
            identity("total expenses = sum of expense lines", "TOT_EXPENSES_AMT",
                     amounts("TOT_DISTRIB_BNFT", "TOT_CORRECTIVE_DISTRIB", "TOT_DEEMED_DISTR_PART_LNS",
                             "TOT_INT_EXPENSE", "TOT_ADMIN_EXPENSES")),
            identity("net income = income - expenses", "NET_INCOME_AMT", amounts("TOT_INCOME"), amounts("TOT_EXPENSES")),
            identity("roll-forward: end net assets = start net assets + net income + transfers", "NET_ASSETS_EOY_AMT",
                     amounts("NET_ASSETS_BOY", "NET_INCOME", "TOT_TRANSFERS_TO"), amounts("TOT_TRANSFERS_FROM")),
        ],
    },
    {
        "label": "Schedule I",
        "file": r"f_sch_i_\d{4}_[a-z]+\.csv",
        "filer_id": "SCH_I_EIN",
        "plan_number": "SCH_I_PLAN_NUM",
        "plan_year_begin": "SCH_I_PLAN_YEAR_BEGIN_DATE",
        "identities": [
            *at_both_year_ends("net assets = assets - liabilities", "NET_ASSETS", ["TOT_ASSETS"], ["TOT_LIABILITIES"],
                               prefix="SMALL_"),
            identity("total income = sum of income lines", "SMALL_TOT_INCOME_AMT",
                     amounts("EMPLR_CONTRIB_INCOME", "PARTICIPANT_CONTRIB", "OTH_CONTRIB_RCVD", "NON_CASH_CONTRIB_BS",
                             "OTHER_INCOME", prefix="SMALL_")),
            identity("total expenses = sum of expense lines", "SMALL_TOT_EXPENSES_AMT",
                     amounts("TOT_DISTRIB_BNFT", "CORRECTIVE_DISTRIB", "DEEM_DSTRB_PARTCP_LN", "ADMIN_SRVC_PROVIDERS",
                             "OTH_EXPENSES", prefix="SMALL_")),
            identity("net income = income - expenses", "SMALL_NET_INCOME_AMT",
                     ["SMALL_TOT_INCOME_AMT"], ["SMALL_TOT_EXPENSES_AMT"]),
            identity("roll-forward: end net assets = start net assets + net income + transfers", "SMALL_NET_ASSETS_EOY_AMT",
                     amounts("NET_ASSETS_BOY", "NET_INCOME", "TOT_PLAN_TRANSFERS", prefix="SMALL_")),
        ],
    },
    {
        "label": "Form 5500-SF",
        "file": r"f_5500_sf_\d{4}_[a-z]+\.csv",
        "filer_id": "SF_SPONS_EIN",
        "plan_number": "SF_PLAN_NUM",
        "plan_year_begin": "SF_PLAN_YEAR_BEGIN_DATE",
        "identities": [
            *at_both_year_ends("net assets = assets - liabilities", "NET_ASSETS", ["TOT_ASSETS"], ["TOT_LIABILITIES"],
                               prefix="SF_"),
            identity("total income = sum of income lines", "SF_TOT_INCOME_AMT",
                     amounts("EMPLR_CONTRIB_INCOME", "PARTICIP_CONTRIB_INCOME", "OTH_CONTRIB_RCVD", "OTHER_INCOME",
                             prefix="SF_")),
            identity("total expenses = sum of expense lines", "SF_TOT_EXPENSES_AMT",
                     amounts("TOT_DISTRIB_BNFT", "CORRECTIVE_DEEMED_DISTR", "ADMIN_SRVC_PROVIDERS", "OTH_EXPENSES",
                             prefix="SF_")),
            identity("net income = income - expenses", "SF_NET_INCOME_AMT", ["SF_TOT_INCOME_AMT"], ["SF_TOT_EXPENSES_AMT"]),
            identity("roll-forward: end net assets = start net assets + net income + transfers", "SF_NET_ASSETS_EOY_AMT",
                     amounts("NET_ASSETS_BOY", "NET_INCOME", "TOT_PLAN_TRANSFERS", prefix="SF_")),
        ],
    },
]


def is_blank(row, field):
    return not row[field].strip()


def amount(row, field):
    text = row[field].strip()
    return int(text) if text else 0


def find_file(folder, pattern):
    matches = [p for p in folder.iterdir() if re.fullmatch(pattern, p.name.lower())]
    if len(matches) != 1:
        sys.exit(f"expected one file like {pattern} in {folder}, found {len(matches)}")
    return matches[0]


def main_form_statuses(folder):
    with open(find_file(folder, MAIN_FORM_FILE), newline="", encoding="latin-1") as handle:
        return {row["ACK_ID"]: row["FILING_STATUS"] for row in csv.DictReader(handle)}


def failure(row, rule):
    parts = rule["plus"] + rule["minus"]
    total_blank = is_blank(row, rule["total"])
    parts_blank = all(is_blank(row, field) for field in parts)
    if total_blank and parts_blank:
        return None, False
    stated = amount(row, rule["total"])
    computed = sum(amount(row, f) for f in rule["plus"]) - sum(amount(row, f) for f in rule["minus"])
    if abs(stated - computed) <= TOLERANCE_DOLLARS:
        return None, True
    kind = TOTAL_BLANK if total_blank else PARTS_BLANK if parts_blank else BOTH_FILLED
    return (stated, computed, stated - computed, kind), True


def count_form(folder, form, statuses, fails_writer):
    tallies = {rule["name"]: {"checked": 0, "fails": 0, "big": 0, TOTAL_BLANK: 0, PARTS_BLANK: 0, BOTH_FILLED: 0}
               for rule in form["identities"]}
    filings = {"rows": 0, "any": 0, "any_big": 0, "any_both_filled": 0, "any_both_filled_big": 0,
               PAST_YEAR: 0, PAST_YEAR + ", fails": 0, FORM_YEAR_OR_LATER: 0, FORM_YEAR_OR_LATER + ", fails": 0}
    by_status = {}
    with open(find_file(folder, form["file"]), newline="", encoding="latin-1") as handle:
        for row in csv.DictReader(handle):
            filings["rows"] += 1
            plan_year_begin = row[form["plan_year_begin"]].strip()
            period = PAST_YEAR if plan_year_begin[:4] < FORM_YEAR else FORM_YEAR_OR_LATER
            filings[period] += 1
            status = row.get("FILING_STATUS") or statuses.get(row["ACK_ID"], "no main-form row")
            by_status.setdefault(status, {"rows": 0, "fails": 0})["rows"] += 1
            found = []
            for rule in form["identities"]:
                result, checked = failure(row, rule)
                tally = tallies[rule["name"]]
                tally["checked"] += checked
                if result:
                    stated, computed, gap, kind = result
                    tally["fails"] += 1
                    tally["big"] += abs(gap) > BIG_GAP_DOLLARS
                    tally[kind] += 1
                    found.append((gap, kind))
                    fails_writer.writerow([form["label"], rule["name"], row["ACK_ID"], row[form["filer_id"]],
                                           row[form["plan_number"]], plan_year_begin, status, stated, computed, gap, kind])
            if found:
                filings["any"] += 1
                filings[period + ", fails"] += 1
                by_status[status]["fails"] += 1
                filings["any_big"] += any(abs(gap) > BIG_GAP_DOLLARS for gap, _ in found)
                filled = [gap for gap, kind in found if kind == BOTH_FILLED]
                filings["any_both_filled"] += bool(filled)
                filings["any_both_filled_big"] += any(abs(gap) > BIG_GAP_DOLLARS for gap in filled)
    return tallies, filings, by_status


def share(part, whole):
    return f"{100 * part / whole:.3f}%" if whole else "n/a"


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python3 -I identity_count.py <data folder> <output folder>")
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    header = ["form", "identity", "ack_id", "filer_ein", "plan_number", "plan_year_begin", "filing_status", "stated", "computed", "gap", "kind"]
    lines = [f"ROUGH COUNT PER IDENTITY, not a finding. Tolerance: {TOLERANCE_DOLLARS} dollar. Blank amounts read as zero.",
             "An identity is checked on a filing when its total or any of its parts is filled.",
             f"Columns: checked | fail | share | gap over ${BIG_GAP_DOLLARS:,} | {TOTAL_BLANK} | {PARTS_BLANK} | {BOTH_FILLED}", ""]
    grand, grand_by_status = {}, {}
    statuses = main_form_statuses(folder)
    with open(out / "identity-fails.csv", "w", newline="") as fails_handle:
        fails_writer = csv.writer(fails_handle)
        fails_writer.writerow(header)
        for form in FORMS:
            tallies, filings, by_status = count_form(folder, form, statuses, fails_writer)
            lines.append(f"{form['label']} ({find_file(folder, form['file']).name}): {filings['rows']} filings")
            for name, t in tallies.items():
                lines.append(f"  {name}: {t['checked']} | {t['fails']} | {share(t['fails'], t['checked'])} | {t['big']} | "
                             f"{t[TOTAL_BLANK]} | {t[PARTS_BLANK]} | {t[BOTH_FILLED]}")
            lines.append(f"  filings failing at least one identity: {filings['any']} ({share(filings['any'], filings['rows'])}); "
                         f"with a gap over ${BIG_GAP_DOLLARS:,}: {filings['any_big']} ({share(filings['any_big'], filings['rows'])})")
            lines.append(f"  the same, counting only failures where total and parts are both filled: {filings['any_both_filled']} "
                         f"({share(filings['any_both_filled'], filings['rows'])}); with a gap over ${BIG_GAP_DOLLARS:,}: "
                         f"{filings['any_both_filled_big']} ({share(filings['any_both_filled_big'], filings['rows'])})")
            for period in (FORM_YEAR_OR_LATER, PAST_YEAR):
                lines.append(f"  {period}: {filings[period + ', fails']} of {filings[period]} filings fail at least one identity "
                             f"({share(filings[period + ', fails'], filings[period])})")
            for status, t in sorted(by_status.items()):
                lines.append(f"  filing status {status}: {t['fails']} of {t['rows']} filings fail at least one identity "
                             f"({share(t['fails'], t['rows'])})")
                total = grand_by_status.setdefault(status, {"rows": 0, "fails": 0})
                total["rows"] += t["rows"]
                total["fails"] += t["fails"]
            lines.append("")
            for key, value in filings.items():
                grand[key] = grand.get(key, 0) + value
    lines.append(f"All three: {grand['any']} of {grand['rows']} filings fail at least one identity ({share(grand['any'], grand['rows'])}); "
                 f"with a gap over ${BIG_GAP_DOLLARS:,}: {grand['any_big']} ({share(grand['any_big'], grand['rows'])})")
    lines.append(f"All three, only failures where total and parts are both filled: {grand['any_both_filled']} "
                 f"({share(grand['any_both_filled'], grand['rows'])}); with a gap over ${BIG_GAP_DOLLARS:,}: "
                 f"{grand['any_both_filled_big']} ({share(grand['any_both_filled_big'], grand['rows'])})")
    for period in (FORM_YEAR_OR_LATER, PAST_YEAR):
        lines.append(f"All three, {period}: {grand[period + ', fails']} of {grand[period]} filings fail at least one identity "
                     f"({share(grand[period + ', fails'], grand[period])})")
    for status, t in sorted(grand_by_status.items()):
        lines.append(f"All three, filing status {status}: {t['fails']} of {t['rows']} filings fail at least one identity "
                     f"({share(t['fails'], t['rows'])})")
    (out / "identity-counts.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    shown = {}
    with open(out / "identity-fails.csv", newline="") as fails_handle, \
            open(out / "identity-examples.csv", "w", newline="") as examples_handle:
        examples_writer = csv.writer(examples_handle)
        examples_writer.writerow(header)
        for row in csv.DictReader(fails_handle):
            key = (row["form"], row["identity"])
            if shown.get(key, 0) < EXAMPLES_PER_IDENTITY:
                shown[key] = shown.get(key, 0) + 1
                examples_writer.writerow([row[name] for name in header])


if __name__ == "__main__":
    main()
