"""Create report/reference.docx (styles for pandoc): 11 pt body, numbered-heading look, caption styles, footer page numbers."""
import subprocess
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE = Path(__file__).parent
NAVY = RGBColor(0x12, 0x35, 0x5B)


def field(run, instr):
    for t, txt in (("begin", None), (None, instr), ("end", None)):
        if t:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        run._r.append(e)


def main():
    out = HERE / "reference.docx"
    data = subprocess.run(["pandoc", "-o", str(out), "--print-default-data-file", "reference.docx"], check=True)
    d = Document(out)
    class _S:
        def __init__(self, styles): self.styles = styles
        def __getitem__(self, name):
            for x in self.styles:
                if x.name == name:
                    return x
            raise KeyError(name)
    st = _S(d.styles)

    def setf(name, size=None, bold=None, color=None, italic=None, font="Calibri", before=None, after=None, keep=None):
        try:
            s = st[name]
        except KeyError:
            return
        s.font.name = font
        s.element.rPr.rFonts.set(qn("w:eastAsia"), font) if s.element.rPr is not None and s.element.rPr.rFonts is not None else None
        if size: s.font.size = Pt(size)
        if bold is not None: s.font.bold = bold
        if italic is not None: s.font.italic = italic
        if color is not None: s.font.color.rgb = color
        pf = s.paragraph_format
        if before is not None: pf.space_before = Pt(before)
        if after is not None: pf.space_after = Pt(after)
        if keep: pf.keep_with_next = True

    for n in ("Normal", "Body Text", "First Paragraph", "Compact"):
        setf(n, 11, before=0, after=6)
    st["Body Text"].paragraph_format.line_spacing = 1.15
    st["First Paragraph"].paragraph_format.line_spacing = 1.15
    st["Compact"].font.size = Pt(10)
    setf("Heading 1", 18, True, NAVY, before=18, after=8, keep=True)
    st["Heading 1"].paragraph_format.page_break_before = True
    setf("Heading 2", 14, True, NAVY, before=12, after=4, keep=True)
    setf("Heading 3", 12, True, RGBColor(0x1B, 0x8A, 0x8F), before=8, after=3, keep=True)
    setf("Title", 28, True, NAVY, after=6)
    setf("Subtitle", 14, False, RGBColor(0x5C, 0x66, 0x70))
    setf("Image Caption", 10, False, RGBColor(0x44, 0x44, 0x44), italic=True, before=2, after=10)
    setf("Table Caption", 10, True, RGBColor(0x44, 0x44, 0x44), before=8, after=3, keep=True)
    setf("Captioned Figure", 11)
    setf("Block Text", 11, italic=True)
    setf("Source Code", 9.5, font="Consolas")
    try:
        setf("Verbatim Char", 10, font="Consolas")
    except Exception:
        pass
    for s in d.sections:
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.left_margin = s.right_margin = Cm(2.3)
        s.top_margin = s.bottom_margin = Cm(2.3)
        p = s.footer.paragraphs[0] if s.footer.paragraphs else s.footer.add_paragraph()
        p.text = ""
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run("Page "); r.font.size = Pt(9)
        r2 = p.add_run(); r2.font.size = Pt(9); field(r2, "PAGE")
    d.save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
