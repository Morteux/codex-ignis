"""Wiki icons everywhere a concept is named (T5911, owner 2026-12-24):

python tools/wiki_icon_marks.py [--write | --check]

Every word form that already carries a concept icon somewhere in js/content.js
(`[[icon+:<token>|<word>]]`) gets it at every other mention in the articles of the same language, with no limit
per line. Explicit exceptions are left as they are: headings, image alt texts and captions, quotes and the ship
design articles (their texts are captions). Without --write it only lists what it would mark; with --check it
fails when something is left to mark (tests/smoke/wiki.py).
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "js", "content.js")
# Ship design articles: no icons (owner, 2026-12-03, section 48)
NO_ICONS = {"diseño-naves-mecnicas", "diseño-naves-biologicas", "diseño-naves-fauna-espacial", "diseño-naves-ambicion-especiales"}
# Concepts whose word is too general to mark at every mention ("flota" is in almost every line): they keep the
# icons placed by hand (proposal of T5911, the owner confirms it in manual-tests.md)
NOT_PROPAGATED = {"fleet"}
SKIP_LINE =re.compile(r'type: "(heading|quote|image)"|\b(caption|alt|cite|title|src): "')
MARK = re.compile(r"\[\[icon\+:([A-Za-z]+(?::[A-Za-z_]+)?)\|([^\]]+)\]\]")
PROTECTED = re.compile(r"\[\[.*?\]\]|\]\([^)]*\)|https?://[^\s\"]+|\*\*\[[^\]]*\]")
STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')
CJK = re.compile(r"[぀-ヿ㐀-鿿ｦ-ﾟ]")


def regions(lines):
    """Language ("es", "en", "jp") and article slug of each line."""
    lang, slug, out = "es", None, []
    for line in lines:
        m = re.match(r'\s*slug: "([^"]+)"', line)
        if m:
            slug, lang = m.group(1), "es"
        elif re.match(r"\s*en: \{", line):
            lang = "en"
        elif re.match(r"\s*jp: \{", line):
            lang = "jp"
        out.append((lang, slug))
    return out


def forms(lines, where):
    """{lang: {word form (lowercase): token}} of the marks already in the articles; a form used for two
    tokens is dropped (it is not one concept)."""
    seen = {}
    for line, (lang, _) in zip(lines, where):
        for token, word in MARK.findall(line):
            if token in NOT_PROPAGATED:
                continue
            seen.setdefault(lang, {}).setdefault(word.lower(), set()).add(token)
    return {lang: {w: next(iter(t)) for w, t in words.items() if len(t) == 1} for lang, words in seen.items()}


def pattern(words, lang):
    alts = "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))
    if lang == "jp":  # no spaces: a form must not be the middle of a longer word of the same script
        return re.compile(r"(?<![゠-ヿ㐀-鿿])(" + alts + r")(?![゠-ヿ㐀-鿿])")
    return re.compile(r"(?<![\w-])(" + alts + r")(?![\w-])", re.I)


def mark_segment(text, pat, words):
    out, found = [], []
    last = 0
    for p in PROTECTED.finditer(text):
        out.append(_sub(text[last:p.start()], pat, words, found))
        out.append(p.group(0))
        last = p.end()
    out.append(_sub(text[last:], pat, words, found))
    return "".join(out), found


def _sub(text, pat, words, found):
    def one(m):
        token = words[m.group(1).lower()]
        found.append((token, m.group(1)))
        return f"[[icon+:{token}|{m.group(1)}]]"
    return pat.sub(one, text)


def run(write=False):
    lines = open(CONTENT, encoding="utf-8").read().split("\n")
    where = regions(lines)
    words = forms(lines, where)
    pats = {lang: pattern(w, lang) for lang, w in words.items()}
    todo = []
    for i, (line, (lang, slug)) in enumerate(zip(lines, where)):
        if slug is None or slug in NO_ICONS or lang not in pats or SKIP_LINE.search(line):
            continue
        def in_string(m):
            new, found = mark_segment(m.group(1), pats[lang], words[lang])
            todo.extend((i + 1, slug, lang, t, w) for t, w in found)
            return '"' + new + '"'
        lines[i] = STRING.sub(in_string, line)
    if write:
        open(CONTENT, "w", encoding="utf-8", newline="").write("\n".join(lines))
    return todo


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    left = run(write="--write" in sys.argv)
    for row in left:
        print(*row)
    print(len(left), "mentions", "marked" if "--write" in sys.argv else "to mark")
    sys.exit(1 if "--check" in sys.argv and left else 0)
