#!/usr/bin/env python3

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.request import Request, urlopen


USER_AGENT = "go-styleguide-downloader/1.0"
DEFAULT_DOCUMENTS = (
    ("Style Guide", "style-guide", "https://google.github.io/styleguide/go/guide"),
    (
        "Style Decisions",
        "style-decisions",
        "https://google.github.io/styleguide/go/decisions",
    ),
    (
        "Best Practices",
        "best-practices",
        "https://google.github.io/styleguide/go/best-practices",
    ),
)


@dataclass(frozen=True)
class Document:
    title: str
    slug: str
    url: str


def fetch_url(url: str, timeout: float) -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:
        return response.read()


def ensure_markitdown():
    try:
        from markitdown import MarkItDown
    except ImportError as exc:
        raise RuntimeError(
            "markitdown is not installed in the current virtualenv. "
            "Install dependencies in .venv before running this script."
        ) from exc

    return MarkItDown


def convert_html_to_markdown(markitdown_cls, html_path: Path, markdown_path: Path) -> None:
    converter = markitdown_cls()
    result = converter.convert(str(html_path))
    markdown = getattr(result, "text_content", None)
    if not markdown:
        raise RuntimeError(f"markitdown returned no markdown for {html_path}")

    markdown_path.write_text(markdown, encoding="utf-8")


def write_html(path: Path, payload: bytes) -> None:
    path.write_bytes(payload)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Download the Google Go styleguide documents and convert the saved HTML "
            "files to Markdown via markitdown."
        )
    )
    parser.add_argument(
        "--html-dir",
        default="downloaded_html",
        help="Directory for downloaded HTML files",
    )
    parser.add_argument(
        "--markdown-dir",
        default="markdown",
        help="Directory for converted Markdown files",
    )
    parser.add_argument(
        "--timeout",
        default=30.0,
        type=float,
        help="HTTP timeout in seconds",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing HTML and Markdown files",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    html_dir = Path(args.html_dir)
    markdown_dir = Path(args.markdown_dir)
    html_dir.mkdir(parents=True, exist_ok=True)
    markdown_dir.mkdir(parents=True, exist_ok=True)

    documents = [Document(*entry) for entry in DEFAULT_DOCUMENTS]

    try:
        markitdown_cls = ensure_markitdown()
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    for document in documents:
        html_path = html_dir / f"{document.slug}.html"
        markdown_path = markdown_dir / f"{document.slug}.md"

        if not args.force and html_path.exists() and markdown_path.exists():
            print(f"skip  {document.title}: already downloaded and converted")
            continue

        try:
            if args.force or not html_path.exists():
                payload = fetch_url(document.url, args.timeout)
                write_html(html_path, payload)
                print(f"saved {document.url} -> {html_path}")

            if args.force or not markdown_path.exists():
                convert_html_to_markdown(markitdown_cls, html_path, markdown_path)
                print(f"wrote {markdown_path}")
        except Exception as exc:
            print(f"error: failed to process {document.title}: {exc}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
