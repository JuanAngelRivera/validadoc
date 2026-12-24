
from src.collector.collector_app import CollectorApp


if __name__ == "__main__":

    app = CollectorApp()

    app.protocol(
        "WM_DELETE_WINDOW",
        app.on_close
    )

    app.mainloop()
