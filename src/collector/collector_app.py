
import customtkinter as ctk

from tkinter import filedialog, messagebox
from PIL import Image
from pathlib import Path

from src.collector.pdf_controller import PDFController
from src.collector.page_controller import PageController


ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class CollectorApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("Data Collector")
        self.geometry("1100x760")
        self.minsize(900, 650)

        self.pdf = PDFController()
        self.page_controller = PageController()

        self.current_page = 0
        self.total_pages = 0

        self.saved_pages = set()
        self.page_data = None
        self.current_photo = None

        self._build_interface()

    def _build_interface(self):

        self.primary_color = "#ee497b"
        self.hover_color = "#e7214c"

        # Encabezado
        header = ctk.CTkFrame(self)
        header.pack(fill="x", padx=15, pady=10)

        self.title_label = ctk.CTkLabel(
            header,
            text="Data Collector",
            font=("Arial", 24, "bold")
        )
        self.title_label.pack(
            side="left",
            padx=16,
            pady=16
        )

        self.open_button = ctk.CTkButton(
            header,
            text="Abrir PDF",
            command=self.open_pdf,
            fg_color=self.primary_color,
            hover_color=self.hover_color
        )
        self.open_button.pack(
            side="right",
            padx=15,
            pady=15
        )

        # Informacion del documento
        self.document_label = ctk.CTkLabel(
            self,
            text="Ningun documento cargado",
            font=("Arial", 16)
        )
        self.document_label.pack(pady=5)

        # Contenedor principal
        main = ctk.CTkFrame(self)
        main.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        main.grid_columnconfigure(0, weight=3)
        main.grid_columnconfigure(1, weight=2)
        main.grid_rowconfigure(0, weight=1)

        # Panel izquierdo: visualizacion
        preview_frame = ctk.CTkFrame(main)
        preview_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=10,
            pady=10
        )

        self.page_label = ctk.CTkLabel(
            preview_frame,
            text="Pagina 0 / 0",
            font=("Arial", 18, "bold")
        )
        self.page_label.pack(pady=10)

        self.image_label = ctk.CTkLabel(
            preview_frame,
            text="Carga un documento PDF para comenzar"
        )
        self.image_label.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        navigation = ctk.CTkFrame(preview_frame)
        navigation.pack(fill="x", padx=10, pady=10)

        self.previous_button = ctk.CTkButton(
            navigation,
            text="Anterior",
            command=self.previous_page,
            state="disabled",
            fg_color=self.primary_color,
            hover_color=self.hover_color
        )
        self.previous_button.pack(
            side="left",
            padx=10,
            pady=10
        )

        self.next_button = ctk.CTkButton(
            navigation,
            text="Siguiente",
            command=self.next_page,
            state="disabled",
            fg_color=self.primary_color,
            hover_color=self.hover_color
        )
        self.next_button.pack(
            side="right",
            padx=10,
            pady=10
        )

        # Panel derecho: datos
        data_frame = ctk.CTkScrollableFrame(main)
        data_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=10,
            pady=10
        )

        # Panel de características
        self.features_frame = ctk.CTkFrame(data_frame)
        self.features_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        self.features_placeholder = ctk.CTkLabel(
            self.features_frame,
            text="Esperando documento...",
            font=("Arial", 14),
            text_color="gray"
        )

        self.features_placeholder.pack(
            expand=True,
            pady=30
        )

        ctk.CTkLabel(
            data_frame,
            text="Tipo de impresion",
            font=("Arial", 16, "bold")
        ).pack(pady=(15, 5))

        self.type_selector = ctk.CTkSegmentedButton(
            data_frame,
            values=["B/N", "COLOR"],
            selected_color=self.primary_color,
            selected_hover_color=self.hover_color
        )
        self.type_selector.pack(
            fill="x",
            padx=10,
            pady=5
        )
        self.type_selector.set("B/N")

        ctk.CTkLabel(
            data_frame,
            text="Valoracion del empleado (1 - 5)",
            font=("Arial", 15, "bold")
        ).pack(pady=(15, 5))

        self.valuation_selector = ctk.CTkSegmentedButton(
            data_frame,
            values=["1", "2", "3", "4", "5"],
            selected_color=self.primary_color,
            selected_hover_color=self.hover_color
        )
        self.valuation_selector.pack(
            fill="x",
            padx=10,
            pady=5
        )
        self.valuation_selector.set("3")

        ctk.CTkLabel(
            data_frame,
            text="Precio a cobrar (MXN)",
            font=("Arial", 15, "bold")
        ).pack(pady=(15, 5))

        self.price_entry = ctk.CTkEntry(
            data_frame,
            placeholder_text="Ejemplo: 3.50"
        )
        self.price_entry.pack(
            fill="x",
            padx=10,
            pady=5
        )

        self.save_button = ctk.CTkButton(
            data_frame,
            text="Guardar y siguiente",
            command=self.save_and_next,
            state="disabled",
            height=40,
            fg_color=self.primary_color,
            hover_color=self.hover_color
        )
        self.save_button.pack(
            fill="x",
            padx=10,
            pady=(25, 10)
        )

        self.status_label = ctk.CTkLabel(
            data_frame,
            text="Registros guardados: 0",
            text_color="green"
        )
        self.status_label.pack(pady=10)

    def open_pdf(self):

        filepath = filedialog.askopenfilename(
            title="Seleccionar documento PDF",
            filetypes=[
                ("Documentos PDF", "*.pdf")
            ]
        )

        if not filepath:
            return

        try:

            self.total_pages = self.pdf.load_pdf(filepath)

            self.current_page = 0
            self.saved_pages.clear()

            self.document_label.configure(
                text=f"{Path(filepath).name} | "
                     f"{self.total_pages} paginas"
            )

            self.show_page()

        except Exception as error:

            messagebox.showerror(
                "Error",
                f"No se pudo abrir el PDF:\n{error}"
            )

    def show_page(self):

        if self.total_pages == 0:
            return

        try:

            self.page_data = self.pdf.get_page_data(
                self.current_page
            )

            image = self.page_data["image"]

            # Ajustar imagen a la ventana
            preview = image.copy()

            preview.thumbnail((650, 560))

            self.current_photo = ctk.CTkImage(
                light_image=preview,
                dark_image=preview,
                size=preview.size
            )

            self.image_label.configure(
                image=self.current_photo,
                text=""
            )

            self.page_label.configure(
                text=f"Pagina {self.current_page + 1} "
                     f"/ {self.total_pages}"
            )

            # Mostrar caracteristicas
            features = self.page_data["features"]

            self.update_features_table()

            # Limpiar formulario
            self.type_selector.set("B/N")
            self.valuation_selector.set("3")

            self.price_entry.delete(0, "end")

            # Estado del registro
            if self.current_page in self.saved_pages:

                self.save_button.configure(
                    state="disabled",
                    text="Pagina ya registrada"
                )

            else:

                self.save_button.configure(
                    state="normal",
                    text="Guardar y siguiente"
                )

            self.previous_button.configure(
                state="normal" if self.current_page > 0
                else "disabled"
            )

            self.next_button.configure(
                state="normal" if self.current_page < self.total_pages - 1
                else "disabled"
            )

            self.status_label.configure(
                text=f"Registros guardados: "
                     f"{len(self.saved_pages)} / {self.total_pages}"
            )

        except Exception as error:

            messagebox.showerror(
                "Error de procesamiento",
                str(error)
            )

    def save_and_next(self):

        if self.page_data is None:
            return

        if self.current_page in self.saved_pages:
            return

        try:

            price = self.price_entry.get().strip()

            if not price:
                raise ValueError("Debes introducir un precio.")

            price = float(price.replace(",", "."))

            if not 0 <= price < 1000000:
                raise ValueError("Introduce un precio valido.")

            self.page_controller.save_page(
                page_data=self.page_data,
                page_type=self.type_selector.get(),
                valuation=self.valuation_selector.get(),
                price=price
            )

            self.saved_pages.add(self.current_page)

            if self.current_page < self.total_pages - 1:

                self.current_page += 1
                self.show_page()

            else:

                self.show_page()

                messagebox.showinfo(
                    "Documento terminado",
                    "Todas las paginas han sido registradas."
                )

        except Exception as error:

            messagebox.showerror(
                "Error al guardar",
                str(error)
            )

    def next_page(self):

        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self.show_page()

    def previous_page(self):

        if self.current_page > 0:
            self.current_page -= 1
            self.show_page()

    def on_close(self):

        self.pdf.close()
        self.destroy()

    def update_features_table(self):

        features = self.page_data["features"]

        # Traducciones
        translations = {
            "c_avg": "Promedio de cian",
            "m_avg": "Promedio de magenta",
            "y_avg": "Promedio de amarillo",
            "k_avg": "Promedio de negro",

            "ink_coverage": "Cobertura total de tinta",
            "color_coverage": "Cobertura de color",
            "black_coverage": "Cobertura de negro",
            "non_white_ratio": "Área no blanca",

            "page_width_mm": "Ancho de página (mm)",
            "page_height_mm": "Alto de página (mm)"
        }

        # Categorías
        categories = {
            "Valores CMYK": [
                "c_avg",
                "m_avg",
                "y_avg",
                "k_avg"
            ],
            "Cobertura de tinta": [
                "ink_coverage",
                "color_coverage",
                "black_coverage",
                "non_white_ratio"
            ],
            "Dimensiones de página": [
                "page_width_mm",
                "page_height_mm"
            ]
        }

        # Limpiar contenido anterior
        for widget in self.features_frame.winfo_children():
            widget.destroy()

        # Título
        ctk.CTkLabel(
            self.features_frame,
            text="Características extraídas",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        # Construir categorías
        for category, keys in categories.items():

            section = ctk.CTkFrame(self.features_frame)
            section.pack(
                fill="x",
                padx=10,
                pady=5
            )

            ctk.CTkLabel(
                section,
                text=category,
                font=("Arial", 14, "bold")
            ).pack(
                anchor="w",
                padx=10,
                pady=(8, 5)
            )

            for key in keys:

                value = features.get(key, 0)

                row = ctk.CTkFrame(
                    section,
                    fg_color="transparent"
                )
                row.pack(
                    fill="x",
                    padx=10,
                    pady=3
                )

                ctk.CTkLabel(
                    row,
                    text=translations[key],
                    font=("Arial", 12),
                    anchor="w"
                ).pack(side="left")

                ctk.CTkLabel(
                    row,
                    text=f"{value:.4f}",
                    font=("Arial", 12, "bold")
                ).pack(side="right")


if __name__ == "__main__":

    app = CollectorApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
