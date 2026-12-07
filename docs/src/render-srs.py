"""Render the DockXI SRS from Markdown into Word.

Usage (from the project root):
    python docs/src/render-srs.py --out docs/dockxi-srs-v<M>.<m>.docx

Reads docs/src/srs.md (front matter + body) and docs/src/srs-template.docx
(cover, theme, header and footer). Only the standard library is needed.
Supported Markdown: # ## ### headings, paragraphs, "- " bullets, pipe tables,
``` code blocks, **bold** and `code` inline. Each # heading starts a new page.
Never edit the rendered .docx by hand: edit srs.md and render again.
"""

import argparse
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
TEXT_WIDTH = 10080  # twips between the page margins
FONT = 'w:ascii="TH Sarabun New" w:hAnsi="TH Sarabun New" w:cs="TH Sarabun New" w:eastAsia="TH Sarabun New"'
MONO = (
    'w:ascii="Consolas" w:hAnsi="Consolas" w:cs="TH Sarabun New" w:eastAsia="Consolas"'
)
BORDER = "".join(
    f'<w:{s} w:val="single" w:sz="4" w:color="E2E2E0"/>'
    for s in ("top", "left", "bottom", "right")
)


def split_source(text: str) -> tuple[dict[str, str], str]:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL).lstrip()
    meta = {}
    if text.startswith("---"):
        block, text = text[3:].split("\n---", 1)
        for line in block.strip().splitlines():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    return meta, text


def runs(
    text: str, size: int | None = None, bold: bool = False, color: str | None = None
) -> str:
    """Turn inline **bold** and `code` into Word runs."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append(runs(part[2:-2], size, True, color))  # bold may hold `code`
            continue
        is_code = part.startswith("`") and part.endswith("`")
        if is_code:
            part = part[1:-1]
        props = f"<w:rFonts {MONO if is_code else FONT}/>"
        if bold:
            props += "<w:b/><w:bCs/>"
        if color:
            props += f'<w:color w:val="{color}"/>'
        sz = (size - 4 if size else 18) if is_code else size
        if sz:
            props += f'<w:sz w:val="{sz}"/><w:szCs w:val="{size or 24}"/>'
        out.append(
            f'<w:r><w:rPr>{props}</w:rPr><w:t xml:space="preserve">{escape(part)}</w:t></w:r>'
        )
    return "".join(out)


def heading(level: int, text: str) -> str:
    before, after = {1: (360, 180), 2: (280, 140), 3: (220, 80)}[level]
    page = "<w:pageBreakBefore/>" if level == 1 else ""
    return (
        f'<w:p><w:pPr>{page}<w:pStyle w:val="Heading{level}"/>'
        f'<w:spacing w:before="{before}" w:after="{after}"/></w:pPr>{runs(text)}</w:p>'
    )


def paragraph(text: str) -> str:
    keep = "<w:keepNext/>" if re.fullmatch(r"\*\*[^*]+\*\*", text) else ""
    return f'<w:p><w:pPr>{keep}<w:spacing w:after="120"/></w:pPr>{runs(text)}</w:p>'


def bullet(text: str) -> str:
    return (
        '<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="2"/></w:numPr>'
        f'<w:spacing w:after="60"/></w:pPr>{runs(text)}</w:p>'
    )


def code_block(lines: list[str]) -> str:
    parts = []
    for i, line in enumerate(lines):
        if i:
            parts.append("<w:r><w:br/></w:r>")
        parts.append(
            f'<w:r><w:rPr><w:rFonts {MONO}/><w:sz w:val="18"/><w:szCs w:val="22"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(line)}</w:t></w:r>'
        )
    return f'<w:p><w:pPr><w:shd w:val="clear" w:color="auto" w:fill="F5F5F5"/><w:spacing w:after="120"/></w:pPr>{"".join(parts)}</w:p>'


def column_widths(rows: list[list[str]]) -> list[int]:
    cols = len(rows[0])
    weights = []
    for c in range(cols):
        lengths = [len(r[c]) if c < len(r) else 0 for r in rows]
        avg = sum(lengths) / len(lengths)
        weights.append(min(max(avg * 0.6 + max(lengths) * 0.4, 4), 80))
    total = sum(weights)
    widths = [int(TEXT_WIDTH * w / total) for w in weights]
    widths[-1] += TEXT_WIDTH - sum(widths)
    return widths


def table(rows: list[list[str]]) -> str:
    widths = column_widths(rows)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    xml_rows = []
    for i, row in enumerate(rows):
        row = row + [""] * (len(widths) - len(row))
        fill = "1C1C1E" if i == 0 else ("FFFFFF" if i % 2 else "F7F7F5")
        cells = []
        for w, text in zip(widths, row):
            content = runs(
                text, size=22, bold=i == 0, color="FFFFFF" if i == 0 else None
            )
            cells.append(
                f'<w:tc><w:tcPr><w:tcW w:type="dxa" w:w="{w}"/><w:tcBorders>{BORDER}</w:tcBorders>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>'
                '<w:tcMar><w:top w:type="dxa" w:w="80"/><w:bottom w:type="dxa" w:w="80"/></w:tcMar></w:tcPr>'
                f'<w:p><w:pPr><w:spacing w:before="0" w:after="0"/></w:pPr>{content}</w:p></w:tc>'
            )
        header = (
            "<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>"
            if i == 0
            else "<w:trPr><w:cantSplit/></w:trPr>"
        )
        xml_rows.append(f"<w:tr>{header}{''.join(cells)}</w:tr>")
    spacer = '<w:p><w:pPr><w:spacing w:before="0" w:after="120"/></w:pPr></w:p>'
    return (
        f'<w:tbl><w:tblPr><w:tblW w:type="dxa" w:w="{TEXT_WIDTH}"/><w:tblLayout w:type="fixed"/></w:tblPr>'
        f"<w:tblGrid>{grid}</w:tblGrid>{''.join(xml_rows)}</w:tbl>{spacer}"
    )


def split_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def body_xml(text: str) -> str:
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out.append(code_block(lines[i + 1 : j]))
            i = j + 1
        elif m := re.match(r"(#{1,3}) (.+)", line):
            out.append(heading(len(m.group(1)), m.group(2)))
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.fullmatch(r"\|[\s:|-]+\|?", lines[i].strip()):
                    rows.append(split_row(lines[i]))
                i += 1
            out.append(table(rows))
        elif line.startswith("- "):
            out.append(bullet(line[2:]))
            i += 1
        else:
            out.append(paragraph(line))
            i += 1
    return "".join(out)


def render(src: Path, template: Path, out: Path) -> None:
    meta, text = split_source(src.read_text(encoding="utf-8"))
    status = meta.get("status", "")
    version = f"v{meta['version']}" + (f" · {status}" if status else "")
    values = {
        "doc_id": meta["doc_id"],
        "app_version": meta["app_version"],
        "title_th": meta["title_th"],
        "title_en": meta["title_en"],
        "tagline": meta["tagline"],
        "info_line": f"{meta['doc_id']}   ·   {version}   ·   {meta['date']}   ·   ต้นฉบับ {meta['source']}",
        "header_right": f"{meta['doc_id']}  ·  {version}",
    }
    with (
        zipfile.ZipFile(template) as zin,
        zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout,
    ):
        for name in zin.namelist():
            data = zin.read(name)
            if name in ("word/document.xml", "word/header1.xml"):
                xml = data.decode("utf-8")
                for key, value in values.items():
                    xml = xml.replace(f"{{{{{key}}}}}", escape(value))
                xml = xml.replace("{{body}}", body_xml(text))
                data = xml.encode("utf-8")
            zout.writestr(name, data)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--src", type=Path, default=HERE / "srs.md")
    parser.add_argument("--template", type=Path, default=HERE / "srs-template.docx")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    render(args.src, args.template, args.out)
    print(f"rendered {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
