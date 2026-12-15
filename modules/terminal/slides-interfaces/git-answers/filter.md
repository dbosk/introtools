# DevGPT git filter for prompts

Written 2026-12-13, before any prompt or answer was seen. The structure
below is taken from the DevGPT README (GitHub NAIST-SE/DevGPT, main,
fetched 2026-12-13):

- a snapshot holds six JSON files: `*_file_sharing.json`,
  `*_hn_sharing.json`, `*_pr_sharing.json`, `*_issue_sharing.json`,
  `*_discussion_sharing.json` and `*_commit_sharing.json`;
- each holds `ChatgptSharing` records with `URL`, `Status`,
  `DateOfConversation`, `Model`, `Mention` and `Conversations`;
- each conversation has `Prompt`, `Answer` and `ListOfCode`.

In `Answer` every fenced code block is replaced by `[CODE_BLOCK_i]`, and
its content sits in `ListOfCode`. Before coding, the code blocks are put
back in place (fenced, with their stated type), so the coders see the
answer as ChatGPT gave it.

## Snapshot and sources

- Snapshot: `snapshot_20231012`, the last in the repository's listing.
  The README describes the snapshots of July 27 to August 31, 2023; I
  will check which files `snapshot_20231012` holds before relying on it.
- Sources: all six files. None is dropped. Per item, the report gives the
  source file it came from.

## Streaming

One file at a time:

1. download it to the scratch file system (/tmp, not /);
2. stream-parse it and keep only what is listed under "What is kept";
3. delete the downloaded file;
4. check `df` before the next file.

file_sharing (642 MB) waits until the lead says there is room.

## The filter (applied to each `Prompt`, never to the answer)

1. Drop the conversation if `Status` is not 200 or `Conversations` is
   empty.
2. Strip URLs from the prompt first (`https?://\S+` and `www\.\S+`), so
   that a github.com link alone does not match.
3. A prompt passes if, case-insensitively, it matches **A**, or **B**
   together with **C**:
   - **A** (git itself):
     `\bgit\b` | `\bgit-[a-z]+\b` (git-lfs, git-flow) | `\.git(ignore|config|attributes|modules)\b`
     | `\bversion[- ]control\b` | `\bmerge conflicts?\b`
     | `\b(rebase|rebasing|cherry-pick|stash|stashing)\b`
     | `\bpull requests?\b` | `\bdetached head\b`
   - **B** (a git host or client):
     `\b(github|gitlab|bitbucket|sourcetree|gitkraken|tortoisegit)\b`
   - **C** (a git operation word):
     `\b(commit|commits|committed|push|pushed|pull|branch|branches|merge|merged|clone|cloned|fork|forked|checkout|remote|repo|repository|tag|tags)\b`
4. The first prompt in a conversation that passes is the candidate.
   Later prompts in that conversation are not taken, so that one
   conversation gives at most one item.
5. Duplicates: one `URL` may appear in several source files and in
   several snapshots. It is kept once, with every source it came from
   recorded.
6. Step 0 of the codebook (a coder judges whether the candidate prompt
   is a git question) removes the false hits of the filter. Its yes/no
   counts are reported per source, so the precision of the filter is
   known.

The filter is deliberately broad. Words like `pull request` and `commit`
will catch prompts that only mention where code lives; step 0 removes
those, and the counts show how many there were.

## What is kept

For each candidate:

- the `URL` (a public share link; it holds no name);
- the source file(s) and snapshot;
- `DateOfConversation` and `Model`;
- the index of the pair, its `Prompt`, and its `Answer` with the code
  restored.

Dropped: `Mention` as a whole (it holds `MentionedAuthor`,
`MentionedText` and the URL of the mentioning page), and `HTMLContent`.
No user names are stored. The kept extract stays out of git.

## Sample

If more than 200 candidates pass step 0, 200 are drawn with a stated seed
and stratified by source in proportion to their counts. Every candidate
is listed with its code status (drawn or not).

## Amendments (lead's review, 2026-12-13, before any prompt or answer was seen)

These amendments were made after approval and before any download.

1. **A also matches `\bgh\b`** (the GitHub CLI).
2. **Language.** Each candidate's prompt language is recorded (detected
   with a stated tool, or judged by the coder at step 0 when no tool is
   at hand). Non-English prompts that pass stay in, and their count is
   reported.
3. **Snapshot.** Before use, snapshot_20231012's file list is checked
   against the Zenodo record 10.5281/zenodo.10086809 (version and date),
   and the one used is recorded.
4. **Step 0 is answered by both coders**, as in codebook.md, amendment 3.
