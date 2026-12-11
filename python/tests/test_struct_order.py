"""-structOrder: blocks of a tagged PDF follow the structure tree, not the drawing order."""

from __future__ import annotations

import xml.etree.ElementTree as ET

import pdfalto

ALTO = "{http://www.loc.gov/standards/alto/ns-v3#}"


def _pdf(objects: list[bytes]) -> bytes:
    out = bytearray(b"%PDF-1.7\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref_offset = len(out)
    out += b"xref\n0 %d\n" % (len(objects) + 1)
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += b"%010d 00000 n \n" % offset
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1,
        xref_offset,
    )
    return bytes(out)


def _tagged_pdf() -> bytes:
    """One page drawing an untagged running head, then the second paragraph, then the
    first: the structure tree lists the first paragraph (MCID 0, an integer kid) before
    the second (MCID 1, a marked-content reference)."""
    content = (
        b"/Artifact BMC BT /F1 10 Tf 72 760 Td (Running head) Tj ET EMC\n"
        b"/P <</MCID 1>> BDC BT /F1 12 Tf 72 300 Td (Second paragraph) Tj ET EMC\n"
        b"/P <</MCID 0>> BDC BT /F1 12 Tf 72 600 Td (First paragraph) Tj ET EMC\n"
    )
    return _pdf([
        b"<< /Type /Catalog /Pages 2 0 R /StructTreeRoot 6 0 R /MarkInfo << /Marked true >> >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R /StructParents 0 >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"endstream",
        b"<< /Type /StructTreeRoot /K [7 0 R 8 0 R] >>",
        b"<< /Type /StructElem /S /P /P 6 0 R /Pg 3 0 R /K 0 >>",
        b"<< /Type /StructElem /S /P /P 6 0 R /K << /Type /MCR /Pg 3 0 R /MCID 1 >> >>",
    ])


def _footnote_pdf() -> bytes:
    """A page drawn in reading order: a paragraph, then its footnote at the foot of the page.
    As Word does, the footnote is a custom /Footnote element (RoleMap Footnote -> Note) nested
    inside the citing paragraph, between the paragraph's first and second part."""
    content = (
        b"/P <</MCID 0>> BDC BT /F1 12 Tf 72 700 Td (Body text with a callout) Tj ET EMC\n"
        b"/P <</MCID 1>> BDC BT /F1 12 Tf 72 500 Td (Body text after the callout) Tj ET EMC\n"
        b"/Footnote <</MCID 2>> BDC BT /F1 8 Tf 72 80 Td (The footnote text) Tj ET EMC\n"
    )
    return _pdf([
        b"<< /Type /Catalog /Pages 2 0 R /StructTreeRoot 6 0 R /MarkInfo << /Marked true >> >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R /StructParents 0 >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"endstream",
        b"<< /Type /StructTreeRoot /K [7 0 R] /RoleMap << /Footnote /Note >> >>",
        b"<< /Type /StructElem /S /P /P 6 0 R /Pg 3 0 R /K [0 8 0 R 1] >>",
        b"<< /Type /StructElem /S /Footnote /P 7 0 R /Pg 3 0 R /K 2 >>",
    ])


def _blocks(xml_path) -> list[str]:
    root = ET.parse(xml_path).getroot()
    return [
        " ".join(s.get("CONTENT") for s in block.iter(ALTO + "String"))
        for block in root.iter(ALTO + "TextBlock")
    ]


def test_blocks_follow_drawing_order_by_default(tmp_path):
    pdf = tmp_path / "tagged.pdf"
    pdf.write_bytes(_tagged_pdf())
    result = pdfalto.convert(pdf, tmp_path / "out.xml")
    assert _blocks(result.alto) == ["Running head", "Second paragraph", "First paragraph"]


def test_struct_order_follows_structure_tree(tmp_path):
    pdf = tmp_path / "tagged.pdf"
    pdf.write_bytes(_tagged_pdf())
    result = pdfalto.convert(pdf, tmp_path / "out.xml", struct_order=True)
    assert "-structOrder" in result.cmd
    # the untagged running head keeps its slot, the paragraphs swap
    assert _blocks(result.alto) == ["Running head", "First paragraph", "Second paragraph"]


def test_struct_order_leaves_untagged_pdf_alone(sample_pdf, tmp_path):
    plain = pdfalto.convert(sample_pdf, tmp_path / "plain.xml")
    ordered = pdfalto.convert(sample_pdf, tmp_path / "ordered.xml", struct_order=True)
    assert _blocks(ordered.alto) == _blocks(plain.alto)


def test_struct_order_puts_notes_after_the_body(tmp_path):
    pdf = tmp_path / "footnote.pdf"
    pdf.write_bytes(_footnote_pdf())
    result = pdfalto.convert(pdf, tmp_path / "out.xml", struct_order=True)
    # tree order would put the footnote between the two parts of the paragraph
    assert _blocks(result.alto) == [
        "Body text with a callout",
        "Body text after the callout",
        "The footnote text",
    ]
