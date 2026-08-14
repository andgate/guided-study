import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

from pypdf import PdfReader, PdfWriter


MODULE_PATH = Path(__file__).with_name("pdf_extract_multimodal.py")
SPEC = importlib.util.spec_from_file_location("pdf_extract_multimodal", MODULE_PATH)
assert SPEC and SPEC.loader
multimodal = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = multimodal
SPEC.loader.exec_module(multimodal)


def make_test_pdf(path: Path) -> None:
    writer = PdfWriter()
    for _ in range(5):
        writer.add_blank_page(width=612, height=792)
    chapter_one = writer.add_outline_item("Chapter 1 (Foundations)", 0)
    writer.add_outline_item("1.1 First topic", 0, parent=chapter_one)
    writer.add_outline_item("1.2 Second topic", 2, parent=chapter_one)
    writer.add_outline_item("Chapter 2", 4)
    writer.add_metadata({"/Title": "Book With Spaces (Test)"})
    with path.open("wb") as stream:
        writer.write(stream)


def fake_renderer(pdf_path, cache_dir, page_count, dpi, jpeg_quality, executable):
    del pdf_path, dpi, jpeg_quality, executable
    rendered = {}
    for page_index in range(page_count):
        image = cache_dir / f"fake-{page_index + 1:04d}.jpg"
        image.write_bytes(b"\xff\xd8\xff\xd9")
        rendered[page_index] = image
    return rendered


class TestPDFExtractMultimodal(unittest.TestCase):
    def test_sanitize_component_is_deterministic_and_windows_safe(self):
        value = multimodal.sanitize_component('Topic: A/B? (test)')
        self.assertEqual(value, "Topic AB (test)")
        long_value = "x" * 200
        self.assertEqual(
            multimodal.sanitize_component(long_value),
            multimodal.sanitize_component(long_value),
        )
        self.assertLessEqual(len(multimodal.sanitize_component(long_value)), 72)

    def test_outline_ranges_follow_same_or_higher_level_and_handle_duplicates(self):
        with tempfile.TemporaryDirectory() as temp:
            pdf_path = Path(temp) / "outline.pdf"
            make_test_pdf(pdf_path)
            roots = multimodal.build_outline_model(PdfReader(str(pdf_path)))
            nodes = multimodal.flatten_nodes(roots)
            ranges = [(node.title, node.start_page, node.end_page) for node in nodes]
            self.assertEqual(
                ranges,
                [
                    ("Chapter 1 (Foundations)", 0, 3),
                    ("1.1 First topic", 0, 1),
                    ("1.2 Second topic", 2, 3),
                    ("Chapter 2", 4, 4),
                ],
            )

    def test_workspace_generation_rerun_and_user_state_preservation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pdf_path = root / "Source Book (Draft).pdf"
            study_dir = root / "Book Workspace (Test)"
            study_dir.mkdir()
            make_test_pdf(pdf_path)

            (study_dir / "progress.md").write_text("progress stays\n", encoding="utf-8")
            (study_dir / "card-inbox.md").write_text("cards stay\n", encoding="utf-8")
            archive = study_dir / "archive"
            archive.mkdir()
            (archive / "note.md").write_text("archive stays\n", encoding="utf-8")
            old_source = study_dir / "source"
            old_source.mkdir()
            (old_source / "stale.txt").write_text("replace me", encoding="utf-8")

            first = multimodal.process_book(
                pdf_path, study_dir, render_function=fake_renderer
            )
            second = multimodal.process_book(
                pdf_path, study_dir, render_function=fake_renderer
            )

            self.assertEqual(first["outline_sections"], 4)
            self.assertEqual(second["outline_sections"], 4)
            self.assertFalse((study_dir / "source" / "stale.txt").exists())
            self.assertEqual(
                (study_dir / "progress.md").read_text(encoding="utf-8"),
                "progress stays\n",
            )
            self.assertEqual(
                (study_dir / "card-inbox.md").read_text(encoding="utf-8"),
                "cards stay\n",
            )
            self.assertEqual(
                (archive / "note.md").read_text(encoding="utf-8"),
                "archive stays\n",
            )

            chapter_dir = study_dir / "source" / "01 Chapter 1 (Foundations)"
            section_dir = chapter_dir / "01 1.1 First topic"
            self.assertTrue((chapter_dir / "section.pdf").is_file())
            self.assertTrue((section_dir / "section.pdf").is_file())
            self.assertEqual(
                sorted(
                    path.name
                    for path in (study_dir / "source" / "pages").glob("*.jpg")
                ),
                [
                    "pdf-page-0001.jpg",
                    "pdf-page-0002.jpg",
                    "pdf-page-0003.jpg",
                    "pdf-page-0004.jpg",
                    "pdf-page-0005.jpg",
                ],
            )

            section_pdf = PdfReader(str(section_dir / "section.pdf"))
            self.assertEqual(len(section_pdf.pages), 2)
            metadata = json.loads(
                (section_dir / "section.json").read_text(encoding="utf-8")
            )
            self.assertEqual(metadata["original_pdf_start_index"], 0)
            self.assertEqual(metadata["original_pdf_end_page"], 2)
            self.assertEqual(metadata["images"][1]["split_pdf_page"], 2)
            self.assertEqual(metadata["images"][1]["original_pdf_page"], 2)
            self.assertEqual(
                metadata["images"][1]["image"],
                "source/pages/pdf-page-0002.jpg",
            )

            manifest = json.loads(
                (study_dir / "source" / "manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["rendering"]["dpi"], 200)
            self.assertEqual(manifest["rendering"]["quality"], 90)

            index = (study_dir / "index.md").read_text(encoding="utf-8")
            self.assertIn("# Book With Spaces (Test)", index)
            self.assertIn("## 1 Chapter 1 (Foundations)", index)
            self.assertIn("### 1.1 1.1 First topic", index)
            self.assertIn("Original PDF pages: 1-2 (indices 0-1)", index)
            self.assertIn("pdf-page-0001.jpg", index)


if __name__ == "__main__":
    unittest.main()
