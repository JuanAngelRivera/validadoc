
import numpy as np


class FeatureExtractor:

    def extract(self, image, page):
        """
        Extrae caracteristicas visuales y CMYK
        de una pagina PDF.
        """

        # Convertir RGB a CMYK
        cmyk_image = image.convert("CMYK")

        pixels = np.asarray(
            cmyk_image,
            dtype=np.float32
        ) / 255.0

        # Separar canales
        c = pixels[:, :, 0]
        m = pixels[:, :, 1]
        y = pixels[:, :, 2]
        k = pixels[:, :, 3]

        # Promedios CMYK
        c_avg = float(np.mean(c))
        m_avg = float(np.mean(m))
        y_avg = float(np.mean(y))
        k_avg = float(np.mean(k))

        # Convertir a RGB para analizar colores
        rgb = np.asarray(
            image,
            dtype=np.uint8
        )

        maximum = rgb.max(axis=2)
        minimum = rgb.min(axis=2)

        brightness = rgb.mean(axis=2)

        # Pixeles con contenido no blanco
        non_white = np.any(rgb < 245, axis=2)

        # Pixeles con presencia de color
        color_pixels = (
            (maximum - minimum > 25) &
            (brightness < 245)
        )

        # Pixeles oscuros y aproximadamente neutros
        black_pixels = (
            (brightness < 180) &
            ((maximum - minimum) < 25)
        )

        # Coberturas
        color_coverage = float(
            np.mean(color_pixels)
        )

        black_coverage = float(
            np.mean(black_pixels)
        )

        non_white_ratio = float(
            np.mean(non_white)
        )

        # Cobertura estimada de tinta
        ink_coverage = float(
            np.mean(c + m + y + k)
        )

        # Dimensiones originales del PDF
        width_mm = page.rect.width * 25.4 / 72
        height_mm = page.rect.height * 25.4 / 72

        return {
            "c_avg": c_avg,
            "m_avg": m_avg,
            "y_avg": y_avg,
            "k_avg": k_avg,
            "ink_coverage": ink_coverage,
            "color_coverage": color_coverage,
            "black_coverage": black_coverage,
            "non_white_ratio": non_white_ratio,
            "page_width_mm": width_mm,
            "page_height_mm": height_mm
        }
