
import fitz
from PIL import Image
import io


class PDFRenderer:

    def __init__(self, dpi=120):
        self.dpi = dpi

    def render_page(self, page):
        """
        Convierte una pagina PDF en una imagen RGB.
        """

        scale = self.dpi / 72

        matrix = fitz.Matrix(scale, scale)

        pixmap = page.get_pixmap(
            matrix=matrix,
            colorspace=fitz.csRGB,
            alpha=False
        )

        image_bytes = pixmap.tobytes("png")

        image = Image.open(
            io.BytesIO(image_bytes)
        ).convert("RGB")

        return image
