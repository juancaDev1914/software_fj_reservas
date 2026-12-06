"""
Módulo de configuración de auditoría y logs (sistema_fj.log).
Provee un logger centralizado y un handler compatible con Tkinter para
mostrar eventos en tiempo real sin bloquear la interfaz.
"""

import logging
import os
from typing import Callable, Optional

LOG_FILE_NAME = "sistema_fj.log"
LOG_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), LOG_FILE_NAME)


class GuiLogHandler(logging.Handler):
    """Handler personalizado que reenvía los registros formateados a la GUI."""

    def __init__(self, callback: Callable[[str], None]):
        super().__init__()
        self._callback = callback

    def emit(self, record: logging.LogRecord) -> None:
        try:
            mensaje = self.format(record)
            if self._callback:
                self._callback(mensaje)
        except Exception:
            self.handleError(record)


def configurar_logger(
    gui_callback: Optional[Callable[[str], None]] = None,
) -> logging.Logger:
    """
    Configura y retorna el logger principal de Software FJ.
    Guarda eventos INFO y ERROR en 'sistema_fj.log' y opcionalmente
    notifica a un callback de la interfaz Tkinter.
    """
    logger = logging.getLogger("SoftwareFJ")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    formato = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Evitar duplicar el FileHandler si se invoca varias veces
    tiene_file_handler = any(
        isinstance(h, logging.FileHandler)
        and os.path.abspath(h.baseFilename) == os.path.abspath(LOG_FILE_PATH)
        for h in logger.handlers
    )
    if not tiene_file_handler:
        file_handler = logging.FileHandler(LOG_FILE_PATH, mode="a", encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formato)
        logger.addHandler(file_handler)

    # Reemplazar GuiLogHandler si se entrega un nuevo callback
    if gui_callback is not None:
        for h in list(logger.handlers):
            if isinstance(h, GuiLogHandler):
                logger.removeHandler(h)
        gui_handler = GuiLogHandler(gui_callback)
        gui_handler.setLevel(logging.INFO)
        gui_handler.setFormatter(formato)
        logger.addHandler(gui_handler)

    return logger
