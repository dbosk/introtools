"""Extra days in the thin strata, and the strata's population totals."""
import importlib.util
import os
import json
import random
import sys
from datetime import datetime, timezone, timedelta

OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location(
    "s", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_so.py"))
m = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0], OUT]
spec.loader.exec_module(m)

U = timezone.utc
STRATA = {
    "<=2012": (datetime(2008, 8, 3, tzinfo=U), datetime(2012, 12, 31, tzinfo=U)),
    "2013-17": (datetime(2013, 1, 1, tzinfo=U), datetime(2017, 12, 31, tzinfo=U)),
    "2018-22": (datetime(2018, 1, 1, tzinfo=U), datetime(2022, 12, 31, tzinfo=U)),
    "2023-": (datetime(2023, 1, 1, tzinfo=U), datetime(2026, 12, 12, tzinfo=U)),
}
BOOST = {"<=2012": 20261215, "2023-": 20261216}
MIN = 50


def stratum(day):
    d = datetime.fromisoformat(day).replace(tzinfo=U)
    for h, (a, b) in STRATA.items():
        if a <= d <= b:
            return h


def main():
    d = json.load(open(f"{OUT}/samples.json"))
    ds = d["day_sample"]
    for x in ds["days_drawn"]:
        x["stratum"], x["draw"] = stratum(x["day"]), "first (seed 20261213)"
    for q in ds["items"]:
        q["stratum"] = stratum(q["day"])
    drawn = {x["day"] for x in ds["days_drawn"]}
    totals = {}
    for h, (a, b) in STRATA.items():
        totals[h] = m.call("/search/advanced", tagged="git", accepted="True",
                           filter="total", fromdate=int(a.timestamp()),
                           todate=int(b.timestamp()) + 86399)["total"]
    for h, seed in BOOST.items():
        a, b = STRATA[h]
        days = [a + timedelta(days=k) for k in range((b - a).days + 1)]
        days = [x for x in days if x.date().isoformat() not in drawn]
        random.Random(seed).shuffle(days)
        n = sum(1 for q in ds["items"] if q["stratum"] == h)
        for start in days:
            if n >= MIN:
                break
            t = int(start.timestamp())
            qs = m.questions("git", t, t + 86399)
            day = start.date().isoformat()
            ds["days_drawn"].append({"day": day, "n": len(qs), "stratum": h,
                                     "draw": f"boost (seed {seed})"})
            for q in qs:
                q["day"], q["stratum"] = day, h
            ds["items"] += qs
            n += len(qs)
    ds["n"] = len(ds["items"])
    ds["strata"] = {h: {"from": a.date().isoformat(), "to": b.date().isoformat(),
                        "population_total": totals[h],
                        "days": sum(1 for x in ds["days_drawn"] if x["stratum"] == h),
                        "questions": sum(1 for q in ds["items"] if q["stratum"] == h)}
                    for h, (a, b) in STRATA.items()}
    json.dump(d, open(f"{OUT}/samples.json", "w"), indent=1)
    print(json.dumps(ds["strata"], indent=1))


if __name__ == "__main__":
    main()
