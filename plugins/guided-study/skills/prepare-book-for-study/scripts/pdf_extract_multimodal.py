#!/usr/bin/env python3
"""Prepare an outlined PDF for a multimodal study workspace.

The source PDF outline remains authoritative. Each outline node becomes a
directory containing a split PDF, rendered page images, and navigational
metadata. The workspace-level ``source`` directory and ``index.md`` are
generated artifacts; ``progress.md``, ``card-inbox.md``, and ``archive`` are
never modified.

Example:
    python pdf_extract_multimodal.py book.pdf --study-dir "G:\\My Drive\\study\\Book"
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Optional

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:  # Preserve compatibility with environments using PyPDF2.
    from PyPDF2 import PdfReader, PdfWriter  # type: ignore[no-redef]


DEFAULT_DPI = 200
DEFAULT_JPEG_QUALITY = 90
GENERATED_SOURCE_DIR = "source"
GENERATED_INDEX_FILE = "index.md"


@dataclass
class OutlineNode:
    """A navigational outline item with an inclusive source-page range."""

    title: str
    number: tuple[int, ...]
    level: int
    start_page: int
    end_page: int = -1
    start_label: Optional[str] = None
    end_label: Optional[str] = None
    children: list["OutlineNode"] = field(default_factory=list)
    relative_dir: Optional[Path] = None

    @property
    def number_text(self) -> str:
        return ".".join(str(part) for part in self.number)

    @property
    def page_count(self) -> int:
        return self.end_page - self.start_page + 1


def sanitize_component(value: str, max_length: int = 72) -> str:
    """Return a deterministic Windows-safe path component."""

    value = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", str(value))
    value = re.sub(r"\s+", " ", value).strip(" .")
    value = value or "Untitled"
    if len(value) <= max_length:
        return value
    digest = hashlib.sha1(value.encode("utf-8")).hexdigest()[:8]
    return f"{value[: max_length - 9].rstrip()}-{digest}"


def load_pdf(pdf_path: os.PathLike[str] | str) -> PdfReader:
    """Validate and load a PDF, raising a useful error on failure."""

    path = Path(pdf_path)
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Invalid file format: {path} is not a PDF")
    if not path.is_file():
        raise FileNotFoundError(f"PDF does not exist: {path}")
    return PdfReader(str(path))


def _destination_page(reader: PdfReader, item: Any) -> Optional[int]:
    try:
        page = reader.get_destination_page_number(item)
    except Exception as exc:
        logging.warning("Skipping outline item with unreadable destination: %s", exc)
        return None
    if page is None or page < 0 or page >= len(reader.pages):
        logging.warning("Skipping outline item with invalid page destination: %r", page)
        return None
    return page


def _outline_title(item: Any) -> str:
    title = getattr(item, "title", None)
    if title is None and isinstance(item, dict):
        title = item.get("/Title") or item.get("title")
    return str(title or "Untitled")


def _parse_outline_level(
    reader: PdfReader,
    items: list[Any],
    parent_number: tuple[int, ...] = (),
    level: int = 0,
) -> list[OutlineNode]:
    """Parse pypdf's item/list outline representation into an explicit tree."""

    nodes: list[OutlineNode] = []
    position = 0
    sibling_number = 0
    while position < len(items):
        item = items[position]
        if isinstance(item, list):
            orphaned = _parse_outline_level(
                reader, item, parent_number=parent_number, level=level
            )
            nodes.extend(orphaned)
            sibling_number += len(orphaned)
            position += 1
            continue

        sibling_number += 1
        page = _destination_page(reader, item)
        number = parent_number + (sibling_number,)
        children: list[OutlineNode] = []
        if position + 1 < len(items) and isinstance(items[position + 1], list):
            children = _parse_outline_level(
                reader,
                items[position + 1],
                parent_number=number,
                level=level + 1,
            )
            position += 1

        if page is None:
            nodes.extend(children)
        else:
            nodes.append(
                OutlineNode(
                    title=_outline_title(item),
                    number=number,
                    level=level,
                    start_page=page,
                    children=children,
                )
            )
        position += 1
    return nodes


def flatten_nodes(nodes: Iterable[OutlineNode]) -> list[OutlineNode]:
    flattened: list[OutlineNode] = []
    for node in nodes:
        flattened.append(node)
        flattened.extend(flatten_nodes(node.children))
    return flattened


def build_outline_model(reader: PdfReader) -> list[OutlineNode]:
    """Build the outline tree and apply the extractor's range semantics."""

    outline = getattr(reader, "outline", None) or getattr(reader, "outlines", None)
    if not outline:
        raise ValueError("No outline found in the PDF")

    roots = _parse_outline_level(reader, list(outline))
    flattened = flatten_nodes(roots)
    if not flattened:
        raise ValueError("The PDF outline contains no usable page destinations")

    labels = getattr(reader, "page_labels", None)
    total_pages = len(reader.pages)
    for index, node in enumerate(flattened):
        next_boundary = total_pages
        for candidate in flattened[index + 1 :]:
            if candidate.level <= node.level:
                next_boundary = candidate.start_page
                break
        # Duplicate destinations occur in real-world PDFs. Keep each item useful
        # by giving it at least its destination page instead of an empty range.
        node.end_page = max(node.start_page, next_boundary - 1)
        if labels and len(labels) == total_pages:
            node.start_label = str(labels[node.start_page])
            node.end_label = str(labels[node.end_page])
        else:
            node.start_label = str(node.start_page + 1)
            node.end_label = str(node.end_page + 1)

    _assign_relative_directories(roots)
    return roots


def _assign_relative_directories(
    nodes: Iterable[OutlineNode], parent: Path = Path()
) -> None:
    for node in nodes:
        component = f"{node.number[-1]:02d} {sanitize_component(node.title)}"
        node.relative_dir = parent / component
        _assign_relative_directories(node.children, node.relative_dir)


def locate_pdftoppm(explicit_path: Optional[os.PathLike[str] | str] = None) -> str:
    """Locate the Poppler renderer, including the bundled Codex runtime."""

    candidates: list[Optional[str]] = [
        str(explicit_path) if explicit_path else None,
        os.environ.get("PDFTOPPM_PATH"),
        shutil.which("pdftoppm"),
        str(
            Path.home()
            / ".cache"
            / "codex-runtimes"
            / "codex-primary-runtime"
            / "dependencies"
            / "native"
            / "poppler"
            / "Library"
            / "bin"
            / "pdftoppm.exe"
        ),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    raise FileNotFoundError(
        "pdftoppm was not found. Install Poppler, set PDFTOPPM_PATH, "
        "or pass --pdftoppm."
    )


def render_source_pages(
    pdf_path: Path,
    cache_dir: Path,
    page_count: int,
    dpi: int,
    jpeg_quality: int,
    pdftoppm_path: Optional[os.PathLike[str] | str] = None,
) -> dict[int, Path]:
    """Render every source page once and return a zero-based page map."""

    executable = locate_pdftoppm(pdftoppm_path)
    cache_dir.mkdir(parents=True, exist_ok=True)
    prefix = cache_dir / "source-page"
    command = [
        executable,
        "-jpeg",
        "-r",
        str(dpi),
        "-jpegopt",
        f"quality={jpeg_quality}",
        str(pdf_path),
        str(prefix),
    ]
    creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    subprocess.run(command, check=True, creationflags=creationflags)

    rendered: dict[int, Path] = {}
    pattern = re.compile(r"-(\d+)\.jpg$", re.IGNORECASE)
    for image_path in cache_dir.glob("source-page-*.jpg"):
        match = pattern.search(image_path.name)
        if match:
            rendered[int(match.group(1)) - 1] = image_path
    if set(rendered) != set(range(page_count)):
        missing = sorted(set(range(page_count)) - set(rendered))
        raise RuntimeError(f"Renderer did not produce all source pages; missing {missing[:10]}")
    return rendered


def write_split_pdf(reader: PdfReader, node: OutlineNode, output_path: Path) -> None:
    writer = PdfWriter()
    for page_index in range(node.start_page, node.end_page + 1):
        writer.add_page(reader.pages[page_index])
    writer.add_metadata(
        {
            "/Title": node.title,
            "/Subject": (
                f"Extracted from original PDF pages "
                f"{node.start_page + 1}-{node.end_page + 1}"
            ),
        }
    )
    with output_path.open("wb") as output_file:
        writer.write(output_file)


def _node_record(node: OutlineNode, source_root: Path) -> dict[str, Any]:
    assert node.relative_dir is not None
    relative = source_root / node.relative_dir
    width = max(4, len(str(node.end_page + 1)))
    images = []
    for split_page, original_index in enumerate(
        range(node.start_page, node.end_page + 1), start=1
    ):
        images.append(
            {
                "split_pdf_page": split_page,
                "original_pdf_index": original_index,
                "original_pdf_page": original_index + 1,
                "printed_page_label": None,
                "image": (
                    source_root
                    / "pages"
                    / f"pdf-page-{original_index + 1:0{width}d}.jpg"
                ).as_posix(),
            }
        )
    return {
        "outline_number": node.number_text,
        "title": node.title,
        "level": node.level,
        "original_pdf_start_index": node.start_page,
        "original_pdf_end_index": node.end_page,
        "original_pdf_start_page": node.start_page + 1,
        "original_pdf_end_page": node.end_page + 1,
        "printed_start_label": node.start_label,
        "printed_end_label": node.end_label,
        "split_pdf": (relative / "section.pdf").as_posix(),
        "images_directory": (source_root / "pages").as_posix(),
        "images": images,
    }


def _write_node_outputs(
    reader: PdfReader,
    nodes: Iterable[OutlineNode],
    staging_source: Path,
    labels: list[str],
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    source_root = Path(GENERATED_SOURCE_DIR)
    for node in nodes:
        assert node.relative_dir is not None
        node_dir = staging_source / node.relative_dir
        node_dir.mkdir(parents=True, exist_ok=True)
        write_split_pdf(reader, node, node_dir / "section.pdf")

        record = _node_record(node, source_root)
        for image_record in record["images"]:
            original_index = image_record["original_pdf_index"]
            image_record["printed_page_label"] = labels[original_index]
        with (node_dir / "section.json").open("w", encoding="utf-8", newline="\n") as stream:
            json.dump(record, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        records.append(record)
        records.extend(
            _write_node_outputs(
                reader,
                node.children,
                staging_source,
                labels,
            )
        )
    return records


def _book_title(reader: PdfReader, pdf_path: Path, explicit: Optional[str]) -> str:
    if explicit:
        return explicit
    metadata = reader.metadata or {}
    title = metadata.get("/Title")
    return str(title or pdf_path.stem)


def build_index_markdown(
    title: str,
    pdf_path: Path,
    nodes: Iterable[OutlineNode],
    dpi: int,
    jpeg_quality: int,
) -> str:
    lines = [
        f"# {title}",
        "",
        f"- Source PDF: `{pdf_path.name}`",
        f"- Page images: {dpi} DPI RGB JPEG, quality {jpeg_quality}",
        "- Page numbering below uses 1-based original PDF pages; zero-based indices are in `section.json`.",
        "",
    ]

    def append_nodes(current: Iterable[OutlineNode]) -> None:
        for node in current:
            assert node.relative_dir is not None
            heading = "#" * min(6, node.level + 2)
            base = Path(GENERATED_SOURCE_DIR) / node.relative_dir
            image_base = Path(GENERATED_SOURCE_DIR) / "pages"
            width = max(4, len(str(node.end_page + 1)))
            first_image = image_base / f"pdf-page-{node.start_page + 1:0{width}d}.jpg"
            last_image = image_base / f"pdf-page-{node.end_page + 1:0{width}d}.jpg"
            label_text = node.start_label
            if node.end_label != node.start_label:
                label_text = f"{node.start_label}-{node.end_label}"
            lines.extend(
                [
                    f"{heading} {node.number_text} {node.title}",
                    "",
                    f"- PDF: `{(base / 'section.pdf').as_posix()}`",
                    (
                        f"- Original PDF pages: {node.start_page + 1}-{node.end_page + 1} "
                        f"(indices {node.start_page}-{node.end_page})"
                    ),
                    f"- Printed page labels: {label_text}",
                    f"- Split PDF pages: 1-{node.page_count}",
                    (
                        f"- Images: `{first_image.as_posix()}` through "
                        f"`{last_image.as_posix()}`"
                    ),
                    "",
                ]
            )
            append_nodes(node.children)

    append_nodes(nodes)
    return "\n".join(lines).rstrip() + "\n"


def _replace_generated_outputs(
    workspace: Path, staging_source: Path, index_text: str
) -> None:
    """Atomically install generated outputs without touching user study state."""

    workspace = workspace.resolve()
    destination = workspace / GENERATED_SOURCE_DIR
    backup = workspace / f".{GENERATED_SOURCE_DIR}.previous-{os.getpid()}"
    index_temp = workspace / f".{GENERATED_INDEX_FILE}.tmp-{os.getpid()}"

    if destination.parent != workspace or destination.name != GENERATED_SOURCE_DIR:
        raise RuntimeError("Refusing to replace an unexpected source directory")
    if backup.exists():
        shutil.rmtree(backup)
    index_temp.write_text(index_text, encoding="utf-8", newline="\n")

    had_destination = destination.exists()
    installed_new_source = False
    try:
        if had_destination:
            destination.rename(backup)
        staging_source.rename(destination)
        installed_new_source = True
        os.replace(index_temp, workspace / GENERATED_INDEX_FILE)
    except Exception:
        if installed_new_source and destination.exists():
            destination.rename(staging_source)
        if had_destination and backup.exists():
            backup.rename(destination)
        raise
    finally:
        if index_temp.exists():
            index_temp.unlink()
    if backup.exists():
        shutil.rmtree(backup)


def process_book(
    pdf_path: os.PathLike[str] | str,
    study_dir: os.PathLike[str] | str,
    *,
    title: Optional[str] = None,
    dpi: int = DEFAULT_DPI,
    jpeg_quality: int = DEFAULT_JPEG_QUALITY,
    pdftoppm_path: Optional[os.PathLike[str] | str] = None,
    render_function: Callable[..., dict[int, Path]] = render_source_pages,
) -> dict[str, Any]:
    """Generate and install a study workspace for one source PDF."""

    if dpi < 72 or dpi > 600:
        raise ValueError("DPI must be between 72 and 600")
    if jpeg_quality < 1 or jpeg_quality > 100:
        raise ValueError("JPEG quality must be between 1 and 100")

    source_pdf = Path(pdf_path).resolve()
    workspace = Path(study_dir).resolve()
    if not workspace.is_dir():
        raise FileNotFoundError(f"Study directory does not exist: {workspace}")

    reader = load_pdf(source_pdf)
    roots = build_outline_model(reader)
    flattened = flatten_nodes(roots)
    labels = list(getattr(reader, "page_labels", None) or [])
    if len(labels) != len(reader.pages):
        labels = [str(index + 1) for index in range(len(reader.pages))]
    book_title = _book_title(reader, source_pdf, title)

    staging_root = Path(
        tempfile.mkdtemp(prefix="pdf-multimodal-", dir=str(workspace))
    )
    staging_source = staging_root / GENERATED_SOURCE_DIR
    staging_source.mkdir()
    try:
        with tempfile.TemporaryDirectory(prefix="pdf-render-") as render_temp:
            rendered = render_function(
                source_pdf,
                Path(render_temp),
                len(reader.pages),
                dpi,
                jpeg_quality,
                pdftoppm_path,
            )
            shared_pages = staging_source / "pages"
            shared_pages.mkdir()
            width = max(4, len(str(len(reader.pages))))
            for page_index, image_path in rendered.items():
                destination = (
                    shared_pages / f"pdf-page-{page_index + 1:0{width}d}.jpg"
                )
                shutil.copy2(image_path, destination)
            records = _write_node_outputs(
                reader, roots, staging_source, labels
            )

        manifest = {
            "title": book_title,
            "source_pdf": source_pdf.name,
            "source_page_count": len(reader.pages),
            "rendering": {
                "dpi": dpi,
                "color_space": "RGB",
                "format": "JPEG",
                "quality": jpeg_quality,
            },
            "sections": records,
        }
        with (staging_source / "manifest.json").open(
            "w", encoding="utf-8", newline="\n"
        ) as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)
            stream.write("\n")

        index_text = build_index_markdown(
            book_title, source_pdf, roots, dpi, jpeg_quality
        )
        _replace_generated_outputs(workspace, staging_source, index_text)
    finally:
        if staging_root.exists():
            shutil.rmtree(staging_root)

    return {
        "study_dir": str(workspace),
        "title": book_title,
        "source_pages": len(reader.pages),
        "outline_sections": len(flattened),
        "generated_source": str(workspace / GENERATED_SOURCE_DIR),
        "generated_index": str(workspace / GENERATED_INDEX_FILE),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate split PDFs, page images, and index.md from a PDF outline"
    )
    parser.add_argument("pdf_path", help="Absolute path to the source PDF")
    parser.add_argument(
        "--study-dir",
        required=True,
        help="Existing book study directory whose source/ and index.md are generated",
    )
    parser.add_argument("--title", help="Optional index title override")
    parser.add_argument("--dpi", type=int, default=DEFAULT_DPI)
    parser.add_argument(
        "--jpeg-quality", type=int, default=DEFAULT_JPEG_QUALITY
    )
    parser.add_argument("--pdftoppm", help="Optional path to pdftoppm executable")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        result = process_book(
            args.pdf_path,
            args.study_dir,
            title=args.title,
            dpi=args.dpi,
            jpeg_quality=args.jpeg_quality,
            pdftoppm_path=args.pdftoppm,
        )
    except Exception as exc:
        logging.error("Extraction failed: %s", exc)
        return 1
    logging.info(
        "Generated %(outline_sections)s outline sections from %(source_pages)s pages in %(study_dir)s",
        result,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
