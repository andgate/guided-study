# Guided Study: Architecture and Design Rationale

## Abstract

Guided Study is a learning system for moving attentively through a book, developing understanding in conversation, and preserving selected knowledge for later retrieval practice.

The system is deliberately linear:

```text
source material
→ purposeful reading question
→ attentive reading
→ attempted explanation
→ discussion and clarification
→ strong current understanding
→ durable-knowledge selection
→ flashcard staging
→ Quizlet publication
→ spaced-repetition review
```

Each stage has a distinct responsibility. Reading and conversation create understanding. Flashcards preserve knowledge that already makes sense. Quizlet provides later recall practice. Durable Google Drive artifacts make the process resumable independently of any one conversation.

## Problem statement

Reading alone often produces familiarity without reliable understanding or recall. A learner can move through pages while paying little attention to causal structure, distinctions, mechanisms, or the purpose of an example. Conventional note-taking may record too much, while premature flashcard creation can reduce learning to memorizing disconnected answers.

Guided Study addresses these problems by giving the learner one explicit target for attention at a time. The learner reads in search of an explanation, relationship, prediction, or distinction and then expresses their understanding. Discussion resolves gaps before any knowledge is selected for long-term review.

The system must also survive ordinary operational boundaries: long books, multiple study sessions, fresh conversations, source reprocessing, and partial failures during publication. Durable state is therefore part of the learning architecture rather than an incidental convenience.

## Goals

The system is designed to:

- make reading active without turning it into a formal examination;
- help the learner understand material in the order presented by the source;
- incorporate textual and visual information from textbook pages;
- maintain exactly one active question at a time;
- use dialogue to repair incomplete or incorrect understanding;
- preserve only knowledge worth retrieving later;
- keep current learning separate from spaced-repetition review;
- resume precisely after a conversation ends;
- support multiple books without mixing their state;
- recover safely from missing files, conflicting mappings, concurrent writes, and partial publication.

## Non-goals

The system is not intended to:

- summarize an entire book in place of reading it;
- maximize the number of flashcards produced;
- test the learner for a grade;
- preserve a catalogue of every temporary mistake;
- make chat history the sole record of progress;
- treat extracted PDF text as a complete representation of a page;
- reinterpret or replace the source during preprocessing;
- merge independent books into one study stream.

## Core principles

### The source decides what is true

The book is authoritative for the material being studied. Navigation metadata locates the source but does not replace it. Prior knowledge can clarify a learner's question, but it must not silently override or invent what the selected pages say.

### One question directs attention

At any moment the learner should know:

- which page or consecutive pages they are reading;
- the single question they are trying to answer.

This constraint limits cognitive branching. It turns reading into a focused search for meaning while leaving room for explanation and curiosity.

### Conversation creates understanding

The learner's answer is the starting point, not merely an item to mark correct or incorrect. Partial answers expose what is already understood. Hints, narrower prompts, and direct explanations help complete the model. The learner may revise several times, ask questions, or incorporate an explanation into a stronger answer.

The useful endpoint is their strongest current understanding, regardless of how many attempts were needed to reach it.

### Recall follows understanding

Flashcards are retrieval prompts, not miniature lessons. The learner should not have to discover a concept's meaning from a card. A card is created only after discussion has produced a coherent understanding worth preserving.

### Durable artifacts make conversations disposable

A conversation contains rich short-lived context, but a future conversation must not need to reconstruct it. A small set of durable artifacts records the source map, exact continuation position, unpublished cards, and published history.

## System boundaries and responsibilities

The system contains five cooperating roles.

### Learner

The learner selects the book, reads the named pages, answers questions, requests explanations or pacing changes, and authorizes publication when required.

### Guided study conversation

The conversation restores position, loads source material, presents one question, supports understanding, identifies durable knowledge, and checkpoints state. It is a replaceable working context rather than the durable database.

### Preprocessing tool

A separate preprocessing process converts an original book PDF into navigable source artifacts. The PDF's navigational outline is the authoritative structural input: each usable outline node becomes a section with its own split PDF and mapping metadata. Every original page is rendered once into a shared image collection, and section records refer back to those images.

The process also creates a book-level manifest and human-readable index. Together they preserve the outline hierarchy, section ranges, rendering properties, and exact relationships among split pages, original PDF pages, printed labels, and page images.

Preprocessing improves access and navigation. It does not summarize or reinterpret the book.

### Google Drive workspace

Google Drive holds the prepared source and evolving study state. It is the durable coordination boundary across conversations and devices.

### Quizlet

Quizlet receives completed, coherent card batches and manages later retrieval practice. It does not decide what the learner should read next and does not replace the guided study conversation.

Both Google Drive and Quizlet availability are prerequisites for a study session. The system does not enter a partially functional study mode when either is absent, because doing so would break the promise that learning can be saved and carried through to its review lifecycle.

## Prepared book model

Each book is an independent workspace beneath a shared `study` folder:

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

The files fall into two ownership classes.

Generated source artifacts:

- `index.md`
- `source/`

Evolving study artifacts:

- `progress.md`
- `card-inbox.md`
- `archive/`

This distinction allows source material to be reprocessed without erasing the learner's position or review history.

Generated source follows this conceptual layout:

```text
source/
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

The shared image collection prevents the same original page from being rendered and stored repeatedly when parent and child outline ranges overlap. Split PDFs preserve coherent reading units, while `section.json` provides precise machine navigation and `index.md` provides an inspectable map.

A newly prepared workspace also contains an explicit not-started progress record, an empty card inbox, and an empty archive. Preparation may create these artifacts when missing, but regeneration never replaces existing study state.

## Source architecture

### Dual representation

Prepared source uses both split PDFs and rendered page images.

The PDF provides searchable, extractable text. The rendered image preserves diagrams, tables, equations, captions, callouts, screenshots, annotations, spatial relationships, and layout that extraction may omit or distort.

Neither representation is sufficient by itself. Study questions and explanations are grounded in both.

### Incremental loading

A section PDF is loaded once, while rendered page images are added progressively. The normal unit is one page, expanded to a few consecutive pages when an idea naturally crosses a boundary.

Incremental loading keeps the working context aligned with the learner's current attention. It also prevents an entire chapter's visual material from competing with the one page currently under discussion.

### Page identity

Prepared books can expose several page identifiers:

- split PDF path;
- one-based page within the split PDF;
- zero-based original PDF index;
- one-based original PDF page;
- rendered image path;
- printed page label.

These identifiers are related by generated mappings but are not interchangeable. Exact recovery requires preserving their relationships. If metadata, PDF content, and rendered images disagree, the system reports the inconsistency and leaves progress unchanged rather than guessing.

## Guided-reading protocol

### Selecting the reading unit

One source page is the default. A light page may need one question. A dense page may require several sequential questions. A mechanism, argument, figure, or sentence that crosses a boundary is studied with the necessary consecutive pages in view.

Blank, administrative, copyright, and non-instructional pages are identified briefly and do not consume a full study cycle unless the learner wants to inspect them.

### Choosing questions

A useful question directs attention toward meaning. It may ask:

- what problem a section solves;
- why something happens;
- how a mechanism works;
- how stages or components relate;
- how concepts differ;
- when one technique is preferred;
- what assumptions support an argument;
- what follows from a rule or mechanism;
- what a figure demonstrates;
- what the learner should predict in a nearby case;
- why an example matters;
- how a new idea connects to surrounding material.

Questions that merely send the learner hunting for isolated vocabulary are generally weaker unless the definition itself is structurally important.

### Maintaining one active question

Only one study question is active. An incomplete answer does not cause the system to abandon it. A hint or narrower follow-up remains part of the same question.

If the learner asks their own question, the system answers it fully and then returns to the active question. An application or prediction question becomes active only after the current question has been resolved.

### Handling mistakes

Temporary mistakes are scaffolding, not durable knowledge. Suppose a learner initially confuses two concepts but later understands each concept and the distinction between them. The valuable knowledge is the correct distinction, not the history of the confusion.

This prevents flashcards from turning transient errors into recurring review material.

## From understanding to flashcards

### Selection pressure

Every flashcard imposes future review cost. The objective is therefore efficient retention rather than complete transcription.

High-value targets include central concepts, definitions, mechanisms, causal relationships, distinctions, system relationships, ordered procedures, commands, formulas, rules, constraints, important facts, prerequisites for later material, visual information, classifications, sequences, and meaningful exceptions.

Illustrative anecdotes, repeated prose, and details that can be reconstructed reliably usually do not merit separate cards.

### Card structure

Each card has one clear retrieval target. Independent targets are separated, while structures that only make sense together remain combined. A process whose steps depend on their order may deserve a sequence card rather than isolated fragments.

A source reference supports later verification without bloating the answer.

### Card inbox

`card-inbox.md` is a temporal and organizational buffer. Cards can accumulate across pages, sessions, subsections, a chapter, or a coherent portion of a long chapter.

New material does not need immediate spaced repetition because it is still fresh and older published material may already require review. Staging allows study to continue until the new cards form a meaningful review unit.

## Publication architecture

### Conceptual boundaries

Publication follows the structure of learning, not an arbitrary card count. A chapter is often natural, while long chapters may be divided at coherent conceptual boundaries and several short sections may be combined.

A batch is ready when:

- a meaningful area is complete;
- the cards belong together;
- the material is no longer being introduced;
- the set works as a standalone review unit.

### Transactional publication

Publishing is a multi-system transaction:

```text
identify unpublished inbox batch
→ propose name, scope, and count
→ obtain authorization when required
→ create Quizlet set
→ record returned identity
→ archive the exact batch
→ clear the corresponding inbox cards
```

The inbox is retained until both Quizlet creation and archival succeed. This ordering prevents card loss.

If Quizlet creation succeeds but archival fails, the set identity is saved when possible, the inbox remains intact, and recovery completes the archive before clearing cards. The system must not create a duplicate set simply because the first set's archival step failed.

The archive is a historical mirror of publication. One archive file corresponds to one Quizlet set and preserves the exact wording that was sent.

## Persistence and checkpoints

The system checkpoints when the learner asks to save, stops, switches books, or completes several pages in a long session.

Checkpoint ordering is deliberate:

```text
append pending understood cards
→ confirm card-inbox write
→ update exact continuation position
→ confirm progress write
```

Saving cards first prevents the bookmark from moving beyond knowledge that was understood but not durably captured.

`progress.md` records both the continuation page and last completed page. If a learner stops partway through a page, that page remains the continuation point with an in-progress status.

## Concurrency model

One writing conversation owns a book workspace at a time. This avoids competing bookmarks and card batches.

When external changes are detected, the latest state is loaded and reconciled before writing. Stale state is never allowed to overwrite newer durable state silently. If two histories cannot be reconciled safely, the learner resolves the ambiguity.

## Recovery model

A fresh conversation restores a book using only durable artifacts:

```text
identify book
→ open its workspace
→ read index.md
→ read progress.md
→ read card-inbox.md
→ resolve page mappings
→ load the current section PDF and image
→ continue with one question
```

Old chat history can improve continuity when available, but it is not required for correctness.

Each book maintains an independent source, bookmark, active card batch, and archive. Studying several books concurrently means maintaining several separate linear streams.

## Failure semantics

The system prefers explicit suspension over silent degradation.

- Missing Google Drive or Quizlet capability prevents the session from starting.
- A PDF without a usable outline cannot enter the initial preparation workflow; the system does not fabricate structure.
- Failed extraction or validation prevents generated source from being uploaded.
- An incomplete upload is not represented as a prepared book.
- Missing source artifacts leave progress unchanged.
- Ambiguous page mappings are reported rather than guessed.
- Failed card writes prevent the bookmark from advancing.
- Failed Quizlet creation leaves the inbox intact.
- Successful Quizlet creation followed by failed archival enters a recoverable partial-publication state.
- Conflicting concurrent state is reconciled before further writes.

These rules protect the learner's durable history and prevent false claims about what has been studied or published.

## End-to-end cycle

For every active session:

```text
verify external capabilities
→ restore exact study state
→ load the section PDF and current page image
→ name the page and ask one question
→ discuss until understanding is sufficient
→ capture worthwhile durable knowledge
→ continue through the source
→ checkpoint cards and progress
→ repeat
```

At a natural publication boundary:

```text
complete a coherent learning unit
→ verify the staged batch
→ authorize publication
→ create the Quizlet set
→ archive the exact cards
→ clear the published inbox batch
→ continue learning
```

## Governing invariant

Use the source to decide what is true.

Use one active question to decide what the learner should attend to.

Use conversation to build understanding.

Use flashcards to preserve important knowledge that already makes sense.

Use the inbox to separate current learning from later review.

Use Quizlet for long-term retrieval practice.

Use durable workspace state to make the entire process resumable.
