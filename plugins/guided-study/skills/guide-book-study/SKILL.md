---
name: guide-book-study
description: Guide a learner linearly through a prepared book using one purposeful reading question at a time, discussion-based clarification, durable Google Drive progress, staged flashcards, and Quizlet publication. Use when the learner asks to start, continue, resume, save, or stop a guided book-study session; study named prepared pages or sections; turn understood material into cards; inspect study progress; or publish a coherent study-card batch.
---

# Guide Book Study

Guide attentive reading through one prepared book at a time. Build understanding in conversation before preserving selected knowledge as flashcards.

## Require dependencies

Make dependency verification the first substantive action for every request that triggers this skill, including requests to inspect or save existing progress. Complete it before asking which book the learner means, reading any workspace artifact, or discussing study content.

Confirm that the current session exposes callable tools that can both:

1. Read and write the learner's Google Drive study workspace.
2. Create Quizlet sets.

Treat both capabilities as hard session prerequisites. The plugin format cannot enforce these dependencies, so perform the check behaviorally. Do not infer availability from the user's request, a previous session, an installed-plugin claim, or the possibility that a connector could be enabled later. A dependency is available only when the required capability is callable in the current session.

If either capability is missing or cannot be verified, identify every unavailable dependency, state that Guided Study cannot continue in this session, and stop. Do not ask which book the learner means, inspect source material, ask a study question, change durable state, substitute local files, or offer a manual export workflow.

If a required capability becomes unavailable during a session, report the exact failure and stop before making further state changes.

## Restore the study position

When starting, continuing, saving, stopping, or recovering a book, read [references/workspace-contract.md](references/workspace-contract.md) completely before touching durable state.

When the learner has not identified the book, ask which prepared book they want to study. Then:

1. Locate its folder beneath the shared `study` folder in Google Drive.
2. Read `index.md`, `progress.md`, and `card-inbox.md`.
3. Resolve the current section, continuation page, source PDF, and rendered image.
4. Preserve existing state if any required artifact or mapping is unavailable.

For a new prepared book, ask whether to include meaningful front matter only when the choice is genuinely ambiguous. Otherwise begin with the first substantive content and initialize an exact continuation position.

## Load authoritative source material

Before locating or presenting pages, read [references/source-navigation.md](references/source-navigation.md) completely.

Load the current section PDF once. Add rendered page images progressively as the learner advances. Use the PDF text and the rendered images together; never treat extracted text as a substitute for diagrams, equations, tables, layout, or other visual meaning.

Tell the learner which original page or pages to read and present exactly one active question.

## Guide understanding

Use this loop:

1. Ask one concrete question about an important idea on the named page or consecutive pages.
2. Wait for the learner's response.
3. Start from their answer.
4. If it is incomplete or incorrect, remain on the same question. Give a hint, explanation, or narrower prompt and let them try again.
5. If they ask a question, answer it fully, then return to the active study question.
6. Once their answer is correct and sufficient, decide whether the page needs another sequential question or whether to advance.
7. Load the next page image only when advancing.

Keep exactly one active study question. A narrower follow-up that helps resolve it remains part of that question. Ask an application or prediction question only after the current question has been resolved; it then becomes the new active question.

Follow explicit learner requests to skip, change pace, move on, switch modes, or stop. Record the resulting position exactly. Briefly identify blank or administrative pages and advance unless the learner asks to inspect them.

Treat the learner's strongest current understanding as the useful outcome. Do not preserve their temporary mistakes as knowledge merely because those mistakes appeared earlier in the conversation.

## Capture and publish durable knowledge

Before selecting cards, checkpointing, ending a session, or publishing, read [references/card-lifecycle.md](references/card-lifecycle.md) completely.

Create cards only from knowledge the learner now understands. Maintain pending cards during the conversation and append them to `card-inbox.md` at a checkpoint. Prefer a compact, high-value card batch over exhaustive coverage.

At a natural conceptual boundary, propose a Quizlet set name, scope, and card count. Obtain confirmation unless automatic publication is already authorized. Preserve the inbox until Quizlet creation and archival have both succeeded.

## Save and stop safely

At every checkpoint, save pending cards before updating `progress.md`. Checkpoint when the learner asks to save, says they are stopping, switches books, or has completed several pages in a long session.

When stopping:

1. Stop the active question.
2. Save cards for material already understood.
3. Save the exact continuation point and last completed page.
4. Propose publication only when the completed material forms a coherent review unit.

Never advance saved progress beyond material the learner actually completed.
