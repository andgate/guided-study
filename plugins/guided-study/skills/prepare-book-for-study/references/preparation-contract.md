# Book Preparation Contract

Read this document before preparing or reprocessing a PDF.

## Contents

- Input contract
- Output contract
- Local extraction
- New-book initialization
- Reprocessing boundary
- Upload verification
- Failure behavior

## Input contract

Accept one locally accessible PDF with a usable navigational outline.

Treat the PDF outline as the authoritative hierarchy. Each usable outline node supplies:

- a title;
- its nesting level;
- a destination page;
- an inclusive original-page range derived from the next outline boundary.

Do not infer a replacement hierarchy from typography, OCR, page headings, or a table of contents when the outline is missing. This initial workflow requires an outlined PDF.

Choose the book title in this order:

1. Explicit title supplied by the user.
2. PDF metadata title.
3. Source filename without `.pdf`.

Resolve ambiguous or conflicting Drive destinations with the user before replacing existing generated source.

## Output contract

Produce this book workspace shape:

```text
Book Name/
├── index.md
├── progress.md
├── card-inbox.md
├── archive/
└── source/
    ├── manifest.json
    ├── pages/
    │   ├── pdf-page-0001.jpg
    │   ├── pdf-page-0002.jpg
    │   └── ...
    ├── 01 First Outline Node/
    │   ├── section.pdf
    │   ├── section.json
    │   └── 01 Child Outline Node/
    │       ├── section.pdf
    │       └── section.json
    └── ...
```

Generate `index.md` and everything beneath `source/`. Treat `progress.md`, `card-inbox.md`, and `archive/` as study state, not extractor output.

Render each original PDF page once into `source/pages/`. Section metadata points to these shared images instead of duplicating them beneath every outline node.

Use these rendering defaults:

- 200 DPI;
- RGB JPEG;
- JPEG quality 90.

## Local extraction

Use the bundled `scripts/pdf_extract_multimodal.py` implementation.

The script requires an existing local book-workspace directory and replaces only its generated `source/` and `index.md`. It installs those outputs atomically on the local filesystem and preserves study artifacts.

Supported arguments are:

```text
pdf_extract_multimodal.py PDF_PATH --study-dir DIR
  [--title TITLE]
  [--dpi DPI]
  [--jpeg-quality QUALITY]
  [--pdftoppm EXECUTABLE]
```

The supported DPI range is 72 through 600. JPEG quality is 1 through 100.

The extractor locates `pdftoppm` in this order:

1. `--pdftoppm` argument;
2. `PDFTOPPM_PATH` environment variable;
3. system `PATH`;
4. the standard bundled Codex runtime location.

On Windows, a command wrapper discovered earlier in `PATH` may not behave like the native executable when launched as a subprocess. Prefer the bundled native `pdftoppm.exe` and pass its path explicitly. Do not use a `.cmd` wrapper for this argument.

Install `scripts/requirements.txt` when the selected Python runtime does not already provide `pypdf`. Run `scripts/test_pdf_extract_multimodal.py` before publishing changes to the extractor.

## Generated metadata

`source/manifest.json` records:

- book title;
- source PDF filename;
- source page count;
- rendering settings;
- every flattened outline section.

Each `section.json` records:

- outline number, title, and level;
- zero-based original start and end indices;
- one-based original start and end pages;
- printed start and end labels;
- split PDF path;
- shared images directory;
- page-by-page mappings between split pages, original pages, labels, and images.

`index.md` presents the same navigation model in human-readable form.

## New-book initialization

Create durable study artifacts only after local extraction validates and the destination is known.

Initialize `progress.md` as:

```markdown
# Study Progress

Status: not started
```

Initialize `card-inbox.md` as:

```markdown
# Card Inbox

No unpublished cards.
```

Create an empty `archive/` folder.

The first guided-study session resolves the initial substantive page and replaces the not-started progress status with an exact continuation mapping.

## Reprocessing boundary

Reprocessing may replace only:

- `index.md`;
- `source/`.

Preserve without modification:

- `progress.md`;
- `card-inbox.md`;
- `archive/`.

Before reprocessing, read the existing book workspace and retain its study artifacts. After upload, confirm they still exist with unchanged content.

Because a changed PDF or outline can invalidate saved page mappings, report reprocessing clearly. Do not silently rewrite progress to match a new mapping. The next guided-study session must detect and reconcile any mapping discrepancy against the newly generated index and manifest.

## Upload verification

Do not equate a successful extraction with a successful preparation. The prepared book is ready only after its generated artifacts are present in Google Drive.

Verify at least:

1. The destination book folder exists beneath `study`.
2. `index.md` exists and can be read back.
3. `source/manifest.json` exists, parses, and reports the expected page and section counts.
4. The number of uploaded page images matches the source page count.
5. Every manifest section's `section.pdf` and `section.json` are present.
6. New books contain the three study-state artifacts.
7. Reprocessed books retain their previous study-state artifacts unchanged.

## Failure behavior

If extraction fails, do not create or change the Drive book folder.

If output validation fails, do not upload partial generated source.

If upload fails partway through, identify the incomplete destination and do not describe the book as ready. Preserve existing study state. Where the Drive capability permits, remove only newly uploaded incomplete generated artifacts or restore the previous generated source; never delete the book folder or study artifacts.

If the PDF lacks a usable outline, report that this preparation workflow cannot process it. Do not fabricate structure or fall back to a text-only extraction.
