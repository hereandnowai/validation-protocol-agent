"""Document extraction: PDF, Word, Excel -> text chunks that keep their source location."""
import re
from pathlib import Path

from .models import Chunk

SUPPORTED = (".pdf", ".docx", ".xlsx")
MAX_BYTES = 20 * 1024 * 1024
HEADING = re.compile(r"^\d+(\.\d+)*\s+[A-Z][^.]{0,60}$")


class ExtractionError(Exception):
    """The document cannot be used. The message says why; nothing is guessed."""


def extract(path: Path) -> list[Chunk]:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        raise ExtractionError(f"unsupported file type '{suffix}'. Drawings and images need manual review.")
    if not path.exists() or path.stat().st_size == 0:
        raise ExtractionError("file is missing or empty")
    if path.stat().st_size > MAX_BYTES:
        raise ExtractionError("file is larger than the 20 MB prototype limit")
    try:
        chunks = {".pdf": _pdf, ".docx": _docx, ".xlsx": _xlsx}[suffix](path)
    except ExtractionError:
        raise
    except Exception as exc:  # corrupt or password-protected files
        raise ExtractionError(f"could not read the file ({type(exc).__name__})") from exc
    if not chunks:
        raise ExtractionError("no extractable text (scanned image or empty). Manual review needed.")
    return chunks


def _pdf(path: Path) -> list[Chunk]:
    from pypdf import PdfReader

    out = []
    section = ""
    for number, page in enumerate(PdfReader(str(path)).pages, 1):
        buffer = ""

        def flush():
            nonlocal buffer
            if buffer.strip():
                ref = f"p. {number}" + (f", section {section}" if section else "")
                for sentence in re.split(r"(?<=\.)\s+(?=[A-Z])", buffer.strip()):
                    out.append(Chunk(sentence.strip(), ref))
            buffer = ""

        for line in (page.extract_text() or "").splitlines():
            line = line.strip()
            if HEADING.match(line):
                flush()
                section = line
                continue
            buffer += " " + line
            if line.endswith((".", ":")):
                flush()
        flush()
    return out


def _docx(path: Path) -> list[Chunk]:
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    doc = Document(str(path))
    out, section, table_no = [], "", 0
    for element in doc.element.body.iterchildren():
        if element.tag.endswith("}p"):
            para = Paragraph(element, doc)
            text = para.text.strip()
            if not text:
                continue
            if para.style.name.startswith(("Heading", "Title")):
                section = text
                continue
            out.append(Chunk(text, f"section '{section}'" if section else "document start"))
        elif element.tag.endswith("}tbl"):
            table_no += 1
            table = Table(element, doc)
            header = [c.text.strip().lower() for c in table.rows[0].cells]
            for n, row in enumerate(table.rows[1:], 2):
                data = {h: c.text.strip() for h, c in zip(header, row.cells)}
                out.append(Chunk(" | ".join(v for v in data.values() if v),
                                 f"section '{section}', table {table_no} row {n}", data))
    return out


def _xlsx(path: Path) -> list[Chunk]:
    from openpyxl import load_workbook

    out = []
    for ws in load_workbook(str(path), data_only=True, read_only=True).worksheets:
        header = None
        for n, row in enumerate(ws.iter_rows(values_only=True), 1):
            values = ["" if v is None else str(v).strip() for v in row]
            filled = [v for v in values if v]
            if not filled:
                continue
            if header is None:
                if len(filled) > 1:
                    header = [v.lower() for v in values]
                continue
            data = {h: v for h, v in zip(header, values) if h}
            out.append(Chunk(" | ".join(filled), f"sheet '{ws.title}' row {n}", data))
    return out
