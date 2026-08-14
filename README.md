# Guided Study

Guided Study is a Codex plugin for preparing and studying books. It converts uploaded outlined PDFs into multimodal study workspaces, guides a learner through the prepared pages one purposeful question at a time, stages durable knowledge as flashcards, and publishes coherent review sets to Quizlet.

The learning system and its design rationale are documented in [ARCHITECTURE.md](ARCHITECTURE.md).

## Prerequisites

Both workflows require Codex with plugin support and a connected Google Drive capability with read and write access.

Guided book study additionally requires:

- a connected Quizlet capability that can create sets;
- a prepared book workspace in the required Google Drive layout.

Preparing a new PDF instead requires:

- Python with `pypdf` or `PyPDF2`;
- Poppler's `pdftoppm` executable.

The bundled Codex PDF runtime normally supplies these local dependencies. An uploaded PDF must contain a usable navigational outline; the initial preparation workflow does not infer chapter structure from page content.

Codex plugins cannot currently declare dependencies on other plugins or connectors. Each Guided Study skill therefore checks its own external capabilities at runtime. Guided book study stops if either Google Drive or Quizlet is unavailable. PDF preparation requires Google Drive but does not require Quizlet.

Guided Study does not include an MCP server and does not provide a local-file or manual-export fallback.

## Repository layout

```text
guided-study/
├── README.md
├── ARCHITECTURE.md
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

## Development setup

1. Clone or copy this repository.
2. Install a current Python 3 interpreter for the bundled Codex validation tools.
3. Install the extractor's Python dependency when it is not already provided by the Codex runtime:

   ```powershell
   python -m pip install -r `
     ".\plugins\guided-study\skills\prepare-book-for-study\scripts\requirements.txt"
   ```

4. Install Poppler or use the native Poppler executable included with the Codex PDF runtime.
5. Confirm that the Codex CLI is available:

   ```powershell
   codex --version
   ```

6. Run the validation commands described below.
7. Add the repository marketplace and install the plugin.
8. Start a new Codex task for every installation or update test so newly loaded skills are used.

No build step is required. PDF preparation runs the bundled Python extraction script at task time.

## Validation

From the repository root on Windows PowerShell, run:

```powershell
python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" `
  ".\plugins\guided-study\skills\guide-book-study"

python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" `
  ".\plugins\guided-study\skills\prepare-book-for-study"

python "$env:USERPROFILE\.codex\skills\.system\plugin-creator\scripts\validate_plugin.py" `
  ".\plugins\guided-study"
```

All validation commands must succeed before installation or publication.

Run the extractor tests with a Python runtime containing `pypdf`:

```powershell
python ".\plugins\guided-study\skills\prepare-book-for-study\scripts\test_pdf_extract_multimodal.py"
```

Also search for unfinished scaffold markers:

```powershell
rg "\[TODO|PLACEHOLDER:" .
```

## Installing locally

Register this repository as a local marketplace:

```powershell
codex plugin marketplace add "C:\path\to\guided-study"
```

Install the plugin from that marketplace:

```powershell
codex plugin add guided-study@guided-study
```

Confirm that Codex can see it:

```powershell
codex plugin list
```

Then start a new task and invoke the skill explicitly during initial testing:

```text
Use $guide-book-study to continue studying my prepared book.
```

To prepare an uploaded PDF:

```text
Use $prepare-book-for-study to prepare this uploaded PDF for guided study.
```

## Testing

Test with disposable study data rather than a live book workspace until write behavior has been verified.

Cover at least these scenarios:

1. Both dependencies are available and an existing book resumes at the exact saved page.
2. Google Drive is unavailable; the session identifies the dependency and stops without state changes.
3. Quizlet is unavailable; the session identifies the dependency and stops without state changes.
4. The learner gives an incomplete answer and the same active question is maintained.
5. A page boundary requires two consecutive pages in view.
6. A checkpoint appends cards before advancing progress.
7. Metadata and rendered content disagree; progress remains unchanged.
8. Quizlet publication succeeds and the exact batch is archived before the inbox is cleared.
9. Quizlet publication succeeds but archival fails; the set identity is preserved and duplicate publication is prevented.
10. A fresh task reconstructs the study position from Google Drive without relying on chat history.
11. An outlined PDF produces one shared image per source page, split PDFs, section mappings, a manifest, and an index.
12. A PDF without a usable outline fails without creating or changing a Drive workspace.
13. New-book preparation creates empty study-state artifacts only after validated extraction.
14. Reprocessing replaces generated source while preserving progress, pending cards, and archives.
15. An incomplete upload is reported as incomplete and is never presented as ready to study.

## Updating a local installation

After changing the plugin, validate it and update the manifest cachebuster with the Codex plugin-creator helper:

```powershell
python "$env:USERPROFILE\.codex\skills\.system\plugin-creator\scripts\update_plugin_cachebuster.py" `
  ".\plugins\guided-study"
```

Reinstall it from the registered marketplace:

```powershell
codex plugin add guided-study@guided-study
```

Start a new task before testing the update.

## Publishing

Before publishing a release:

1. Review `ARCHITECTURE.md` and ensure runtime behavior still implements the system it specifies.
2. Update the version in `plugins/guided-study/.codex-plugin/plugin.json` using semantic versioning.
3. Confirm that publisher and interface metadata are correct.
4. Run skill and plugin validation.
5. Complete the scenario test matrix against disposable data.
6. Commit the exact marketplace and plugin contents together.
7. Tag the release and publish the repository or release archive through the intended distribution channel.

Recipients can clone the published repository, register its root as a marketplace, and install `guided-study@guided-study`.
