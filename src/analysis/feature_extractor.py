
import numpy as np


class FeatureExtractor:

    def extract(self, image, page):
        """
        Extrae características visuales y CMYK
        de una página PDF.
        """

        # Convertir imagen a RGB y normalizar entre 0 y 1
        rgb = np.asarray(
            image.convert("RGB"),
            dtype=np.float32
        ) / 255.0

        # Separar canales RGB
        r = rgb[:, :, 0]
        g = rgb[:, :, 1]
        b = rgb[:, :, 2]

        # Calcular canal K (negro)
        maximum_rgb = np.maximum(
            np.maximum(r, g),
            b
        )

        k = 1.0 - maximum_rgb

        # Evitar divisiones entre cero
        denominator = np.maximum(1.0 - k, 1e-8)

        # Calcular canales CMY
        c = np.clip((1.0 - r - k) / denominator, 0, 1)
        m = np.clip((1.0 - g - k) / denominator, 0, 1)
        y = np.clip((1.0 - b - k) / denominator, 0, 1)

        # Promedios CMYK
        c_avg = float(np.mean(c))
        m_avg = float(np.mean(m))
        y_avg = float(np.mean(y))
        k_avg = float(np.mean(k))

        # Análisis RGB
        rgb_uint8 = np.asarray(
            image.convert("RGB"),
            dtype=np.uint8
        )

        maximum = rgb_uint8.max(axis=2)
        minimum = rgb_uint8.min(axis=2)

        brightness = rgb_uint8.mean(axis=2)

        # Píxeles con contenido no blanco
        non_white = np.any(rgb_uint8 < 245, axis=2)

        # Píxeles con presencia de color
        color_pixels = (
            (maximum - minimum > 25) &
            (brightness < 245)
        )

        # Píxeles oscuros y aproximadamente neutros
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
