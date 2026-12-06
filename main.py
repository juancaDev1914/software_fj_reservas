"""
Punto de entrada principal del Sistema Integral Software FJ (Tkinter).
Ejecutar con: python main.py
"""

from gui import AplicacionSoftwareFJ


def main() -> None:
    app = AplicacionSoftwareFJ()
    app.mainloop()


if __name__ == "__main__":
    main()
