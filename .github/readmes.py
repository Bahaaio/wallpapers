#!/usr/bin/env python3

import subprocess
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROOT_PREVIEW_COUNT = 2
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


def url(path: str) -> str:
    return urllib.parse.quote(path)


def get_categories() -> list[tuple[Path, list[Path]]]:
    output = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", "-z", "HEAD"], cwd=ROOT
    )
    files_by_category: dict[Path, list[Path]] = {}

    for name in output.decode().split("\0"):
        if not name:
            continue

        path = Path(name)
        if len(path.parts) != 2 or path.parts[0].startswith("."):
            continue
        if path.suffix.lower() not in EXTENSIONS:
            continue

        category, file = path.parts
        files_by_category.setdefault(Path(category), []).append(Path(file))

    return [
        (category, sorted(files, key=lambda p: p.name))
        for category, files in sorted(files_by_category.items())
    ]


def write(path: Path, content: str) -> None:
    if path.exists() and path.read_text() == content:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def image_link(src: str) -> str:
    return f"[![]({src})]({src})"


def category_readme(category: Path, files: list[Path]) -> str:
    lines = [f"# {category.name}", ""]

    for file in files:
        lines += [image_link(url(file.name)), ""]

    return "\n".join(lines)


def root_readme(categories: list[tuple[Path, list[Path]]]) -> str:
    lines = ["# Wallpapers", ""]

    for category, files in categories:
        lines += [f"## [{category.name}]({url(category.name)}/README.md)", ""]

        for file in files[:ROOT_PREVIEW_COUNT]:
            lines += [image_link(url(f"{category.name}/{file.name}")), ""]

    return "\n".join(lines)


def main() -> None:
    categories = get_categories()

    for category, files in categories:
        write(ROOT / category / "README.md", category_readme(category, files))

    write(ROOT / "README.md", root_readme(categories))


if __name__ == "__main__":
    main()
