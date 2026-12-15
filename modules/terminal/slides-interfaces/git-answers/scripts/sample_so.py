"""Draw the Stack Overflow samples for the git measurement.

Public API, no key, no personal details. Only question ids, creation
dates, tags and accepted-answer ids are stored; owner fields are dropped.
Every call is logged with its URL, time and remaining quota.
"""
import gzip
import json
import random
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta

API = "https://api.stackexchange.com/2.3"
OUT = sys.argv[1]           # output directory (scratch, outside git)
SEED = 20261213
TARGET = 200
LAST_DAY = datetime(2026, 12, 12, tzinfo=timezone.utc)   # last whole day
GUI_TAGS = ["visual-studio", "vs-code", "intellij-idea",
            "atlassian-sourcetree", "github-desktop"]
GUI_TOTAL = 100
LIST_LIMIT = 2500
KEEP = ("question_id", "creation_date", "tags", "accepted_answer_id",
        "is_answered")

log = open(f"{OUT}/calls.log", "a")


def call(path, **params):
    params["site"] = "stackoverflow"
    q = "&".join(f"{k}={v}" for k, v in params.items())
    url = f"{API}{path}?{q}"
    req = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
    try:
        raw = gzip.decompress(raw)
    except OSError:
        pass
    d = json.loads(raw)
    log.write(f"{datetime.now(timezone.utc).isoformat()} GET {path}?{q} "
              f"-> items={len(d.get('items', []))} total={d.get('total')} "
              f"has_more={d.get('has_more')} "
              f"quota={d.get('quota_remaining')}\n")
    log.flush()
    if "error_id" in d:
        sys.exit(f"API error: {d}")
    if d.get("backoff"):
        time.sleep(d["backoff"] + 1)
    time.sleep(0.5)
    return d


def slim(q):
    return {k: q[k] for k in KEEP if k in q}


def questions(tagged, fromdate=None, todate=None):
    """All questions with these tags and an accepted answer."""
    out, page = [], 1
    while True:
        p = dict(tagged=tagged, accepted="True", sort="creation",
                 order="asc", pagesize=100, page=page)
        if fromdate is not None:
            p.update(fromdate=fromdate, todate=todate)
        d = call("/search/advanced", **p)
        out += [slim(q) for q in d["items"]]
        if not d.get("has_more"):
            return out
        page += 1


def total(tagged):
    return call("/search/advanced", tagged=tagged, accepted="True",
                filter="total")["total"]


def day_sample(tagged, target, rng, label):
    first = call("/search/advanced", tagged=tagged, sort="creation",
                 order="asc", pagesize=1)["items"][0]["creation_date"]
    d0 = datetime.fromtimestamp(first, timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0)
    ndays = (LAST_DAY - d0).days + 1
    order = list(range(ndays))
    rng.shuffle(order)
    days, items = [], []
    for k in order:
        start = d0 + timedelta(days=k)
        a = int(start.timestamp())
        qs = questions(tagged, a, a + 86399)
        days.append({"day": start.date().isoformat(), "n": len(qs)})
        for q in qs:
            q["day"] = start.date().isoformat()
        items += qs
        if len(items) >= target:
            break
    return {"label": label, "tagged": tagged,
            "first_question_day": d0.date().isoformat(),
            "last_day": LAST_DAY.date().isoformat(), "days_in_range": ndays,
            "days_drawn": days, "n": len(items), "items": items}


def main():
    rng = random.Random(SEED)
    res = {"seed": SEED, "drawn_at": datetime.now(timezone.utc).isoformat(),
           "git_total_accepted": total("git")}
    res["day_sample"] = day_sample("git", TARGET, rng, "day sample")
    per = GUI_TOTAL // len(GUI_TAGS)
    gui = []
    for t in GUI_TAGS:
        tagged = f"git;{t}"
        n = total(tagged)
        g = {"tagged": tagged, "total_accepted": n, "allocated": per}
        if n <= LIST_LIMIT:
            pop = questions(tagged)
            g["method"] = "listed population, simple random sample"
            g["listed"] = len(pop)
            g["items"] = pop if len(pop) <= per else rng.sample(pop, per)
        else:
            g["method"] = "day sample (population over the listing limit)"
            ds = day_sample(tagged, per, rng, tagged)
            g["days_drawn"] = ds["days_drawn"]
            g["items"] = ds["items"]
        g["taken"] = len(g["items"])
        gui.append(g)
    res["gui_group"] = gui
    json.dump(res, open(f"{OUT}/samples.json", "w"), indent=1)


if __name__ == "__main__":
    main()
