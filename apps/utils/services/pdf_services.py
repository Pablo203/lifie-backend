from weasyprint import HTML
from django.http import HttpRequest
from django.template.loader import render_to_string
from typing import Any

class PDFService:
    def __init__(self, request: HttpRequest, template_name: str, arguments: dict[str, Any]) -> None:
        self.request = request
        self.template_name = template_name
        self.context = arguments

    def generate_pdf(self) -> bytes:
        html_string = render_to_string(self.template_name, self.context)
        html = HTML(string=html_string, base_url=self.request.build_absolute_uri())
        return html.write_pdf()