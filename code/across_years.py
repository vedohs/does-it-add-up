"""Rough count of Form 5500 filings (Schedule H, Schedule I, 5500-SF) whose opening total assets or net assets differ by more than one dollar from the closing figure of the same plan's filing for the plan year that ended the day before; run as: python3 -I across_years.py <this year's folder> <last year's folder> <output folder>."""

import csv
import datetime
import re
import sys
from pathlib import Path

TOLERANCE_DOLLARS = 1
BIG_GAP_DOLLARS = 1000
EXAMPLES_PER_GROUP = 10

OPENING_BLANK = "opening blank, last closing filled"
CLOSING_BLANK = "opening filled, last closing blank"
BOTH_FILLED = "both filled, disagree"

FORMS = [
    {"label": "Schedule H", "file": r"f_sch_h_\d{4}_[a-z]+\.csv", "ein": "SCH_H_EIN", "plan_number": "SCH_H_PN",
     "begin": "SCH_H_PLAN_YEAR_BEGIN_DATE", "end": "SCH_H_TAX_PRD", "prefix": ""},
    {"label": "Schedule I", "file": r"f_sch_i_\d{4}_[a-z]+\.csv", "ein": "SCH_I_EIN", "plan_number": "SCH_I_PLAN_NUM",
     "begin": "SCH_I_PLAN_YEAR_BEGIN_DATE", "end": "SCH_I_TAX_PRD", "prefix": "SMALL_"},
    {"label": "Form 5500-SF", "file": r"f_5500_sf_\d{4}_[a-z]+\.csv", "ein": "SF_SPONS_EIN", "plan_number": "SF_PLAN_NUM",
     "begin": "SF_PLAN_YEAR_BEGIN_DATE", "end": "SF_TAX_PRD", "prefix": "SF_"},
]
MEASURES = {"total assets": "TOT_ASSETS", "net assets": "NET_ASSETS"}


def find_file(folder, pattern):
    matches = [p for p in folder.iterdir() if re.fullmatch(pattern, p.name.lower())]
    if len(matches) != 1:
        sys.exit(f"expected one file like {pattern} in {folder}, found {len(matches)}")
    return matches[0]


def day(text):
    try:
        return datetime.date.fromisoformat(text.strip())
    except ValueError:
        return None


def rows(folder, form):
    with open(find_file(folder, form["file"]), newline="", encoding="latin-1") as handle:
        yield from csv.DictReader(handle)


def closing_figures(folder):
    by_plan_and_year_end = {}
    for form in FORMS:
        for row in rows(folder, form):
            key = (row[form["ein"]], row[form["plan_number"]], day(row[form["end"]]))
            figures = {name: row[f"{form['prefix']}{field}_EOY_AMT"].strip() for name, field in MEASURES.items()}
            by_plan_and_year_end.setdefault(key, []).append((form["label"], row["ACK_ID"], figures))
    return by_plan_and_year_end


def share(part, whole):
    return f"{100 * part / whole:.3f}%" if whole else "n/a"


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: python3 -I across_years.py <this year's folder> <last year's folder> <output folder>")
    this_year, last_year, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    last = closing_figures(last_year)
    header = ["form", "measure", "ack_id", "filer_ein", "plan_number", "plan_year_begin", "last_year_form", "last_year_ack_id",
              "opening", "last_closing", "gap", "kind"]
    lines = [f"ROUGH COUNT ACROSS YEARS, not a finding. Tolerance: {TOLERANCE_DOLLARS} dollar. Blank amounts read as zero.",
             "A filing is paired with the filing in last year's folder that has the same sponsor tax id and plan number",
             "and a plan year ending the day before this one begins. Both blank counts as agreement.", ""]
    grand = {}
    shown = {}
    with open(out / "across-years-fails.csv", "w", newline="") as fails_handle, \
            open(out / "across-years-examples.csv", "w", newline="") as examples_handle:
        fails_writer, examples_writer = csv.writer(fails_handle), csv.writer(examples_handle)
        fails_writer.writerow(header)
        examples_writer.writerow(header)
        for form in FORMS:
            tally = {"rows": 0, "no begin date": 0, "no filing last year": 0, "several filings last year": 0, "paired": 0,
                     "paired, other form last year": 0, "any": 0, "any_big": 0}
            for name in MEASURES:
                tally.update({name: 0, name + ", big": 0, name + OPENING_BLANK: 0, name + CLOSING_BLANK: 0, name + BOTH_FILLED: 0})
            for row in rows(this_year, form):
                tally["rows"] += 1
                begin = day(row[form["begin"]])
                if begin is None:
                    tally["no begin date"] += 1
                    continue
                found = last.get((row[form["ein"]], row[form["plan_number"]], begin - datetime.timedelta(days=1)), [])
                if len(found) != 1:
                    tally["several filings last year" if found else "no filing last year"] += 1
                    continue
                last_form, last_ack_id, last_figures = found[0]
                tally["paired"] += 1
                tally["paired, other form last year"] += last_form != form["label"]
                gaps = []
                for name, field in MEASURES.items():
                    opening, closing = row[f"{form['prefix']}{field}_BOY_AMT"].strip(), last_figures[name]
                    gap = int(opening or 0) - int(closing or 0)
                    if abs(gap) <= TOLERANCE_DOLLARS:
                        continue
                    kind = OPENING_BLANK if not opening else CLOSING_BLANK if not closing else BOTH_FILLED
                    tally[name] += 1
                    tally[name + ", big"] += abs(gap) > BIG_GAP_DOLLARS
                    tally[name + kind] += 1
                    gaps.append(gap)
                    record = [form["label"], name, row["ACK_ID"], row[form["ein"]], row[form["plan_number"]], row[form["begin"]],
                              last_form, last_ack_id, opening, closing, gap, kind]
                    fails_writer.writerow(record)
                    if shown.get((form["label"], name), 0) < EXAMPLES_PER_GROUP:
                        shown[(form["label"], name)] = shown.get((form["label"], name), 0) + 1
                        examples_writer.writerow(record)
                tally["any"] += bool(gaps)
                tally["any_big"] += any(abs(gap) > BIG_GAP_DOLLARS for gap in gaps)
            lines.append(f"{form['label']} ({find_file(this_year, form['file']).name}): {tally['rows']} filings")
            lines.append(f"  paired with one filing last year: {tally['paired']} ({share(tally['paired'], tally['rows'])}); "
                         f"of these, last year on another form: {tally['paired, other form last year']}")
            lines.append(f"  not paired: no filing last year {tally['no filing last year']}, several filings last year "
                         f"{tally['several filings last year']}, unreadable begin date {tally['no begin date']}")
            for name in MEASURES:
                lines.append(f"  opening {name} differ from last closing: {tally[name]} of {tally['paired']} "
                             f"({share(tally[name], tally['paired'])}); gap over ${BIG_GAP_DOLLARS:,}: {tally[name + ', big']} "
                             f"({share(tally[name + ', big'], tally['paired'])}); {OPENING_BLANK}: {tally[name + OPENING_BLANK]}; "
                             f"{CLOSING_BLANK}: {tally[name + CLOSING_BLANK]}; {BOTH_FILLED}: {tally[name + BOTH_FILLED]}")
            lines.append(f"  either measure differs: {tally['any']} ({share(tally['any'], tally['paired'])}); "
                         f"gap over ${BIG_GAP_DOLLARS:,}: {tally['any_big']} ({share(tally['any_big'], tally['paired'])})")
            lines.append("")
            for key, value in tally.items():
                grand[key] = grand.get(key, 0) + value
    lines.append(f"All three: {grand['paired']} of {grand['rows']} filings paired ({share(grand['paired'], grand['rows'])})")
    for name in MEASURES:
        lines.append(f"All three, opening {name} differ from last closing: {grand[name]} ({share(grand[name], grand['paired'])}); "
                     f"gap over ${BIG_GAP_DOLLARS:,}: {grand[name + ', big']} ({share(grand[name + ', big'], grand['paired'])}); "
                     f"{BOTH_FILLED}: {grand[name + BOTH_FILLED]}")
    lines.append(f"All three, either measure differs: {grand['any']} ({share(grand['any'], grand['paired'])}); "
                 f"gap over ${BIG_GAP_DOLLARS:,}: {grand['any_big']} ({share(grand['any_big'], grand['paired'])})")
    (out / "across-years-counts.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
