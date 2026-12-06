"""
Módulo de excepciones personalizadas para el Sistema Integral Software FJ.
Define una jerarquía clara para controlar errores de negocio, validación,
disponibilidad de servicios y cálculos financieros.
"""


class ErrorSistemaFJ(Exception):
    """Excepción base para todos los errores controlados de Software FJ."""

    def __init__(self, mensaje: str, codigo: str = "ERR_GENERAL"):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo

    def __str__(self) -> str:
        return f"[{self.codigo}] {self.mensaje}"


class DatoInvalidoError(ErrorSistemaFJ):
    """Se lanza cuando un dato de entrada está vacío, mal formado o fuera de rango."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje, codigo="ERR_DATO_INVALIDO")


class ServicioNoDisponibleError(ErrorSistemaFJ):
    """Se lanza al intentar reservar un servicio ocupado, sin stock o inactivo."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje, codigo="ERR_SERVICIO_NO_DISPONIBLE")


class OperacionReservaError(ErrorSistemaFJ):
    """Se lanza ante transiciones de estado inválidas en una reserva."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje, codigo="ERR_OPERACION_RESERVA")


class CalculoInconsistenteError(ErrorSistemaFJ):
    """Se lanza cuando ocurre un error matemático o incoherencia financiera."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje, codigo="ERR_CALCULO_INCONSISTENTE")
