from datetime import datetime
from django.conf import settings
from functools import partial

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import letter, A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm, cm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle


def obj_list(rpt_headers, rpt_data):
    rows = [[] for _ in range(len(rpt_data))]
    for i in range(len(rpt_data)):
        for j in rpt_headers:
            rows[i].append(rpt_data[i][j])
    return rows


class PrintPDF:
    def __init__(self, buffer, pagesize, rpt_filter, filename, rpt_headers, rpt_data):
        self.buffer = buffer
        if pagesize == "A4":
            self.pagesize = A4
        elif pagesize == "Letter":
            self.pagesize = letter
        self.width, self.height = self.pagesize
        self.rpt_filter = rpt_filter
        self.filename = filename
        self.rpt_headers = rpt_headers
        self.rpt_data = rpt_data

    @staticmethod
    def _header_footer(canvas, doc, rpt_title, rpt_filter):
        canvas.saveState()
        styles = getSampleStyleSheet()
        title = Paragraph("<u>%s</u>" % rpt_title, styles["Heading1"])
        w, h = title.wrap(doc.width, doc.topMargin)
        title.drawOn(canvas, doc.width / 2, doc.height + doc.topMargin - h / 2)
        header = Table(
            rpt_filter,
            colWidths=[doc.width / 8, doc.width / 8 * 3] * int(len(rpt_filter[0]) / 2),
            rowHeights=[0.2 * inch] * len(rpt_filter),
            hAlign="LEFT",
        )
        # header.setStyle(TableStyle([('INNERGRID', (0, 0), (-1, -1), .5, colors.black)]))
        w, h = header.wrap(doc.width, doc.topMargin)
        header.drawOn(canvas, doc.leftMargin, doc.height + 50)
        canvas.restoreState()

    def print_rpt(self):
        buffer = self.buffer
        doc = SimpleDocTemplate(
            buffer,
            rightMargin=50,
            leftMargin=50,
            topMargin=130,
            bottomMargin=50,
            pagesize=landscape(self.pagesize),
        )
        elements = []
        table_data = [list(self.rpt_headers)] + obj_list(
            self.rpt_headers, self.rpt_data
        )
        # print(list(self.rpt_headers))
        # print(obj_list(self.rpt_headers, self.rpt_data))
        if self.filename == "Cardholder Report":
            colwidths = [doc.width / 6] * 3 + [doc.width / 12] * 5
            rowheights = [0.3 * inch] * len(table_data)
        else:
            colwidths = [doc.width / len(table_data[0])] * len(table_data[0])
            rowheights = [0.3 * inch] * len(table_data)
        rpt_table = Table(
            table_data, colwidths, rowheights, repeatRows=1, hAlign="LEFT"
        )
        rpt_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.darkcyan),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTSIZE", (0, 0), (-1, 0), 11),
                    ("FONTSIZE", (0, 1), (-1, -1), 9),
                    ("INNERGRID", (0, 0), (-1, 0), 0.25, colors.white),
                    ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
                ]
            )
        )
        elements.append(rpt_table)
        doc.build(
            elements,
            onFirstPage=partial(
                self._header_footer, rpt_title=self.filename, rpt_filter=self.rpt_filter
            ),
            onLaterPages=partial(
                self._header_footer, rpt_title=self.filename, rpt_filter=self.rpt_filter
            ),
            canvasmaker=NumberedCanvas,
        )
        pdf = buffer.getvalue()
        buffer.close()
        return pdf


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        """add page info to each page (page x of y)"""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.setFont("Helvetica-Oblique", 9)
        self.drawRightString(
            250 * mm,
            10 * mm + (0.2 * inch),
            "Page %d of %d" % (self._pageNumber, page_count),
        )
