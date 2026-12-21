import pandas as pd

def clean(raw):
    df = raw.copy()
    dup = df.duplicated()                      # exact duplicate, first copy thakbe
    duplicates = df[dup]
    df = df[~dup].copy()
    df["category"] = df["category"].str.strip().str.title()
    bad_date = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce").isna()
    no_price = pd.to_numeric(df["unit_price"], errors="coerce").isna()
    df["reason"] = ""
    df.loc[bad_date, "reason"] += "invalid_date;"
    df.loc[no_price, "reason"] += "missing_unit_price;"
    bad = df[df["reason"] != ""]               # quarantine
    good = df[df["reason"] == ""].drop(columns="reason").copy()
    price = pd.to_numeric(good["unit_price"])
    qty = pd.to_numeric(good["quantity"])
    good["revenue"] = (qty * price).where(good["returned"].astype(int) == 0, 0)
    return good, bad, duplicates

raw = pd.read_csv("retail-sales-raw.csv")
good, bad, duplicates = clean(raw)
good.to_csv("retail-sales-clean.csv", index=False)
bad.to_csv("quarantine.csv", index=False)

log = pd.DataFrame([
    ["raw rows", len(raw)],
    ["exact duplicates removed", len(duplicates)],
    ["quarantined rows", len(bad)],
    ["- with invalid date", bad["reason"].str.contains("invalid_date").sum()],
    ["- with missing unit_price", bad["reason"].str.contains("missing_unit_price").sum()],
    ["accepted rows", len(good)],
    ["duplicate order_id left in accepted", good["order_id"].duplicated().sum()],
], columns=["check", "count"])
log.to_csv("quality_log.csv", index=False)
print(log.to_string(index=False))

# ---------- tests ----------
def counts(data):
    g, b, d = clean(data)
    return f"accepted={len(g)} quarantined={len(b)} duplicates={len(d)}"

cols = list(raw.columns)
ok = ["T-1", "2026-01-10", "North", "Office", 2, 100, 60, 0]   # synthetic
tests = [
    ["Normal case (synthetic row)", pd.DataFrame([ok], columns=cols), "accepted=1 quarantined=0 duplicates=0"],
    ["Empty input", pd.DataFrame(columns=cols, dtype=str), "accepted=0 quarantined=0 duplicates=0"],
    ["Invalid date 2026-02-30 (synthetic)", pd.DataFrame([["T-2", "2026-02-30"] + ok[2:]], columns=cols), "accepted=0 quarantined=1 duplicates=0"],
    ["Missing unit_price (synthetic)", pd.DataFrame([ok[:5] + [None] + ok[6:]], columns=cols), "accepted=0 quarantined=1 duplicates=0"],
    ["Exact duplicate (synthetic)", pd.DataFrame([ok, ok], columns=cols), "accepted=1 quarantined=0 duplicates=1"],
]
rows = []
for name, data, expected in tests:
    observed = counts(data)
    tid = f"T{len(rows) + 1:02d}"
    result = "PASS" if expected == observed else "FAIL"
    rows.append([tid, name, expected, observed, result, "terminal.png"])
total = len(good) + len(bad) + len(duplicates)
rows.append(["T06", "Reconciliation on raw file", len(raw), total,
             "PASS" if total == len(raw) else "FAIL", "quality_log.csv"])
val = pd.DataFrame(rows, columns=["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
val.to_csv("validation.csv", index=False)
print(val.to_string(index=False))