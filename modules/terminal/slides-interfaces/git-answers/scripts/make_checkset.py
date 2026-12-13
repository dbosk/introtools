"""Write the durable 30-item check-set sheet, its key and the DevGPT copy.

Usage: python3 -I make_checkset.py SO_DIR DEVGPT_OUT_DIR PLANS_GIT_DIR

SO_DIR holds items.json, key.json and checkset.json from the Stack
Overflow run; DEVGPT_OUT_DIR holds items.json, key.json and
s0-final.json. The items are shuffled with SHEET_SEED and then get
neutral ids K01-K30 in the shuffled order, so that neither the order nor
the id gives the group or the source id away. The key records the seed
and each item's place in the check set's draw order.
"""
import json
import random
import sys

sys.path.insert(0, sys.argv[3])
from scrub import scrub  # noqa: E402

SEP = "\n\u241e\n"  # a record separator no text contains
SHEET_SEED = 20261220

so_dir, dg_dir, out = sys.argv[1:4]
so = {x["item"]: x for x in json.load(open(f"{so_dir}/items.json"))}
so_key = {k["question_id"]: k for k in json.load(open(f"{so_dir}/key.json"))}
cs = json.load(open(f"{so_dir}/checkset.json"))
dg = {x["item"]: x for x in json.load(open(f"{dg_dir}/items.json"))}
dg_key = {k["item"]: k for k in json.load(open(f"{dg_dir}/key.json"))}
s0 = json.load(open(f"{dg_dir}/s0-final.json"))


def clip(p, head=2000, tail=1000):
    if len(p) <= head + tail + 50:
        return p
    return (p[:head] + f"\n[... {len(p) - head - tail} characters of the "
            "prompt left out ...]\n" + p[-tail:])


codebook = open(f"{out}/codebook.md").read().split("\n")


def section(start, stop=None):
    i = next(n for n, l in enumerate(codebook) if l.startswith(start))
    j = next((n for n, l in enumerate(codebook) if n > i and l.startswith("## ")),
             len(codebook))
    return "\n".join(codebook[i:j]).rstrip()


rules = "\n\n".join([
    section("## Step 0"),
    section("## The attributes"),
    section("## Categories").split("\nThe headline figure")[0],
    section("## Decision rules"),
    "## Flag X (Islam's wording)\n\n" + section("## Amendments").split(
        "5. **Comparability with Islam: flag X.**")[1].split("6. **Stack")[0]
    .strip().replace("\n   ", "\n"),
    "## Step 0, third value\n\nmsg: the prompt's only git request is to "
    "write text for git, such as a commit message, a pull-request "
    "description or release notes, without asking how to do anything in "
    "git. Items with msg are still coded for C to L.",
])

items, key, nscrub = [], [], 0
drawn = ([("so", q) for q in cs["day_sample"] + cs["gui_group"]]
         + [("dg", i) for i in cs["devgpt"]])
order = list(enumerate(drawn, 1))
random.Random(SHEET_SEED).shuffle(order)
for n, (draw_index, (kind, ref)) in enumerate(order, 1):
    kid = f"K{n:02d}"
    if kind == "so":
        k = so_key[ref]
        x = so[k["item"]]
        joint, n1 = scrub(x["title"] + SEP + x["question"] + SEP + x["answer"])
        title, ctx, ans = joint.split(SEP)
        n2 = n3 = 0
        nscrub += n1 + n2 + n3
        items.append((kid, f"TITLE: {title}\n\nQUESTION (context only; cut "
                      f"at 1,500 characters as the agents saw it):\n{ctx}",
                      "ACCEPTED ANSWER (code this)", ans, False))
        key.append({"item": kid, "group": "so-day" if k["group"] == "day"
                    else "so-gui", "gui_tags": None if k["group"] == "day"
                    else k["group"], "stratum": k["stratum"],
                    "question_id": k["question_id"],
                    "answer_id": k["answer_id"], "agent_item": k["item"],
                    "draw_index": draw_index})
    else:
        x, k = dg[ref], dg_key[ref]
        joint, n1 = scrub(clip(x["prompt"]) + SEP + x["answer"])
        ctx, ans = joint.split(SEP)
        n2 = 0
        nscrub += n1 + n2
        items.append((kid, "PROMPT TO CHATGPT (context; a long prompt is "
                      f"shown as the agents saw it):\n{ctx}",
                      "CHATGPT'S ANSWER (code this)", ans, True))
        key.append({"item": kid, "group": "devgpt", "url": k["url"],
                    "sources": k["sources"], "snapshot": k["snapshot"],
                    "pair": k["pair"], "agent_item": ref,
                    "agent_step0": s0[ref], "draw_index": draw_index})

with open(f"{out}/checkset-sheet.md", "w") as f:
    f.write("# Check set: 30 answers to git questions, for hand coding\n\n"
            "Code each item's answer by the rules below, without looking at "
            "any other coding. Fill in the CODE line under each item: S0 "
            "(yes, msg or no) only for an item that shows a prompt to "
            "ChatGPT; C, G, X, L, F as 0 or 1; K as git, shell, both or - "
            "(only when C = 1). In the texts, ``` fences mark code blocks, "
            "`backticks` inline code, <url> a link, [key:...] a keyboard "
            "key and [image: ...] an image. Personal names, e-mail "
            "addresses and user names are replaced by [name], [email], "
            "[user] or [owner].\n\n# Rules\n\n"
            + rules.replace("\n## ", "\n### ").replace("## ", "### ", 1)
            + "\n\n# Items\n")
    for kid, ctx, alabel, ans, is_dg in items:
        line = ("CODE: S0=___  C=_  G=_  X=_  L=_  F=_  K=____" if is_dg
                else "CODE: C=_  G=_  X=_  L=_  F=_  K=____")
        f.write(f"\n## {kid}\n\n{ctx}\n\n{alabel}:\n{ans}\n\n{line}\n")
json.dump({"sheet_seed": SHEET_SEED, "draw_seed": cs["seed"],
           "order": "items drawn with draw_seed (10 per group, day sample, "
           "GUI group, DevGPT; draw_index 1-30), then shuffled with "
           "random.Random(sheet_seed).shuffle and numbered K01-K30 in the "
           "shuffled order", "items": key},
          open(f"{out}/checkset-key.json", "w"), indent=1)

copy, ncopy = [], 0
for i in sorted(s0):
    if s0[i] == "no":
        continue
    joint, c = scrub(dg[i]["prompt"] + SEP + dg[i]["answer"])
    ncopy += c
    p, a = [(t, 0) for t in joint.split(SEP)]
    k = dg_key[i]
    copy.append({"item": i, "step0": s0[i], "url": k["url"],
                 "sources": k["sources"], "snapshot": k["snapshot"],
                 "date": k["date"], "model": k["model"], "pair": k["pair"],
                 "n_pairs": k["n_pairs"], "lang": k["lang"],
                 "prompt": p[0], "answer": a[0]})
json.dump(copy, open(f"{out}/devgpt/coded-texts.json", "w"), indent=1)
print(f"sheet: {len(items)} items, {nscrub} replacements; "
      f"devgpt copy: {len(copy)} items, {ncopy} replacements")
