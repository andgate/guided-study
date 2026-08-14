# Card Lifecycle

Read this document before selecting or saving cards, ending a session, proposing publication, publishing to Quizlet, or recovering a partial publication.

## Contents

- Understanding before recall
- Card selection
- Card construction
- Card inbox
- Publication boundaries
- Quizlet publication transaction
- Archive and failure recovery

## Understanding before recall

Keep learning and retrieval in separate phases:

```text
source → question → reading → attempted explanation → discussion → understanding
understanding → durable-knowledge selection → recall prompt → card inbox → Quizlet
```

Do not use flashcards to make the learner discover what a concept means. Create them only after the concept makes sense.

Use the learner's best current understanding when it produces clear wording, while keeping the source authoritative. Do not create a card merely to memorialize an earlier mistake. Create a card for the correct distinction or mechanism when it deserves recall.

## Card selection

Every card creates future review work. Select compact, durable knowledge with meaningful retrieval value, such as:

- central concepts and definitions;
- mechanisms and causal relationships;
- important distinctions and system relationships;
- ordered procedures, commands, formulas, rules, and constraints;
- facts that genuinely require recall;
- prerequisites for later material;
- important visual information;
- classifications, sequences, exceptions, and relationships that are difficult to reconstruct.

Usually omit illustrative anecdotes, disposable examples, repeated prose, and details that can be reconstructed reliably on demand.

## Card construction

Give each card a clear retrieval target. Keep the front specific enough to identify what must be recalled. Make the back sufficient but practical to review.

Split genuinely independent retrieval targets into focused cards. Preserve a combined structure when components only make sense together, such as an ordered process.

Use this representation:

```markdown
### Card

**Q:** What is the purpose of X?

**A:** X does ...

**Source:** Chapter 4, pp. 137-138
```

Include a concise source reference for verification and correction.

## Card inbox

Use `card-inbox.md` as the staging area between learning and spaced repetition. Allow it to accumulate across pages, sessions, subsections, a chapter, or a coherent part of a long chapter.

Keep one card per retrieval target. At a checkpoint, append pending cards as one batch before advancing `progress.md`.

Do not clear or rewrite existing inbox material except as part of a completed publication transaction.

## Publication boundaries

Publish according to conceptual structure rather than a fixed card count.

A good boundary has these properties:

- the learner finished a meaningful area;
- the cards belong together conceptually;
- the material is no longer mid-introduction;
- the set works as a standalone review unit.

A chapter is often appropriate. Split a long chapter at coherent conceptual boundaries or combine several short, closely related sections.

## Quizlet publication transaction

When a batch is ready:

1. Read the complete inbox and archive to identify unpublished material.
2. Choose a clear set name.
3. Tell the learner the proposed name, scope, and card count.
4. Obtain confirmation unless automatic publication is already authorized.
5. Create one Quizlet set from the complete batch.
6. Retain the returned set name, URL, or identifier.
7. Archive the exact published batch with the set identity and publication date when available.
8. Clear only the cards represented by that successfully created archive.

Do not clear the inbox merely because Quizlet creation was attempted.

## Archive and failure recovery

Keep one archive file for each published Quizlet set. Name the file after the actual set name, adjusted only for filesystem validity. Store the exact published wording and the set identity.

Use the archive for traceability, reconstruction, and duplicate-publication prevention.

If Quizlet creation fails, leave the inbox intact and report the failure.

If Quizlet creation succeeds but archival fails:

1. Leave the inbox intact.
2. Record the Quizlet set identity in `progress.md` when Google Drive remains writable.
3. Stop before attempting another publication.
4. Resume by creating the missing archive, verifying it, and only then clearing the corresponding inbox cards.

Never create a second set merely because the first set's local archival step failed.
