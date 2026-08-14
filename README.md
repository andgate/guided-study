# Guided Study

Guided Study is a skills-only plugin for attentive, resumable book learning. It prepares outlined PDFs as multimodal study workspaces, guides the learner through the source one purposeful question at a time, stages understood knowledge as flashcards, and publishes coherent review sets to Quizlet.

The learning system and its rationale are specified in [ARCHITECTURE.md](ARCHITECTURE.md). The repository also contains [study-agent.md](study-agent.md), a live standalone prompt that is maintained independently of the plugin.

## Project status

Guided Study is currently an early release intended for local development and testing.

Publishing this repository on GitHub makes its source and repo marketplace distributable. It does **not** automatically publish the plugin to the universal ChatGPT and Codex Plugins Directory. Public availability on ChatGPT web and mobile requires a separate OpenAI submission, review, approval, and publication.

Guided Study contains two skills:

- `guide-book-study`: starts, continues, saves, and publishes a guided reading session.
- `prepare-book-for-study`: converts an uploaded outlined PDF into the multimodal Google Drive workspace expected by the study skill.

The plugin does not include an MCP server.

## Requirements

### Guided book study

The current session must expose callable capabilities that can:

- read and write the learner's Google Drive;
- create Quizlet sets.

Both are hard prerequisites. Guided Study cannot declare or install these dependencies for the user. If either capability is missing, the study skill reports the missing dependency and stops before reading the book or changing state. It does not substitute local files or a manual card export.

### PDF preparation

Preparing a book requires:

- an uploaded PDF with a usable navigational outline;
- Google Drive read and write access;
- Python with `pypdf` or `PyPDF2`;
- Poppler's native `pdftoppm` executable.

PDF preparation does not require Quizlet. The initial workflow does not infer chapters from typography, OCR, headings, or a table of contents when the PDF has no usable outline.

The bundled extraction script defaults to 200 DPI RGB JPEG pages at JPEG quality 90.

## Install for local testing on Windows

These instructions use the Windows desktop app with Codex. The Codex CLI is not required.

1. Clone the repository:

   ```powershell
   git clone https://github.com/andgate/guided-study.git
   ```

2. In the desktop app, select **Add new project** and open the cloned `guided-study` folder.
3. Restart the desktop app so it discovers the repo marketplace at `.agents/plugins/marketplace.json`.
4. Open the **Plugins Directory** from Work or Codex.
5. Select the **Guided Study** marketplace source and install **Guided Study**.
6. Start a new task after installation. Newly installed or updated skills should be tested in a fresh task.

Initial test prompts:

```text
Use $guide-book-study to continue studying my prepared book.
```

```text
Use $prepare-book-for-study to prepare this uploaded PDF for guided study.
```

If the marketplace does not appear, confirm that the repository folder itself is open as the project, verify that `.agents/plugins/marketplace.json` exists, and restart the desktop app.

## Use the standalone prompt

The standalone prompt is an active, independently maintained way to use the study workflow in ChatGPT conversations. It is not generated from the plugin skills and may evolve separately from them.

Use either approach:

- copy and paste [study-agent.md](study-agent.md) into the conversation;
- with the Google Drive connector available, ask ChatGPT to retrieve `study/study-agent.md` from Drive.

The path `G:\My Drive\study\study-agent.md` is a Windows-mounted local path. It is useful on that computer but is not portable to ChatGPT web or mobile. Use the Drive-relative path `study/study-agent.md` on those surfaces.

The standalone prompt still depends on Google Drive and Quizlet capabilities. Keeping it in this repository makes its ongoing changes reviewable and version-controlled without making it part of the plugin package.

## Prepare a PDF

The preparation skill runs:

```text
plugins/guided-study/skills/prepare-book-for-study/scripts/pdf_extract_multimodal.py
```

For a new book, successful preparation uploads:

```text
study/
└── Book Name/
    ├── index.md
    ├── progress.md
    ├── card-inbox.md
    ├── archive/
    └── source/
        ├── manifest.json
        ├── pages/
        └── section directories
```

For an existing book, reprocessing may replace only `index.md` and `source/`. It preserves `progress.md`, `card-inbox.md`, and `archive/`.

A book is not reported as ready until extraction output and the uploaded Drive inventory have both been verified.

## Development setup

No build step is required.

Install the extractor's Python dependency when necessary:

```powershell
python -m pip install -r `
  ".\plugins\guided-study\skills\prepare-book-for-study\scripts\requirements.txt"
```

Install Poppler separately if the desktop runtime does not already provide a native `pdftoppm.exe`.

The repository marketplace and plugin package are located at:

```text
.agents/plugins/marketplace.json
plugins/guided-study/.codex-plugin/plugin.json
```

The `.codex-plugin` directory name is OpenAI's required compatibility path for universal plugin manifests; it does not mean the packaged skills are limited to Codex.

## Validation

From a Codex task opened on this repository, ask:

```text
Use $skill-creator to validate both Guided Study skills, then use
$plugin-creator to validate the Guided Study plugin.
```

Run the extractor unit tests with a Python runtime containing `pypdf`:

```powershell
python ".\plugins\guided-study\skills\prepare-book-for-study\scripts\test_pdf_extract_multimodal.py"
```

Check for unfinished scaffold markers:

```powershell
rg "\[TODO|PLACEHOLDER:" plugins .agents
```

All validation and tests must pass before release or submission.

## Test matrix

Use disposable book data until live write behavior has been verified.

1. Both dependencies are available and an existing book resumes at the exact saved page.
2. Google Drive is unavailable; guided study reports the dependency and makes no state changes.
3. Quizlet is unavailable; guided study reports the dependency and makes no state changes.
4. An incomplete answer preserves the same active question.
5. Content crossing a page boundary is studied with both pages in view.
6. A checkpoint saves understood cards before advancing progress.
7. Conflicting metadata and rendered content leave progress unchanged.
8. Quizlet publication succeeds and the exact batch is archived before the inbox is cleared.
9. Quizlet publication succeeds but archival fails; its identity is preserved and duplicate publication is prevented.
10. A fresh conversation reconstructs the study position from Drive.
11. Available prior conversation context improves continuity without overriding newer Drive state.
12. An outlined PDF produces shared page images, split PDFs, mappings, a manifest, and an index.
13. A PDF without a usable outline fails without creating or changing a Drive workspace.
14. New-book preparation creates study-state artifacts only after validated extraction.
15. Reprocessing replaces generated source while preserving study state.
16. An incomplete upload is never presented as ready to study.

## Update a local installation

After pulling or making changes:

1. Validate both skills and the plugin.
2. Run the relevant tests.
3. Restart the desktop app so it refreshes the marketplace source.
4. Reinstall or refresh Guided Study from the Plugins Directory.
5. Start a new task for verification.

The desktop app installs a cached copy of a marketplace plugin rather than loading the source directory live, so restarting and refreshing are important during development.

## Distribution

### GitHub and repo marketplace

This repository includes a repo marketplace. Recipients can clone the repository, open its root as a desktop-app project, restart the app, and install Guided Study from the Plugins Directory.

Repo and personal marketplaces are intended for authoring, testing, and private distribution. Their availability may differ by product surface. They are separate from OpenAI's universal public directory.

### ChatGPT web and mobile

Public plugins use one universal Plugins Directory shared by ChatGPT and Codex. Once OpenAI approves and the publisher releases Guided Study there, users with access can install it from the Plugins tab and use it in supported ChatGPT web, desktop, and mobile conversations.

Before that approval, publishing a GitHub release does not make the plugin installable from the public directory on web or mobile. The independently maintained standalone prompt remains available for personal cross-device use.

### Public submission

OpenAI accepts skills-only plugin submissions; an MCP server is not required.

A public submission currently requires:

- an OpenAI Platform organization role with **Apps Management: Write**;
- a verified individual or business publisher identity;
- public listing, website, support, privacy, and terms information;
- final skill bundles and realistic starter prompts;
- at least five positive and three negative test cases;
- OpenAI review and approval.

Review timelines vary. After approval, the publisher chooses when to publish the approved plugin.

## Release checklist

1. Review `ARCHITECTURE.md` and confirm the implementation still follows the learning system.
2. Review `study-agent.md` separately when releasing changes to the standalone prompt.
3. Update the semantic version in `plugins/guided-study/.codex-plugin/plugin.json`.
4. Confirm publisher and install-surface metadata.
5. Validate both skills and the plugin.
6. Run the extractor tests and applicable live scenarios.
7. Commit the plugin and marketplace contents together.
8. Tag and publish the GitHub release.
9. For public ChatGPT distribution, submit or update the reviewed plugin separately.

## Repository layout

```text
guided-study/
├── README.md
├── ARCHITECTURE.md
├── study-agent.md
├── .agents/
│   └── plugins/
│       └── marketplace.json
└── plugins/
    └── guided-study/
        ├── .codex-plugin/
        │   └── plugin.json
        └── skills/
            ├── guide-book-study/
            │   ├── SKILL.md
            │   ├── agents/
            │   │   └── openai.yaml
            │   └── references/
            │       ├── workspace-contract.md
            │       ├── source-navigation.md
            │       └── card-lifecycle.md
            └── prepare-book-for-study/
                ├── SKILL.md
                ├── agents/
                │   └── openai.yaml
                ├── references/
                │   └── preparation-contract.md
                └── scripts/
                    ├── pdf_extract_multimodal.py
                    ├── requirements.txt
                    └── test_pdf_extract_multimodal.py
```

## Official OpenAI documentation

- [Use plugins in ChatGPT and Codex](https://learn.chatgpt.com/docs/plugins)
- [Package and distribute plugins](https://developers.openai.com/plugins/build/plugins)
- [Submit plugins for public review](https://developers.openai.com/plugins/deploy/submission)
- [Windows desktop app](https://learn.chatgpt.com/docs/windows/windows-app)
