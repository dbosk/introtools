"""Fetch questions and accepted answers for the coded SO items.

Keeps only ids, title, bodies (converted to text with code marked) and
dates; owner fields are never stored. Builds the coding sheets, shuffled
with a stated seed, without the sample group.
"""
import html
import importlib.util
import os
import json
import random
import sys
from html.parser import HTMLParser

OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location(
    "s", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_so.py"))
m = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0], OUT]
spec.loader.exec_module(m)
SHUFFLE_SEED = 20261218
QMAX = 1500          # question body is context only: cut at this length
BATCH = 50


class Text(HTMLParser):
    """HTML to plain text: <pre> fenced, <code> in backticks, links kept."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.pre, self.href = [], 0, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "pre":
            self.pre += 1
            self.out.append("\n```\n")
        elif tag == "code" and not self.pre:
            self.out.append("`")
        elif tag == "a":
            self.href.append(a.get("href", ""))
        elif tag == "img":
            self.out.append(f"[image: {a.get('alt', '')}]")
        elif tag == "kbd":
            self.out.append("[key:")
        elif tag in ("p", "br", "li", "h1", "h2", "h3", "blockquote", "hr"):
            self.out.append("\n- " if tag == "li" else "\n")

    def handle_endtag(self, tag):
        if tag == "pre":
            self.pre -= 1
            self.out.append("\n```\n")
        elif tag == "code" and not self.pre:
            self.out.append("`")
        elif tag == "a" and self.href:
            h = self.href.pop()
            if h:
                self.out.append(f" <{h}>")
        elif tag == "kbd":
            self.out.append("]")

    def handle_data(self, data):
        self.out.append(data)


def text(h):
    p = Text()
    p.feed(h or "")
    s = "".join(p.out)
    while "\n\n\n" in s:
        s = s.replace("\n\n\n", "\n\n")
    return s.strip()


def fetch(path, ids):
    got = {}
    for i in range(0, len(ids), 100):
        chunk = ";".join(str(x) for x in ids[i:i + 100])
        d = m.call(f"{path}/{chunk}", filter="withbody", pagesize=100)
        for it in d["items"]:
            it.pop("owner", None)
            got[it.get("answer_id") or it["question_id"]] = it
    return got


def main():
    d = json.load(open(f"{OUT}/samples.json"))
    items = [dict(q, group="day") for q in d["day_sample"]["items"]]
    for g in d["gui_group"]:
        items += [dict(q, group=g["tagged"]) for q in g["items"]]
    qs = fetch("/questions", [q["question_id"] for q in items])
    ans = fetch("/answers", [q["accepted_answer_id"] for q in items])
    rng = random.Random(SHUFFLE_SEED)
    rng.shuffle(items)
    key, recs = [], []
    for n, q in enumerate(items, 1):
        iid = f"S{n:03d}"
        qq, a = qs.get(q["question_id"]), ans.get(q["accepted_answer_id"])
        key.append({"item": iid, "question_id": q["question_id"],
                    "answer_id": q["accepted_answer_id"], "group": q["group"],
                    "day": q.get("day"), "stratum": q.get("stratum"),
                    "creation_date": q["creation_date"],
                    "fetched": bool(qq and a)})
        qb = text(qq["body"]) if qq else "(question not returned)"
        if len(qb) > QMAX:
            qb = qb[:QMAX] + " [… question cut for length]"
        recs.append({"item": iid,
                     "title": html.unescape(qq["title"]) if qq else "",
                     "question": qb,
                     "answer": text(a["body"]) if a else "(answer not returned)"})
    json.dump(key, open(f"{OUT}/key.json", "w"), indent=1)
    json.dump(recs, open(f"{OUT}/items.json", "w"), indent=1)
    for b in range(0, len(recs), BATCH):
        with open(f"{OUT}/sheet-{b // BATCH + 1:02d}.md", "w") as f:
            for r in recs[b:b + BATCH]:
                f.write(f"===== ITEM {r['item']} =====\nTITLE: {r['title']}\n"
                        f"QUESTION (context only):\n{r['question']}\n\n"
                        f"ACCEPTED ANSWER (code this):\n{r['answer']}\n\n")
    print(len(recs), "items;", sum(not k["fetched"] for k in key), "missing")


if __name__ == "__main__":
    main()
