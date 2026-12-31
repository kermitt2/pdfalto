"""Which graphics files are written, for each graphics option (#128).

The PDF is built at run time: one page with a 16x16 RGB image XObject (larger
than the 8x8 below which pdfalto ignores bitmaps) and a filled rectangle, so a
default run writes one .png and one .svg.
"""

from __future__ import annotations

import re

import pdfalto


def _graphics_pdf() -> bytes:
    content = b"q 100 0 0 100 72 600 cm /Im1 Do Q\n0 0 1 rg 72 400 200 100 re f\n"
    pixels = bytes([255, 0, 0]) * (16 * 16)
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /XObject << /Im1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /XObject /Subtype /Image /Width 16 /Height 16 "
        b"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Length "
        + str(len(pixels)).encode() + b" >>\nstream\n" + pixels + b"\nendstream",
        b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"endstream",
    ]

    out = bytearray(b"%PDF-1.4\n")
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


def _run(tmp_path, *args):
    pdf = tmp_path / "graphics.pdf"
    pdf.write_bytes(_graphics_pdf())
    result = pdfalto.convert(pdf, tmp_path / "out.xml", extra_args=args)
    data_dir = tmp_path / "out.xml_data"
    files = sorted(p.suffix for p in data_dir.iterdir()) if data_dir.is_dir() else []
    illustrations = re.findall(r"<Illustration [^>]*>", result.read_text())
    return files, illustrations


def _by_type(illustrations, kind):
    return [i for i in illustrations if f'TYPE="{kind}"' in i]


def test_default_writes_bitmap_and_vector_files(tmp_path):
    files, illustrations = _run(tmp_path)
    assert files == [".png", ".svg"]
    assert all("FILEID=" in i for i in illustrations)


def test_no_bitmap_image_keeps_vector_files_and_bitmap_coordinates(tmp_path):
    files, illustrations = _run(tmp_path, "-noBitmapImage")
    assert files == [".svg"]
    (image,) = _by_type(illustrations, "image")
    assert "FILEID=" not in image
    assert 'HPOS="72"' in image and 'WIDTH="100"' in image
    (svg,) = _by_type(illustrations, "svg")
    assert re.search(r'FILEID="[^"]*\.svg"', svg)


def test_only_graphs_coord_writes_no_files(tmp_path):
    files, illustrations = _run(tmp_path, "-onlyGraphsCoord")
    assert files == []
    assert len(illustrations) == 2
    assert not any("FILEID=" in i for i in illustrations)


def test_no_bitmap_image_is_exposed_in_python(tmp_path):
    pdf = tmp_path / "graphics.pdf"
    pdf.write_bytes(_graphics_pdf())
    result = pdfalto.convert(pdf, tmp_path / "out.xml", no_bitmap_image=True)
    assert "-noBitmapImage" in result.cmd
