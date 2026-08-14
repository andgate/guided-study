# Study Workspace Contract

Read this document before restoring, initializing, saving, stopping, or recovering a study session.

## Contents

- Workspace layout
- Artifact ownership
- Progress contract
- Starting or continuing
- Checkpoints and write ordering
- Concurrency and reconciliation
- Recovery and multiple books

## Workspace layout

Keep each prepared book in an independent folder beneath a shared Google Drive `study` folder:

```text
study/
├── Book A/
│   ├── index.md
│   ├── progress.md
│   ├── card-inbox.md
│   ├── archive/
│   └── source/
├── Book B/
│   └── ...
└── ...
```

Do not assume that the `source/` hierarchy is identical across books. Use `index.md` and generated mapping metadata.

## Artifact ownership

Treat the workspace as two classes of artifacts.

Generated source artifacts:

- `index.md`
- `source/`

Study artifacts:

- `progress.md`
- `card-inbox.md`
- `archive/`

The preprocessing tool owns generated source artifacts. The study process owns study artifacts. Preserve study artifacts when a book is reprocessed.

Treat `progress.md`, `card-inbox.md`, and `archive/` as durable user state. Preserve existing content unless completing an intentional state transition.

## Progress contract

Use `progress.md` as a compact bookmark that answers where the next conversation must continue. Keep it small while recording the exact mapping needed to recover.

A representative record is:

```markdown
# Study Progress

Current chapter: 4
Current section: 4.2
Current section PDF: source/08 Chapter 4/02 Example Section/section.pdf
Current split PDF page: 1
Current original PDF page: 137
Current original PDF index: 136
Current image: source/pages/pdf-page-0137.jpg
Printed page label: 119
Current page status: in progress
Last completed original PDF page: 136
Current unpublished Quizlet batch: Chapter 4 Part 2
```

Adapt fields to the book while preserving:

- chapter and section identity;
- section PDF path;
- one-based split-PDF page;
- zero-based original-PDF index;
- one-based original-PDF page;
- rendered image path;
- printed page label when available;
- whether the continuation page is complete or in progress;
- last completed page;
- current unpublished card batch.

Never infer that similarly numbered identifiers refer to the same page.

## Starting or continuing

After the dependency preflight succeeds:

1. Identify the book.
2. Locate its folder under `study`.
3. Read `index.md`.
4. Read `progress.md`.
5. Read `card-inbox.md`.
6. Resolve the continuation page against generated mappings.
7. Load the current section PDF if it is not already present.
8. Load the continuation-page image.
9. Continue with one purposeful question about the named page or pages.

If a required artifact is missing or contradictory, name the exact problem and leave progress unchanged.

For a new book, create an initial progress record only after locating its first chosen study page and resolving every page identifier.

## Checkpoints and write ordering

Checkpoint:

- when the learner asks to save;
- when the learner says they are stopping;
- before switching books;
- after several pages in a long session.

At every checkpoint:

1. Re-read the latest durable state if it may have changed.
2. Append pending, understood cards to `card-inbox.md` as one batch.
3. Confirm the inbox write succeeded.
4. Update `progress.md` with the exact continuation point.
5. Confirm the progress write succeeded.

Save cards before moving the bookmark so a failure cannot silently strand newly understood material behind the continuation point.

Record the next page as the continuation point and the preceding page as last completed only when the preceding page is actually complete. If the learner stops partway through a page, retain that page as in progress.

## Concurrency and reconciliation

Use one writing conversation per book workspace.

Before writing, detect whether durable state changed since it was loaded. If another process changed it:

1. Load the latest version.
2. Compare its continuation point and cards with the current session.
3. Reconcile without dropping either set of valid user state.
4. Ask the learner when the two histories cannot be reconciled safely.

Do not overwrite newer state with a stale conversation snapshot.

## Recovery and multiple books

Treat a conversation as disposable. Recover using the book workspace:

```text
identify book
→ read index.md
→ read progress.md
→ read card-inbox.md
→ resolve current source
→ load the section PDF and page image
→ continue guided study
```

Maintain a separate source, bookmark, card inbox, and archive for every book. Switching books changes the active workspace; it does not merge their state.
