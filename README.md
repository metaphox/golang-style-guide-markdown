# Go Styleguide Downloader

This repository contains a small Python script that downloads the three Google Go styleguide documents and converts the saved HTML files into Markdown using `markitdown`.

The script downloads these source documents:

- `Style Guide`: `https://google.github.io/styleguide/go/guide`
- `Style Decisions`: `https://google.github.io/styleguide/go/decisions`
- `Best Practices`: `https://google.github.io/styleguide/go/best-practices`

Generated files are written to:

- `downloaded_html/` for the raw HTML
- `markdown/` for the converted Markdown

## Requirements

- Python available in `.venv`
- Dependencies installed from `requirements.txt`

This repo currently depends on:

```text
markitdown[all]
```

## Usage

Install dependencies into the existing virtual environment:

```bash
.venv/bin/python -m ensurepip
.venv/bin/python -m pip install -r requirements.txt
```

Run the downloader:

```bash
.venv/bin/python download_go_styleguide.py
```

Force re-download and re-conversion of all documents:

```bash
.venv/bin/python download_go_styleguide.py --force
```

Show available options:

```bash
.venv/bin/python download_go_styleguide.py --help
```

## Script Behavior

The script:

1. Downloads each document from its canonical Google styleguide URL.
2. Saves the HTML file under `downloaded_html/<slug>.html`.
3. Converts the saved HTML file to Markdown with `markitdown`.
4. Writes the Markdown output to `markdown/<slug>.md`.

By default, existing HTML and Markdown pairs are skipped. Use `--force` to overwrite them.

## Repository Layout

```text
.
├── download_go_styleguide.py
├── downloaded_html/
├── markdown/
├── requirements.txt
└── README.md
```
