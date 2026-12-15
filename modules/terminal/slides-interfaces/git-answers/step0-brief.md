You decide step 0 of a coding scheme: is a prompt that a developer gave
ChatGPT a git question? You only read and judge: no web, no fetching, no
scholar, no files other than the two named here. Read step 0 in the
codebook first:
codebook.md (in this directory) (section
"Step 0: is it a git question?"). Then read your sheet and write one file.

Each item shows one PROMPT. A long prompt is shown as its first 2,000
and last 1,000 characters, with a marker for the part left out.

Yes: the prompt asks for help with git itself (commands, repositories,
branches, commits, merges, remotes, history, configuration), or with git
through a host (GitHub, GitLab, Bitbucket), a git GUI or an IDE's git
integration, including explaining or fixing a git error or a git
workflow (for example a GitHub Actions step that runs git).
msg: the prompt's only git request is to write text for git, such as a
commit message, a pull-request description or release notes, without
asking how to do anything in git.
No: git, GitHub, a repository, a commit or a pull request is only where
the code lives or what is being discussed, the word occurs in code or
data, or the request is about something else (writing code, reviewing a
function, an API that merely has "push" or "branch" in another sense).
If the prompt both asks about git and about other things, it is yes when
one of its requests is about how to do something in git.

Rules: read every prompt yourself, with no keyword scripts. Every item gets its own reason: one
sentence of at most about 250 characters quoting the deciding words of
the prompt verbatim in double quotes. Every item gets its own confidence
from 0 to 1 in steps of 0.05. No defaults; return fewer rows rather than
defaulted ones.

Output: tab-separated, no header, one line per item in sheet order:
ITEM  S0  REASON  CONFIDENCE
where S0 is yes, msg or no. Reply with one line: output path, row count,
yes/msg/no counts, and any item left out.
