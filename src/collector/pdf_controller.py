
import fitz
import uuid

from src.pdf.renderer import PDFRenderer
from src.analysis.feature_extractor import FeatureExtractor


class PDFController:

    def __init__(self):

        self.document = None
        self.renderer = PDFRenderer(dpi=120)
        self.extractor = FeatureExtractor()

        self.document_id = None
        self.filepath = None

    def load_pdf(self, filepath):

        self.close()

        document = fitz.open(filepath)

        if not document.is_pdf or document.is_encrypted:
            document.close()
            raise ValueError(
                "El documento PDF no es compatible o esta protegido."
            )

        self.document = document
        self.filepath = filepath
        self.document_id = uuid.uuid4().hex

        return len(self.document)

    def get_page_count(self):

        if self.document is None:
            return 0

        return len(self.document)

    def get_page_data(self, page_number):

        if self.document is None:
            raise RuntimeError("No hay ningun PDF cargado.")

        if not 0 <= page_number < len(self.document):
            raise IndexError("Numero de pagina fuera de rango.")

        page = self.document[page_number]

        image = self.renderer.render_page(page)

        features = self.extractor.extract(
            image,
            page
        )

        return {
            "image": image,
            "features": features,
            "page_number": page_number + 1,
            "document_id": self.document_id
        }

    def close(self):

        if self.document is not None:
            self.document.close()

        self.document = None
        self.filepath = None
        self.document_id = None
