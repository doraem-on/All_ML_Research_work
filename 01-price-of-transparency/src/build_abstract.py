"""Optional editable Word export of submission/abstract.md. Requires python-docx."""
import re
from pathlib import Path
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.opc.part import Part
from docx.opc.packuri import PackURI
from docx.opc.constants import CONTENT_TYPE, RELATIONSHIP_TYPE
from docx.enum.style import WD_STYLE_TYPE

BASE = Path(__file__).resolve().parents[1] / "submission"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def notes(doc, items):
    part = Part(PackURI("/word/footnotes.xml"), CONTENT_TYPE.WML_FOOTNOTES, package=doc.part.package)
    doc.part.relate_to(part, RELATIONSHIP_TYPE.FOOTNOTES)
    xml = [f'<w:footnotes xmlns:w="{W}" xmlns:r="{R}">']
    for i, label in [(-1, "separator"), (0, "continuationSeparator")]:
        xml.append(f'<w:footnote w:type="{label}" w:id="{i}"><w:p><w:r><w:{label}/></w:r></w:p></w:footnote>')
    for i, line in items:
        xml.append(f'<w:footnote w:id="{i}"><w:p><w:pPr><w:pStyle w:val="FootnoteText"/></w:pPr>'
                   '<w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:footnoteRef/></w:r>')
        for token in re.split(r'(\[[^]]+\]\([^)]+\)|\*[^*]+\*)', " "+line):
            if not token:
                continue
            link = re.fullmatch(r'\[(.+)\]\((.+)\)', token)
            style = ""
            if link:
                token, url = link.groups()
                rid = part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
                xml.append(f'<w:hyperlink r:id="{rid}">')
                style = '<w:color w:val="164F65"/><w:u w:val="single"/>'
            elif token.startswith("*"):
                token = token.strip("*")
                style = "<w:i/>"
            xml.append(f'<w:r><w:rPr>{style}</w:rPr><w:t xml:space="preserve">{escape(token)}</w:t></w:r>')
            if link:
                xml.append('</w:hyperlink>')
        xml.append('</w:p></w:footnote>')
    part._blob = ("".join(xml)+"</w:footnotes>").encode()


def main():
    md = (BASE / "abstract.md").read_text()
    title, rest = md.split("## Extended abstract")
    body, after = rest.split("**Keywords**")
    words = len(re.sub(r"\[\^\d+\]", "", body).split())
    assert 400 <= words <= 500
    doc = Document()
    doc.core_properties.title = title.strip("# \n")
    doc.core_properties.author = ""
    doc.core_properties.comments = ""
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    sec.top_margin, sec.bottom_margin = Inches(.78), Inches(.77)
    sec.left_margin = sec.right_margin = Inches(.84)
    doc.styles.add_style("Footnote Text", WD_STYLE_TYPE.PARAGRAPH)
    for name, size, gap in [("Normal", 11.5, 5), ("Title", 17, 7), ("Heading 1", 13, 5),
                             ("Footnote Text", 9.5, 1)]:
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.font.bold = name in ("Title", "Heading 1")
        for font in style.element.xpath(".//w:rFonts"):
            for key in list(font.attrib):
                if "theme" in key.lower():
                    del font.attrib[key]
        for el in style.element.xpath(".//w:pBdr | .//w:rPr/w:spacing"):
            el.getparent().remove(el)
        fmt = style.paragraph_format
        fmt.line_spacing = 1.06 if name == "Normal" else 1.0
        fmt.space_after, fmt.space_before = Pt(gap), Pt(0)
    doc.add_paragraph(doc.core_properties.title, "Title")
    doc.add_paragraph("Extended abstract", "Heading 1")
    for para in body.strip().split("\n\n"):
        p = doc.add_paragraph()
        for text in re.split(r"(\[\^\d+\])", para):
            if text.startswith("[^"):
                r = p.add_run()
                r.font.superscript = True
                note = OxmlElement("w:footnoteReference")
                note.set(qn("w:id"), text[2:-1])
                r._r.append(note)
            else:
                p.add_run(text)
    p = doc.add_paragraph()
    p.add_run("Keywords   ").bold = True
    p.add_run(after.strip().splitlines()[0])
    for run in p.runs:
        run.font.size = Pt(10.5)
    notes(doc, re.findall(r"^\[\^(\d+)\]: (.+)$", after, re.M))
    doc.save(BASE / "abstract.docx")
    print(f"Abstract body: {words} whitespace-separated words")


if __name__ == "__main__":
    main()
