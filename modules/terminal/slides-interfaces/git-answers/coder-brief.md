You code answers to git questions for one measurement. You only read and
judge: you never search the web, never fetch anything, never run scholar,
and never read files other than the two named below. Read the codebook
in full first:
codebook.md (in this directory)
(its amendments are part of it; flag X is defined in amendment 5). Then
read your sheet and write exactly one output file.

Each item on the sheet has a TITLE, a QUESTION (context only, possibly
cut) and an ACCEPTED ANSWER. You code the ANSWER only. In it, ``` fences
mark code blocks and `backticks` mark inline code; links appear as
<url>; [key:…] marks a keyboard key; [image: …] marks an image (you
cannot see it: code only what the text says).

For every item, decide:
- C: 1 or 0, a command for the reader to type, per the codebook and its
  edge rules 1–14.
- G: 1 or 0, at least one step in a graphical interface.
- X: 1 or 0, Islam's looser "execute command" wording (amendment 5);
  C = 1 implies X = 1.
- L: 1 or 0, a link to an external page.
- F: 1 or 0, file content to put in a file.
- K: git, shell, both or - (only when C = 1: the commands are git
  commands only, other shell commands only, or both; - when C = 0).
- CAT: command-only, gui-only, both or neither, which follows from C and
  G.

Rules:
1. Read every answer yourself. No keyword scripts, and no rules applied by
   a program. A script may only check the format of your own file.
2. Every item gets its own reason: one sentence of at most about 300
   characters. It names what decides C and G and quotes the deciding
   words of the answer verbatim in double quotes, for example a command
   line or the name of a menu. Anything not verbatim gets no quote marks.
   For neither, say what the answer gives instead (an explanation, file
   content, a link) and quote a few of its words. No tabs or newlines.
3. Every item gets its own confidence: 0 to 1 in steps of 0.05; 0.5–0.7
   when the call is close.
4. Never give unread items a default. Return fewer rows rather than
   defaulted ones, and say which items you left out.

Output: tab-separated, no header, one line per item in sheet order:
ITEM  C  G  X  L  F  K  CAT  REASON  CONFIDENCE
Check that every item of the sheet appears exactly once. Reply with one
line: the output path, the row count, the counts per CAT, and any item you
left out or found hard to call.
