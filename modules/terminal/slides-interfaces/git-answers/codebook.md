# Codebook: commands, GUI steps or neither in answers to git questions

Written 2026-12-13, before any answer was seen.

## Source of the definition

This codebook follows Islam et al. 2022 (IEICE, doi
10.1587/transinf.2021mpp0003). I read its method in the full text in
scholar's cache (d83d4d37d4a7adb4.txt), p. 14, section 4.2. It codes each
accepted answer for three attributes:

- "Execute command: The accepted answer explicitly mentions executing
  commands. In definition, execute commands describe the process of
  running a computer software program, script, or command."
- "Step by step Instruction"
- "Usage Example: … examples, referred to external links, source code,
  configuration files, etc."

It reached Cohen's kappa 0.82 on 20 answers. After that, one author coded
the rest alone.

Our attribute C is Islam's "execute command", applied to a different
subject. We add G (steps in a graphical interface) because the question is
command vs GUI. Islam has no such code.

## Unit

- **Stack Overflow:** the accepted answer of a question. The coder sees
  the question title, the question body (as context only) and the answer
  body. Code is marked: `<pre>` blocks as fenced blocks, `<code>` as
  backticks.
- **DevGPT:** one prompt–answer pair per conversation. It is the first
  pair whose prompt passes the git filter (filter.md) and that the coder
  judges to be a git question (step 0).

## Step 0: is it a git question? (DevGPT only)

Yes, if the prompt asks for help with git itself: commands, repositories,
branches, commits, merges, remotes, history, configuration. It also counts
if the prompt asks for help with git through a host or a client, such as
GitHub, GitLab or Bitbucket, a git GUI or an IDE's git integration. No,
if git or GitHub appears only as the place the code lives, in a URL, or in
the code being discussed. Pairs coded "no" are counted, then dropped.

For Stack Overflow, the [git] tag counts as yes.

## The attributes (each 0/1)

**C, command to type.** The answer gives at least one command that the
reader is to type in a terminal or console. That covers a git command or
any other shell command (`gh`, `ssh-keygen`, `cd`, `rm`, `chmod`,
`echo … >> .git/info/exclude`, and so on), including running a script
(`./hook.sh`). The command counts in any of these forms:

- in a code block or inline code;
- in prose that tells the reader to run or use it (for example, "run
  `git fetch`", or "use git stash and then git pull");
- in a terminal transcript whose prompt line shows what to type.

**G, steps in a graphical interface.** The answer gives at least one step
to perform in a graphical interface. That means naming a menu, menu item,
button, dialog, panel, tab, context-menu entry, checkbox or keyboard
shortcut in one of these:

- an IDE (VS Code, Visual Studio, IntelliJ and so on, including their git
  panels);
- a git client (GitHub Desktop, SourceTree, TortoiseGit, GitKraken, gitk,
  git gui);
- a web interface (GitHub, GitLab or Bitbucket pages and settings).

Three secondary flags are recorded, not used for the main categories:

- **L, link:** the answer refers to an external link (Islam's "usage
  example" includes links).
- **F, file content:** the answer gives the content of a file to edit
  (.gitconfig, .gitignore, .gitattributes, a hook script, CI YAML).
- **K, command kind** (when C = 1): git only, other shell only, or both.

## Categories (derived)

| C | G | category |
|---|---|---|
| 1 | 0 | command only |
| 0 | 1 | GUI steps only |
| 1 | 1 | both |
| 0 | 0 | neither (concept, file content, links, code in a programming language) |

The headline figure is the share of answers with C = 1 (command only plus
both). That is comparable with Islam's "contains an execute command"
(about 44 % for npm, summed from Fig. 5). Next come the share with
G = 1, and the four-way split.

## Decision rules for edge cases

1. **A git command in prose.** It counts as C when the prose tells the
   reader to run or use it, and gives enough to type: the command and its
   subcommand ("run git stash", "use `git rebase -i HEAD~3`"). It does
   not count when it is a concept or an explanation only ("a rebase
   rewrites history", "stashing saves your changes", "that is what git
   pull does").
2. **Commands the asker ran.** A command quoted from the question as a
   diagnosis ("you ran `git pull`, which merged…") is not C, unless the
   answer tells the reader to run it, or another command.
3. **Command output only.** A block of output (`git log` text) with no
   command line to type and no instruction to run anything is not C.
4. **A .gitconfig, .gitignore or .gitattributes snippet** to put in a file
   is F, not C. With a `git config …` line to type it is C. Editing a
   file in a text editor is not a G step: it is F, and on its own the
   answer is neither.
5. **A hook or shell script:** its content is F. It is C only if the
   answer also tells the reader to run something (`chmod +x …`,
   `./script.sh`, a command to install it).
6. **Commands inside configuration that a machine runs** (CI YAML
   `run: git fetch`, an alias definition in .gitconfig) are F, not C.
   Defining an alias with `git config --global alias.co checkout` is C.
7. **Code in a programming language** that calls git through a library
   (GitPython, libgit2, JGit, `subprocess.run(["git", …])` inside a
   program) is neither C nor G. A shell one-liner meant to be typed is C.
8. **A link to the documentation** alone is L, and the answer is
   neither. A link plus a command is C (and L).
9. **"Use any GUI client" or "your IDE can do it"** without naming a step
   is not G.
10. **A command typed in the IDE's built-in terminal** is C, not G.
11. **A keyboard shortcut or a click in a GUI** is G. A shell's own
    shortcuts (Ctrl-C) are not G.
12. **Several alternatives** ("on the command line: …; in VS Code: …")
    give C = 1 and G = 1, that is, both.
13. **An answer that only says it cannot be done**, or only explains, is
    neither.
14. **A deleted or empty body,** or a body that is only a link, is
    neither, with L where it applies. The text says which.

## Procedure (after approval)

- Two coder agents, A and B, each code every item blind to the other.
  They do not know the sample group (day sample, GUI-tag group or
  DevGPT), and items are shuffled with a stated seed.
- Cohen's kappa for C, for G and for the four-way category. A and B are
  the same two coders for all items, so Cohen's kappa applies (Hallgren
  2012, p. 27).
- A third agent resolves every disagreement from both codes and both
  reasons. Every code and reason is recorded.
- Each code carries a reason that quotes the deciding words of the answer.

## Amendments (lead's review, 2026-12-13, before any answer was seen)

These amendments were made after the codebook was approved and before any
sample was drawn or any answer was seen. Where they differ from the text
above, they take precedence.

1. **Interval for the day sample.** Whole days are clusters. The share
   of C = 1 in the day sample is reported with a cluster bootstrap over
   days as the primary interval: days resampled with replacement, 10,000
   replicates, percentile 95 % interval, seed stated. The Wilson interval
   is given beside it for comparison. The report also gives the sample's
   distribution over years, and C by period: ≤ 2012, 2013–17, 2018–22,
   2023–.
2. **The GUI group** is drawn per tag combination; see `so/samples.json`
   (`gui_group`) and the README.
3. **Step 0 by both coders.** Coders A and B each answer step 0 for every
   DevGPT candidate, blind. Their agreement on step 0 (percentage and
   Cohen's kappa) is reported, and the third coder resolves the
   disagreements. Only items with a final yes are coded for C/G.
4. **Agent coders are a limitation.** A, B and the third coder are model
   agents, not independent humans. The method says so. A check set of 30
   items is prepared, but not coded: drawn with a stated seed, 10 from
   each group (day sample, GUI group, DevGPT). It is there in case the
   author wants to hand-code it, for an agreement between a human and the
   agents.
5. **Comparability with Islam: flag X.** X = 1 when the answer would meet
   Islam's looser wording: it "explicitly mentions executing commands"
   in the sense of "running a computer software program, script, or
   command". That includes a named command the answer refers to running
   without giving it to type (for example, "running the merge will…"),
   and an instruction to run a script or program by name. It excludes a
   bare concept, as in rule 1. Every C = 1 is X = 1. The share with
   X = 1 is reported beside the share with C = 1.
6. **Stack Overflow content.** The deck quotes no answer text; it gives
   post IDs only. If a quote ever seems needed, the work stops first to
   check Stack Overflow's own attribution requirements, never from
   memory. Coders' reasons quote answers only in the working files, which
   stay out of git.

## Amendment 7: stratified day design (2026-12-13, before any answer was seen)

Why: the first draw, 16 days with seed 20261213 over 2008-08-03 to
2026-12-12, gave 216 questions. By period these were ≤2012 13,
2013–17 137, 2018–22 63 and 2023– 3. Two of the periods were too thin to
estimate C. The lead decided, and this was settled before any answer
body was fetched or seen, to make the design stratified by period.

- **Strata:** ≤2012 (2008-08-03 to 2012-12-31), 2013–17, 2018–22, and
  2023– (2023-01-01 to 2026-12-12).
- **The first draw stays unchanged.** Its days that fall in a stratum
  are a uniform random sample of that stratum's days.
- **Extra days only in ≤2012 and 2023–.** Each stratum has its own seed
  (≤2012: 20261215; 2023–: 20261216). Days are drawn uniformly without
  replacement among the stratum's days not already drawn, and whole days
  are taken until the stratum holds at least 50 questions.
- **Weights:** each stratum's population total, the number of [git]
  questions with an accepted answer created in the period (one API call
  each). The pooled share of C is the stratified estimate,
  Σ_h (N_h / N) · p_h.
- **Interval:** a bootstrap over days within each stratum (10,000
  replicates, seed 20261217), resampling each stratum's days with
  replacement and recomputing the stratified estimate. C is reported per
  stratum, each with its own interval, and the unweighted counts are
  given beside it.

## Amendment 8: step 0 has a third value, msg (2026-12-13, before any prompt was read)

Some prompts may ask ChatGPT only to write text for git, such as a commit
message, a pull-request description or release notes, without asking how
to do anything in git. Their answers are such text by construction, so
they are not comparable with answers to [git] questions on Stack
Overflow. Step 0 therefore takes three values: yes, msg and no.

- Primary DevGPT figures: items with a final yes.
- msg items are counted and reported apart. A sensitivity figure includes
  them.

The step-0 sheets show a long prompt as its first 2,000 and last 1,000
characters. Coding for C and G shows the prompt clipped the same way, as
context, and the full answer.
