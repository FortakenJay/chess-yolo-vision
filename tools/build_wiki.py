"""Turn docs/ into GitHub Wiki pages.

    python tools/build_wiki.py --out wiki-out

The wiki is flat and links pages by name, so this copies docs/Home.md and docs/humans/*.md to the
top level, rewrites links between them (`Setup.md` -> `Setup`), points links to repo files at
GitHub, copies the pictures, and writes a sidebar. docs/ stays the source: edit there, never in the
wiki. The `Wiki` workflow runs this on every push to main that touches docs/.
"""

from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")

SIDEBAR_ORDER = [
    ("Start", ["Home", "Setup", "Fork-guide"]),
    ("The two sockets", ["Plug-in-your-engine", "Pick-your-AI"]),
    ("Use it", ["Play-a-game", "The-coach", "Hardware", "Configuration", "Troubleshooting"]),
    ("Understand it", ["How-it-works", "Architecture", "Decision-log", "Series-log"]),
    ("Change it", ["Development", "Testing"]),
]


def rewrite(text: str, source: Path, pages: set[str], repo: str, ref: str) -> str:
    """Fix every link in one page for its new home at the wiki's top level."""

    def fix(match: re.Match) -> str:
        bang, label, target = match.groups()
        if re.match(r"^(https?:|mailto:|#)", target):
            return match.group(0)
        path, _, anchor = target.partition("#")
        anchor = f"#{anchor}" if anchor else ""
        resolved = (source.parent / path).resolve()
        if bang or resolved.is_relative_to(DOCS / "media"):  # pictures are copied next to the pages
            return f"{bang}[{label}](media/{resolved.name})"
        if resolved.suffix == ".md" and resolved.stem in pages and resolved.is_relative_to(DOCS):
            return f"[{label}]({resolved.stem}{anchor})"
        try:  # anything else is a file or folder in the repo
            rel = resolved.relative_to(ROOT).as_posix()
        except ValueError:
            return match.group(0)
        kind = "tree" if resolved.is_dir() else "blob"
        return f"[{label}](https://github.com/{repo}/{kind}/{ref}/{rel}{anchor})"

    return LINK.sub(fix, text)


def build(out: Path, repo: str, ref: str) -> list[str]:
    sources = [DOCS / "Home.md", *sorted((DOCS / "humans").glob("*.md"))]
    pages = {p.stem for p in sources}
    if out.exists():
        shutil.rmtree(out)
    (out / "media").mkdir(parents=True)
    for source in sources:
        text = rewrite(source.read_text(encoding="utf-8"), source, pages, repo, ref)
        (out / source.name).write_text(text, encoding="utf-8")
    for picture in (DOCS / "media").iterdir():
        shutil.copy2(picture, out / "media" / picture.name)

    listed = {name for _, names in SIDEBAR_ORDER for name in names}
    groups = [*SIDEBAR_ORDER, ("More", sorted(pages - listed))]
    lines = []
    for title, names in groups:
        present = [n for n in names if n in pages]
        if present:
            lines += [f"**{title}**", "", *[f"- [{n.replace('-', ' ')}]({n})" for n in present], ""]
    (out / "_Sidebar.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "_Footer.md").write_text(
        f"Built from [`docs/`](https://github.com/{repo}/tree/main/docs). Edit there, not here. *Jih et al., 2026*\n",
        encoding="utf-8",
    )
    return sorted(pages)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "wiki-out")
    parser.add_argument("--repo", default="FortakenJay/chess-yolo-vision", help="owner/name, for links to repo files")
    parser.add_argument("--ref", default="main", help="branch or commit those links point at")
    args = parser.parse_args()
    pages = build(args.out, args.repo, args.ref)
    print(f"{len(pages)} pages -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
