"""Remove personal identifiers from answer and prompt texts.

Replaces e-mail addresses (except placeholders), the owner part of
GitHub/GitLab/Bitbucket URLs, home-directory user names, @-mentions,
Stack Overflow user links, and the names on git "Author:" lines (also
wherever that name recurs in the same text). Returns the text and the
number of replacements.
"""
import re

KEEP_EMAIL = re.compile(r"(example\.(com|org)|^git@|^actions@|noreply@github)", re.I)
KEEP_OWNER = {"username", "user", "your-username", "yourusername", "repos",
              "en", "articles", "github", "v3", "orgs", "settings", "features",
              "marketplace", "apps", "login", "new", "topics", "docs",
              "owner", "your-name", "yourname", "<username>", "actions"}
KEEP_NAME = {"your name", "github actions bot", "automated", "[name]"}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
OWNER = re.compile(r"((?:github|gitlab|bitbucket)\.(?:com|org)[/:])([\w.-]+)")
HOME = re.compile(r"(/Users/|/home/|C:\\\\Users\\\\|C:\\Users\\)([^/\\\s\"'`]+)")
MENTION = re.compile(r"(?<![\w.@`/])@([A-Z][\w-]{2,}(?: [A-Z][\w-]+)?|[a-z][\w-]{2,})(?![\w.(])")
SOUSER = re.compile(r"stackoverflow\.com/users/\d+(/[\w-]+)?")
AUTHOR = re.compile(r"(?im)^(\s*(?:Author|Commit|Committer|Signed-off-by|"
                    r"Co-authored-by):\s*)([^<\n]*?)(\s*<)")
NAMEVAR = re.compile(r"""(\b\w*NAME\w*\s*=\s*["'])([^"'\n$]+)""")
KEEP_MENTION = {"echo", "param", "returns", "return", "type", "property",
                "staticmethod", "classmethod", "dataclass", "override",
                "media", "import", "keyframes", "font", "use", "apply",
                "tailwind", "layer", "click", "app", "pytest", "types",
                "actions", "v2", "v3", "v4", "latest", "main"}


def scrub(text):
    n = 0
    names = {m.group(2).strip() for m in AUTHOR.finditer(text)}
    names |= {m.group(2).strip() for m in NAMEVAR.finditer(text)}
    names = {x for x in names if x and x.lower() not in KEEP_NAME
             and not x.lower().startswith(("your", "new", "old", "<"))}

    def sub(rx, fn, t):
        nonlocal n
        def f(m):
            nonlocal n
            r = fn(m)
            if r != m.group(0):
                n += 1
            return r
        return rx.sub(f, t)

    text = sub(EMAIL, lambda m: m.group(0) if KEEP_EMAIL.search(m.group(0))
               else "[email]", text)
    text = sub(OWNER, lambda m: m.group(0) if m.group(2).lower() in KEEP_OWNER
               else m.group(1) + "[owner]", text)
    text = sub(HOME, lambda m: m.group(1) + "[user]", text)
    text = sub(SOUSER, lambda m: "stackoverflow.com/users/[user]", text)
    text = sub(MENTION, lambda m: m.group(0) if m.group(1).lower() in KEEP_MENTION
               else "@[user]", text)
    for name in sorted(names, key=len, reverse=True):
        c = text.count(name)
        if c:
            text = text.replace(name, "[name]")
            n += c
    return text, n
