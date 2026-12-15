# Commands in the answers to questions about git: data and scripts

This directory holds the data behind Appendix F of the notes ("How often
do the answers to questions about git contain a command to type?"). It
holds the scripts, the seeds, the identifiers of the questions, answers
and conversations, and every code the coders gave.

It does not hold the text of any answer or prompt, and no username was
ever stored. Stack Overflow answers are identified by post id only. The
coders' reasons quoted the answers, so the REASON column of every coding
file is blanked to `-`.

## Design documents

All were written before any answer was read. The amendments are dated
inside them.

- `codebook.md`: the unit, step 0, the attributes C, G, X, L, F and K,
  the derived category CAT, the 14 decision rules, and amendments 1 to 8.
  These include the stratified day design and the third step-0 value,
  msg.
- `filter.md`: the DevGPT prompt filter.
- `coder-brief.md`, `step0-brief.md`: the briefs that the coder agents
  were given.

## Stack Overflow (`so/`)

- `samples.json`: the day sample and the GUI group. For each, the seeds,
  the days drawn (with stratum and draw), the population totals, and per
  question its id, creation date, tags and accepted-answer id.
- `key.json`: the item ids (S001 to S414) mapped to question and answer
  ids. The items are in the shuffled order of the coding (seed 20261218).
- `calls.log`: every call to the public Stack Exchange API. No key was
  used and no personal details were sent.
- `A-all.tsv`, `B-all.tsv`: the blind codes of coders A and B, one row per
  item: `ITEM C G X L F K CAT REASON CONFIDENCE`.
- `adjudicate.ids`, `T-adjudicated.tsv`: the items on which A and B
  differed, and the third coder's codes for them.
- `final-codes.json`: the final code of every item, with its source
  (agreed or third coder).
- `checkset.json`: the 30-item check set (seed 20261214), which awaits
  hand coding.

## DevGPT (`devgpt/`)

The data are DevGPT, snapshot_20231012 (Xiao et al., Zenodo,
doi 10.5281/zenodo.10086809, CC BY 4.0).

- `counts.jsonl`: the counts per source file: sharings, status 200,
  pairs, and filter candidates.
- `key.json`: the item ids (D001 to D341). For each: its share link,
  source files, snapshot, date, model, the index of the pair, and the
  detected language. Item order: seed 20261219.
- `A0-all.tsv`, `B0-all.tsv`, `T0.tsv`, `s0-disagree.json`,
  `s0-final.json`: step 0 (`ITEM S0 REASON CONFIDENCE`, S0 one of yes,
  msg, no), by coder A, coder B and the third coder, and the final value.
- `DA-all.tsv`, `DB-all.tsv`, `dadj.ids`, `DT-adjudicated.tsv`,
  `dfinal.json`: the coding of the 68 yes and msg items, in the same
  layout as for Stack Overflow.

`checkset-key.json` maps the check-set items K01 to K30 to the items
above. The sheet's items are in an order shuffled with seed 20261220
(`sheet_seed`), so that neither the order nor the number gives an
item's group away; each item's `draw_index` is its place in the draw
of `checkset.json` (seed 20261214, `draw_seed`).

## Scripts (`scripts/`)

| Script | Does |
|---|---|
| `sample_so.py OUT` | draws the first day sample (seed 20261213) and the GUI group |
| `boost_so.py OUT` | adds the stratum totals and the extra days for ≤2012 and 2023– |
| `fetch_bodies.py` | fetches the question and answer bodies (kept out of git) |
| `zipdir.py` | lists a remote zip's directory by HTTP range reads |
| `devgpt_extract.py` | stream-filters a DevGPT file into candidates |
| `scrub.py`, `make_checkset.py` | write the check-set sheet with names removed |
| `check_codes.py` | checks the format of a coder's file |
| `estimate.py SO_DIR` | the Stack Overflow shares and intervals (bootstrap seed 20261217) |
| `so_agreement.py SO_DIR` | agreement and Cohen's kappa of A and B |
| `devgpt_estimate.py DEVGPT_DIR` | step 0 and the DevGPT shares, agreement and kappa |

To reproduce the figures in Appendix F from this directory, run:

    python3 -I scripts/estimate.py so
    python3 -I scripts/so_agreement.py so
    python3 -I scripts/devgpt_estimate.py devgpt

`estimate.py so` writes `so/final-codes.json` again; its output is
byte-identical to the committed file (checked on 13 December 2026).

The sampling and fetch scripts call the network and write to a directory
outside git. With the same seeds they draw the same days. The questions
on those days and their accepted answers may have changed since
13 December 2026.
