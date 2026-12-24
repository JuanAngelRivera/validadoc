
from datetime import datetime
from src.dataset.dataset_manager import DatasetManager


class PageController:

    def __init__(self):

        self.dataset = DatasetManager()

    def save_page(
        self,
        page_data,
        page_type,
        valuation,
        price
    ):

        if page_type not in ("B/N", "COLOR"):
            raise ValueError("Tipo de impresion invalido.")

        if not 1 <= int(valuation) <= 5:
            raise ValueError("La valoracion debe estar entre 1 y 5.")

        price = float(price)

        if price < 0:
            raise ValueError("El precio no puede ser negativo.")

        record = {
            "document_id": page_data["document_id"],
            "page_number": page_data["page_number"],
            **page_data["features"],
            "page_type": page_type,
            "valuation": int(valuation),
            "price_mxn": round(price, 2),
            "created_at": datetime.now().isoformat()
        }

        self.dataset.add_record(record)

        return True
