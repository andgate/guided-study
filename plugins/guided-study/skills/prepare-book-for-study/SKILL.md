---
name: prepare-book-for-study
description: Prepare an uploaded outlined PDF for Guided Study by running the bundled multimodal extractor, validating split PDFs, rendered page images, and mapping metadata, then uploading the prepared book workspace to the shared Google Drive study folder without overwriting durable study progress. Use when the user uploads a PDF and asks to set it up, prepare it, import it, preprocess it, or make it ready for Guided Study.
---

# Prepare Book for Study

Convert one uploaded PDF into the multimodal source layout consumed by Guided Study, then place the completed book workspace in Google Drive.

## Keep this workflow separate from studying

Use this skill only to prepare or reprepare a book. Do not begin the guided-reading loop, ask study questions, create flashcards, or publish a Quizlet set during preparation.

Use `guide-book-study` after preparation when the user wants to start or continue learning.

## Verify prerequisites

Before processing, confirm that:

1. The uploaded PDF is available as a local file.
2. The current session can read and write the learner's Google Drive.
3. A Python runtime can import `pypdf` or `PyPDF2`.
4. Poppler's native `pdftoppm` executable is available through `PATH`, `PDFTOPPM_PATH`, the bundled Codex runtime, or an explicit path.

If Google Drive is unavailable, state that preparation cannot continue and stop before running the extractor. Do not prepare a local-only workspace as a fallback.

If a local runtime dependency is unavailable, report the exact dependency and command that failed. Leave Google Drive unchanged.

## Resolve the destination

Read [references/preparation-contract.md](references/preparation-contract.md) completely before creating local or Drive artifacts.

Derive a proposed book title from an explicit user title, then PDF metadata, then the PDF filename. Use the title as the Google Drive book-folder name unless the user chooses another name.

Look for the shared `study` folder and a child book folder with the proposed name.

- For a new book, create the book folder and missing study-state artifacts only after local extraction and validation succeed.
- For an existing book, treat preparation as source regeneration. Preserve `progress.md`, `card-inbox.md`, and `archive/`. Obtain confirmation before replacing `index.md` and `source/` unless the user explicitly requested reprocessing or updating that prepared book.

Do not merge two different books merely because their titles or filenames are similar. Ask the user when the destination is ambiguous.

## Prepare locally

Create a temporary local book workspace. Do not write into the user's home directory or modify the uploaded source PDF.

Run the bundled extractor:

```text
python scripts/pdf_extract_multimodal.py <absolute-pdf-path> --study-dir <temporary-book-workspace>
```

Use `--title` when the chosen display title differs from PDF metadata. Retain the default 200 DPI and JPEG quality 90 unless the user explicitly requests another supported value.

On Windows with the bundled Codex runtime, prefer the native Poppler executable under `dependencies/native/poppler/Library/bin/pdftoppm.exe` and pass it through `--pdftoppm`. Do not pass a `.cmd` wrapper as the executable. Otherwise, pass `--pdftoppm` only when automatic discovery does not find the correct native executable.

The source PDF outline is authoritative. If the PDF has no usable outline, the extractor must fail rather than invent chapter boundaries. Report the limitation and leave Google Drive unchanged.

## Validate before upload

Require all of the following:

- `index.md` exists and identifies the source PDF.
- `source/manifest.json` parses successfully.
- The manifest page count matches the generated shared page-image count.
- Every manifest section has a corresponding `section.pdf` and `section.json`.
- Each `section.json` mapping refers to existing shared page images.
- Split-PDF page counts and original-page ranges are internally consistent.
- No study-state artifact was changed by extraction.

Stop before upload if validation fails. Retain diagnostic output long enough to report the exact failure, then clean up temporary artifacts.

## Upload the prepared workspace

Upload the validated `index.md` and complete `source/` tree to the selected Google Drive book folder.

For a new book, also create:

- `progress.md` with a not-started status;
- `card-inbox.md` with no unpublished cards;
- an empty `archive/` folder.

For an existing book, do not replace, clear, or recreate those study-state artifacts. Replace only generated source artifacts.

Verify the uploaded index, manifest, section metadata, split PDFs, and page-image inventory before reporting success. If an upload is incomplete, report exactly what is missing and do not claim that the book is ready to study.

## Finish

Report:

- the prepared book title;
- the Google Drive destination;
- original PDF page count;
- outline-section count;
- rendering DPI and JPEG quality;
- whether the book was newly created or reprocessed;
- whether existing study state was preserved.

Tell the user that the book is ready for Guided Study only after upload verification succeeds. Clean up the temporary local workspace after success or after retaining necessary failure diagnostics.
