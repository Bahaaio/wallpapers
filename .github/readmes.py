#!/usr/bin/env python3

import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROOT_PREVIEW_COUNT = 2
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


def url(path: str) -> str:
    return urllib.parse.quote(path)


def images(folder: Path) -> list[Path]:
    return sorted(
        (p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS),
        key=lambda p: p.name,
    )


def get_categories() -> list[tuple[Path, list[Path]]]:
    categories: list[tuple[Path, list[Path]]] = []

    for folder in sorted(ROOT.iterdir(), key=lambda p: p.name):
        if not folder.is_dir() or folder.name.startswith("."):
            continue

        files = images(folder)
        if files:
            categories.append((folder, files))

    return categories


def write(path: Path, content: str) -> None:
    if path.exists() and path.read_text() == content:
        return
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
        write(category / "README.md", category_readme(category, files))

    write(ROOT / "README.md", root_readme(categories))


if __name__ == "__main__":
    main()
