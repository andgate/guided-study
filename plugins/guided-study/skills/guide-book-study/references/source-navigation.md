# Source Navigation

Read this document before locating, loading, interpreting, or advancing through prepared source pages.

## Contents

- Prepared-source model
- Source authority
- Index and mappings
- Page identity
- Incremental loading
- Page selection and discrepancies

## Prepared-source model

A separate preprocessing tool prepares a book for study. It may split a large PDF into coherent chapter or section PDFs, render original pages as images, preserve page mappings, and generate an index.

A representative source layout is:

```text
Book Name/
├── index.md
└── source/
    ├── manifest.json
    ├── pages/
    │   ├── pdf-page-0001.jpg
    │   ├── pdf-page-0002.jpg
    │   └── ...
    ├── 01 Chapter or Front Matter/
    │   ├── section.pdf
    │   ├── section.json
    │   └── 01 Child Section/
    │       ├── section.pdf
    │       └── section.json
    └── ...
```

The hierarchy can vary. Treat `index.md`, `section.json`, and `manifest.json` as navigation and mapping metadata rather than assuming fixed paths.

## Source authority

Treat the actual book as authoritative for what is true.

Use the section PDF for textual access and the rendered page image for the page's complete visual content. Inspect both because meaning may reside in:

- diagrams, charts, tables, and graphs;
- illustrations, screenshots, and labeled figures;
- equations and mathematical layout;
- captions, annotations, callouts, and sidebars;
- spatial relationships or comparisons;
- content that text extraction omits or reorders.

Use metadata to find content, not to replace it. Do not introduce source claims from general knowledge when the book provides the relevant answer.

## Index and mappings

Use `index.md` to determine:

- chapter and section hierarchy;
- the current and next section;
- split PDF paths;
- original page ranges;
- rendered image ranges.

A representative entry is:

```markdown
## 8 Chapter 1: Example Chapter

### 8.1 Example Section

- PDF: source/08 Chapter 1 Example Chapter/01 Example Section/section.pdf
- Original PDF pages: 137-151 (indices 136-150)
- Split PDF pages: 1-15
- Images: source/pages/pdf-page-0137.jpg through source/pages/pdf-page-0151.jpg
```

Use `section.json` or `manifest.json` whenever the range-level index does not establish the exact page-by-page mapping.

## Page identity

Keep these identifiers distinct:

- split PDF path;
- one-based page number within the split PDF;
- zero-based original PDF page index;
- one-based original PDF page number;
- rendered image path;
- printed page label, when available.

When naming pages to the learner, prefer the original PDF page and printed page label when it helps them orient. Retain every machine-relevant identifier in durable progress.

## Incremental loading

Load a section PDF once. Add rendered images progressively:

```text
load section PDF
→ load current page image
→ name the page and ask one question
→ discuss until the question is resolved
→ ask another question on the same page if needed
→ advance and load the next page image
```

Reuse source artifacts already present in the conversation. Do not repeatedly load the same PDF or page image without need.

Use one page as the normal reading unit. Use a few consecutive pages when a mechanism, argument, example, diagram, or sentence crosses a boundary.

## Page selection and discrepancies

Ask questions about important meaning on the pages the learner was told to read. Do not ask them to hunt for isolated vocabulary unless the term itself is central.

For dense pages, ask multiple sequential questions. For light pages, one may be sufficient. Briefly identify blank, copyright, administrative, or non-instructional pages and continue unless the learner asks to inspect them.

If metadata, PDF content, and rendered image disagree:

1. Report the exact inconsistency.
2. Do not guess the mapping.
3. Keep saved progress unchanged.
4. Ask for repair or clarification when the authoritative page cannot be established.
