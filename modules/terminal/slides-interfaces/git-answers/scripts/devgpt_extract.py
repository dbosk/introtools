"""Stream one DevGPT snapshot file and keep the git-filter candidates.

Applies filter.md (with its amendments) to each conversation's prompts.
Keeps only URL, source kind, snapshot, date, model, pair index, prompt,
answer (code blocks restored) and detected language; drops Mention,
HTMLContent and every author field. Appends to candidates.jsonl and
writes per-file counts to counts.jsonl.
"""
import json
import re
import sys

import ijson
from langdetect import DetectorFactory, detect

DetectorFactory.seed = 0
path, kind, out = sys.argv[1], sys.argv[2], sys.argv[3]
SNAP = "snapshot_20231012"
URLRE = re.compile(r"https?://\S+|www\.\S+")
A = re.compile(r"\bgit\b|\bgit-[a-z]+\b|\.git(ignore|config|attributes|modules)\b"
               r"|\bversion[- ]control\b|\bmerge conflicts?\b"
               r"|\b(rebase|rebasing|cherry-pick|stash|stashing)\b"
               r"|\bpull requests?\b|\bdetached head\b|\bgh\b", re.I)
B = re.compile(r"\b(github|gitlab|bitbucket|sourcetree|gitkraken|tortoisegit)\b", re.I)
C = re.compile(r"\b(commit|commits|committed|push|pushed|pull|branch|branches|merge"
               r"|merged|clone|cloned|fork|forked|checkout|remote|repo|repository"
               r"|tag|tags)\b", re.I)


def passes(prompt):
    p = URLRE.sub(" ", prompt or "")
    return bool(A.search(p) or (B.search(p) and C.search(p)))


def restore(answer, codes):
    for c in codes or []:
        fence = f"\n```{c.get('Type') or ''}\n{c.get('Content', '')}\n```\n"
        answer = answer.replace(c.get("ReplaceString", "\0"), fence, 1)
    return answer


def lang(t):
    try:
        return detect(t)
    except Exception:
        return "unknown"


counts = {"file": kind, "sources": 0, "sharings": 0, "status200": 0,
          "with_conversations": 0, "pairs": 0, "candidates": 0}
with open(path, "rb") as f, open(f"{out}/candidates.jsonl", "a") as o:
    for s in ijson.items(f, "Sources.item"):
        counts["sources"] += 1
        for cs in s.get("ChatgptSharing") or []:
            counts["sharings"] += 1
            if cs.get("Status") != 200:
                continue
            counts["status200"] += 1
            conv = cs.get("Conversations") or []
            if not conv:
                continue
            counts["with_conversations"] += 1
            counts["pairs"] += len(conv)
            for k, c in enumerate(conv):
                if passes(c.get("Prompt")):
                    counts["candidates"] += 1
                    o.write(json.dumps({
                        "url": cs.get("URL"), "source": kind, "snapshot": SNAP,
                        "date": cs.get("DateOfConversation"),
                        "model": cs.get("Model"), "pair": k,
                        "n_pairs": len(conv), "lang": lang(c.get("Prompt") or ""),
                        "prompt": c.get("Prompt"),
                        "answer": restore(c.get("Answer") or "", c.get("ListOfCode")),
                    }) + "\n")
                    break
with open(f"{out}/counts.jsonl", "a") as o:
    o.write(json.dumps(counts) + "\n")
print(json.dumps(counts))
