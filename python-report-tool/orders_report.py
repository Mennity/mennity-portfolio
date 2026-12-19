#!/usr/bin/env python3
"""orders_report.py — turn a messy orders CSV into a cleaned dataset + summary report.

Pure Python standard library: no pip installs, no network, runs on Python 3.8+.

Pipeline (logged as [1/5] .. [5/5]):
  [1/5] Load      read the raw CSV, strip whitespace, count rows
  [2/5] Dedupe    drop exact duplicate rows, then repeated order ids (keep first)
  [3/5] Validate  emails, amounts, required fields, dates; bad rows -> rejected file
  [4/5] Normalize dates (ISO / US / EU) to ISO-8601, unify region spelling
  [5/5] Aggregate revenue by region / product / customer, write all outputs

Outputs (written to --outdir, default: the input file's directory):
  cleaned_orders.csv   the deduped, validated, normalized rows
  rejected_rows.csv    the rows that failed validation, with an "issues" column
  report.txt           human-readable summary with ASCII bars

Usage:
  python orders_report.py sample_orders.csv
  python orders_report.py data.csv --outdir out --top 5
"""

import argparse
import csv
import os
import re
import sys
from collections import Counter, OrderedDict
from datetime import date, datetime, timezone, timedelta

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
REGION_ALIASES = {"cn": "China", "chinese": "China", "usa": "US", "u.s.": "US", "england": "UK"}
REQUIRED = ("order_id", "customer", "email", "region", "product", "amount", "order_date")
COLUMNS = list(REQUIRED)


def log(line):
    print(line)


def parse_date(raw):
    """Return (iso_string, format_label) or raise ValueError.

    Accepts ISO (2026-01-04), US slash (01/06/2026) and EU dotted (15.01.2026).
    Ambiguous pairs (both parts <= 12) are assumed month-first (US), which the
    log reports explicitly.
    """
    s = raw.strip()
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        y, mo, d = map(int, m.groups())
        return date(y, mo, d).isoformat(), "ISO"
    m = re.fullmatch(r"(\d{1,2})([/.\-])(\d{1,2})\2(\d{4})", s)
    if m:
        a, sep, b, y = m.groups()
        a, b, y = int(a), int(b), int(y)
        if a <= 12 and b <= 12:
            mo, d = a, b
            label = "US (assumed month-first)"
        elif a > 12:
            d, mo = a, b
            label = "EU (day-first)"
        else:
            mo, d = a, b
            label = "US (assumed month-first)"
        return date(y, mo, d).isoformat(), label
    m = re.fullmatch(r"(\d{1,2})[/.\-](\d{4})[/.\-](\d{1,2})", s)  # d/m/yyyy
    if m:
        d, y, mo = map(int, m.groups())
        return date(y, mo, d).isoformat(), "day-first"
    raise ValueError("unrecognized date format")


def clean_region(raw):
    """Unify region spelling; return (value, was_unified).

    Known aliases map to canonical names (cn -> China). Short all-caps codes
    (US, KR, UK, TW) are kept as-is; other values are title-cased.
    """
    s = re.sub(r"\s+", " ", raw.strip())
    low = s.casefold()
    if low in REGION_ALIASES:
        return REGION_ALIASES[low], REGION_ALIASES[low] != s
    if s.isupper() and len(s) <= 4:
        return s, False
    v = s.title()
    return v, v != s


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("input", help="raw orders CSV with columns: " + ",".join(COLUMNS))
    ap.add_argument("--outdir", help="output directory (default: input file's directory)")
    ap.add_argument("--top", type=int, default=5, help="top-N lists in the report (default 5)")
    args = ap.parse_args()

    in_path = os.path.abspath(args.input)
    if not os.path.isfile(in_path):
        print("error: input file not found: %s" % in_path, file=sys.stderr)
        return 2
    outdir = os.path.abspath(args.outdir) if args.outdir else os.path.dirname(in_path)
    os.makedirs(outdir, exist_ok=True)

    log("[1/5] Load       reading %s" % os.path.basename(in_path))
    with open(in_path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            print("error: input is missing column(s): %s" % ", ".join(missing), file=sys.stderr)
            return 2
        rows = [{k: (v or "").strip() for k, v in r.items() if k in COLUMNS} for r in reader]
    raw_count = len(rows)
    log("         raw rows: %d" % raw_count)

    log("[2/5] Dedupe     exact duplicates + repeated order ids (keep first)")
    seen_exact, deduped = set(), []
    exact_dups = 0
    for r in rows:
        key = tuple(r[c] for c in COLUMNS)
        if key in seen_exact:
            exact_dups += 1
            continue
        seen_exact.add(key)
        deduped.append(r)
    seen_ids, candidates = set(), []
    dup_ids = 0
    for r in deduped:
        if r["order_id"] in seen_ids:
            dup_ids += 1
            continue
        seen_ids.add(r["order_id"])
        candidates.append(r)
    log("         exact duplicates removed: %d, repeated order ids kept-first: %d" % (exact_dups, dup_ids))

    log("[3/5] Validate   emails, amounts, required fields, dates")
    accepted, rejected = [], []
    issue_counter = Counter()
    for r in candidates:
        issues = []
        for c in ("order_id", "customer", "email", "product", "amount", "order_date"):
            if not r[c]:
                issues.append("missing %s" % c)
        if r["email"] and not EMAIL_RE.match(r["email"]):
            issues.append("invalid email")
        if r["amount"]:
            try:
                amt = float(r["amount"])
                if amt <= 0:
                    issues.append("non-positive amount")
            except ValueError:
                issues.append("non-numeric amount")
        if r["order_date"]:
            try:
                parse_date(r["order_date"])
            except ValueError:
                issues.append("undatable order_date")
        if issues:
            r["issues"] = "; ".join(issues)
            rejected.append(r)
            for i in issues:
                issue_counter[i] += 1
        else:
            accepted.append(r)
    log("         rejected: %d (%s)" % (len(rejected), ", ".join("%dx %s" % (n, i) for i, n in issue_counter.items()) or "none"))

    log("[4/5] Normalize  dates to ISO-8601, unify region spelling")
    fmt_counter, region_fixes = Counter(), 0
    for r in accepted:
        iso, label = parse_date(r["order_date"])
        r["order_date"], r["_amount"] = iso, float(r["amount"])
        r["email"] = r["email"].lower()
        r["region"], unified = clean_region(r["region"])
        if not r["region"]:
            r["region"] = "Unknown"
        if unified:
            region_fixes += 1
        fmt_counter[label] += 1
    log("         date formats seen: %s, regions unified: %d"
        % (", ".join("%sx %s" % (n, k) for k, n in fmt_counter.most_common()), region_fixes))

    log("[5/5] Aggregate  writing cleaned_orders.csv, rejected_rows.csv, report.txt")
    cleaned_path = os.path.join(outdir, "cleaned_orders.csv")
    rejected_path = os.path.join(outdir, "rejected_rows.csv")
    report_path = os.path.join(outdir, "report.txt")

    with open(cleaned_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        for r in sorted(accepted, key=lambda x: x["order_id"]):
            w.writerow({c: (("%.2f" % r["_amount"]) if c == "amount" else r[c]) for c in COLUMNS})
    if rejected:
        with open(rejected_path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLUMNS + ["issues"])
            w.writeheader()
            for r in rejected:
                w.writerow({c: r[c] for c in COLUMNS + ["issues"]})

    total = sum(r["_amount"] for r in accepted)
    dates = sorted(r["order_date"] for r in accepted)
    by_region = OrderedDict()
    for r in accepted:
        by_region[r["region"]] = by_region.get(r["region"], 0) + r["_amount"]
    by_product = Counter()
    by_customer = Counter()
    for r in accepted:
        by_product[r["product"]] += r["_amount"]
        by_customer[r["customer"]] += r["_amount"]

    def bar(value, scale, width=24):
        if scale <= 0:
            return ""
        n = int(round(width * value / scale))
        return "#" * n

    now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S (UTC+8)")
    lines = []
    lines.append("ORDERS REPORT — generated %s" % now)
    lines.append("Input : %s (%d raw rows)" % (os.path.basename(in_path), raw_count))
    lines.append("=" * 62)
    lines.append("")
    lines.append("SUMMARY")
    lines.append("  Orders accepted : %d" % len(accepted))
    lines.append("  Total revenue   : %.2f" % total)
    lines.append("  Average order   : %.2f" % (total / len(accepted) if accepted else 0.0))
    lines.append("  Date range      : %s .. %s" % (dates[0], dates[-1]) if dates else "  Date range      : n/a")
    lines.append("")
    for title, series in (("REVENUE BY REGION", by_region), ("TOP PRODUCTS", by_product), ("TOP CUSTOMERS", by_customer)):
        lines.append("%s (top %d)" % (title, args.top))
        scale = max(series.values(), default=0)
        for name, val in sorted(series.items(), key=lambda kv: -kv[1])[: args.top]:
            cnt = sum(1 for r in accepted if (r["region"] if "REGION" in title else r["product" if "PRODUCTS" in title else "customer"]) == name)
            lines.append("  %-22s %10.2f  (%d orders)  %s" % (name, val, cnt, bar(val, scale)))
        lines.append("")
    lines.append("DATA QUALITY")
    lines.append("  raw rows                : %d" % raw_count)
    lines.append("  exact duplicates removed: %d" % exact_dups)
    lines.append("  repeated order ids      : %d" % dup_ids)
    lines.append("  rejected rows           : %d" % len(rejected))
    for issue, n in issue_counter.most_common():
        lines.append("    - %dx %s" % (n, issue))
    lines.append("  accepted rows           : %d" % len(accepted))
    lines.append("  date formats normalized : %s" % (", ".join("%dx %s" % (n, k) for k, n in fmt_counter.most_common()) or "none"))
    lines.append("")
    lines.append("Outputs")
    lines.append("  %s  (%d rows)" % (cleaned_path, len(accepted)))
    lines.append("  %s  (%d rows)" % (rejected_path, len(rejected)))
    with open(report_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    log("Done - 5/5 steps OK. Report written to %s" % report_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
