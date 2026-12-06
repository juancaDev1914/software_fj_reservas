"""
Módulo de modelos POO para Software FJ.
Implementa abstracción, encapsulación con @property/@setter, herencia,
polimorfismo, sobrecarga de métodos y encadenamiento de excepciones.
"""

from abc import ABC, abstractmethod
from datetime import datetime
import re

from exceptions import (
    CalculoInconsistenteError,
    DatoInvalidoError,
    OperacionReservaError,
    ServicioNoDisponibleError,
)


class EntidadSistema(ABC):
    """Clase abstracta base para todas las entidades del sistema Software FJ."""

    def __init__(self, entidad_id: str):
        self.id = entidad_id

    @property
    def id(self) -> str:
        return self._id

    @id.setter
    def id(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise DatoInvalidoError("El identificador (ID) no puede estar vacío.")
        self._id = valor.strip().upper()

    @abstractmethod
    def obtener_resumen(self) -> str:
        """Retorna una descripción resumida de la entidad."""
        pass


class Cliente(EntidadSistema):
    """Representa un cliente de Software FJ con validación estricta de datos."""

    _REGEX_CORREO = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

    def __init__(self, cliente_id: str, nombre: str, correo: str, telefono: str):
        super().__init__(cliente_id)
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise DatoInvalidoError(
                "El nombre del cliente debe tener al menos 3 caracteres."
            )
        self._nombre = valor.strip()

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, valor: str) -> None:
        if not isinstance(valor, str) or not self._REGEX_CORREO.match(valor.strip()):
            raise DatoInvalidoError(
                f"El correo electrónico '{valor}' no tiene un formato válido."
            )
        self._correo = valor.strip().lower()

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        texto = str(valor).strip()
        if not texto.isdigit() or not (7 <= len(texto) <= 15):
            raise DatoInvalidoError(
                f"El teléfono '{valor}' debe ser numérico y tener entre 7 y 15 dígitos."
            )
        self._telefono = texto

    def obtener_resumen(self) -> str:
        return f"Cliente [{self.id}] {self.nombre} | {self.correo} | Tel: {self.telefono}"


class Servicio(EntidadSistema):
    """Clase abstracta base para los servicios ofrecidos por Software FJ."""

    def __init__(self, servicio_id: str, nombre: str, tarifa_base: float):
        super().__init__(servicio_id)
        self.nombre = nombre
        self.tarifa_base = tarifa_base
        self._disponible = True

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise DatoInvalidoError(
                "El nombre del servicio debe tener al menos 3 caracteres."
            )
        self._nombre = valor.strip()

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @tarifa_base.setter
    def tarifa_base(self, valor: float) -> None:
        try:
            numero = float(valor)
        except (TypeError, ValueError) as exc:
            raise DatoInvalidoError("La tarifa base debe ser un valor numérico.") from exc
        if numero <= 0:
            raise DatoInvalidoError(
                f"La tarifa base debe ser mayor que cero (recibido: {numero})."
            )
        self._tarifa_base = numero

    @property
    def disponible(self) -> bool:
        return self._disponible

    @property
    @abstractmethod
    def tipo_servicio(self) -> str:
        """Nombre legible del tipo de servicio."""
        pass

    @property
    @abstractmethod
    def unidad_duracion(self) -> str:
        """Unidad de tiempo del servicio (horas / días)."""
        pass

    @property
    @abstractmethod
    def detalle_especifico(self) -> str:
        """Atributo diferencial del servicio para mostrar en la interfaz."""
        pass

    @abstractmethod
    def validar_parametros_reserva(self, duracion: int) -> None:
        """Valida si la duración y reglas del servicio son válidas."""
        pass

    @abstractmethod
    def calcular_costo_base(self, duracion: int) -> float:
        """Calcula el costo base según la duración y reglas propias del servicio."""
        pass

    def ocupar(self) -> None:
        """Marca el servicio como ocupado si está disponible."""
        if not self._disponible:
            raise ServicioNoDisponibleError(
                f"El servicio '{self.id} - {self.nombre}' no se encuentra disponible."
            )
        self._disponible = False

    def liberar(self) -> None:
        """Libera el servicio para futuras reservas."""
        self._disponible = True

    def calcular_costo_total(
        self,
        duracion: int,
        impuesto: float = 0.19,
        descuento: float = 0.0,
        recargo_extra: float = 0.0,
    ) -> float:
        """
        Sobrecarga mediante parámetros opcionales para calcular el costo total.
        - duracion: cantidad de horas o días.
        - impuesto: tasa decimal (por defecto 0.19 = 19% IVA).
        - descuento: tasa decimal entre 0.0 y 1.0 (ej. 0.10 = 10%).
        - recargo_extra: monto adicional no negativo.
        """
        self.validar_parametros_reserva(duracion)
        try:
            imp = float(impuesto)
            desc = float(descuento)
            rec = float(recargo_extra)

            if not (0.0 <= imp <= 1.0):
                raise ValueError(
                    f"El impuesto debe estar entre 0% y 100% (recibido: {imp * 100:.1f}%)."
                )
            if not (0.0 <= desc <= 1.0):
                raise ValueError(
                    f"El descuento debe estar entre 0% y 100% (recibido: {desc * 100:.1f}%)."
                )
            if rec < 0:
                raise ValueError(
                    f"El recargo extra no puede ser negativo (recibido: {rec})."
                )

            subtotal = self.calcular_costo_base(duracion)
            subtotal_con_descuento = subtotal * (1.0 - desc)
            total = (subtotal_con_descuento + rec) * (1.0 + imp)

            if total < 0:
                raise ValueError("El valor total calculado resultó negativo.")
            return round(total, 2)
        except ValueError as e:
            raise CalculoInconsistenteError(
                f"Inconsistencia financiera al calcular el costo de '{self.id}': {e}"
            ) from e

    def obtener_resumen(self) -> str:
        estado = "Disponible" if self.disponible else "Ocupado"
        return (
            f"{self.tipo_servicio} [{self.id}] {self.nombre} | "
            f"${self.tarifa_base:,.0f}/{self.unidad_duracion} | {self.detalle_especifico} | {estado}"
        )


class ReservaSala(Servicio):
    """Servicio de reserva de salas por horas con descuento automático > 4 horas."""

    def __init__(
        self,
        servicio_id: str,
        nombre: str,
        tarifa_base: float,
        capacidad_maxima: int,
    ):
        super().__init__(servicio_id, nombre, tarifa_base)
        self.capacidad_maxima = capacidad_maxima

    @property
    def capacidad_maxima(self) -> int:
        return self._capacidad_maxima

    @capacidad_maxima.setter
    def capacidad_maxima(self, valor: int) -> None:
        try:
            cap = int(valor)
        except (TypeError, ValueError) as exc:
            raise DatoInvalidoError("La capacidad máxima debe ser un número entero.") from exc
        if cap <= 0:
            raise DatoInvalidoError("La capacidad máxima de la sala debe ser mayor que 0.")
        self._capacidad_maxima = cap

    @property
    def tipo_servicio(self) -> str:
        return "ReservaSala"

    @property
    def unidad_duracion(self) -> str:
        return "hora"

    @property
    def detalle_especifico(self) -> str:
        return f"Capacidad: {self.capacidad_maxima} personas"

    def validar_parametros_reserva(self, duracion: int) -> None:
        if not isinstance(duracion, int) or isinstance(duracion, bool):
            raise DatoInvalidoError("La duración de la sala debe ser un número entero de horas.")
        if not (1 <= duracion <= 12):
            raise DatoInvalidoError(
                f"La reserva de sala debe ser entre 1 y 12 horas (recibido: {duracion})."
            )

    def calcular_costo_base(self, duracion: int) -> float:
        costo = self.tarifa_base * duracion
        # Descuento automático del 10% si la reserva supera las 4 horas
        if duracion > 4:
            costo *= 0.90
        return costo


class AlquilerEquipo(Servicio):
    """Servicio de alquiler de equipos por días con seguro fijo de $15.000."""

    SEGURO_FIJO = 15000.0

    def __init__(
        self,
        servicio_id: str,
        nombre: str,
        tarifa_base: float,
        unidades_disponibles: int,
    ):
        super().__init__(servicio_id, nombre, tarifa_base)
        self.unidades_disponibles = unidades_disponibles

    @property
    def unidades_disponibles(self) -> int:
        return self._unidades_disponibles

    @unidades_disponibles.setter
    def unidades_disponibles(self, valor: int) -> None:
        try:
            unidades = int(valor)
        except (TypeError, ValueError) as exc:
            raise DatoInvalidoError("Las unidades disponibles deben ser un entero.") from exc
        if unidades < 1:
            raise DatoInvalidoError("Debe registrar al menos 1 unidad disponible.")
        self._unidades_disponibles = unidades
        self._disponible = self._unidades_disponibles > 0

    @property
    def tipo_servicio(self) -> str:
        return "AlquilerEquipo"

    @property
    def unidad_duracion(self) -> str:
        return "día"

    @property
    def detalle_especifico(self) -> str:
        return f"Unidades: {self._unidades_disponibles} (Seguro: ${self.SEGURO_FIJO:,.0f})"

    def validar_parametros_reserva(self, duracion: int) -> None:
        if not isinstance(duracion, int) or isinstance(duracion, bool):
            raise DatoInvalidoError("La duración del alquiler debe ser un número entero de días.")
        if not (1 <= duracion <= 30):
            raise DatoInvalidoError(
                f"El alquiler de equipo debe ser entre 1 y 30 días (recibido: {duracion})."
            )

    def calcular_costo_base(self, duracion: int) -> float:
        return (self.tarifa_base * duracion) + self.SEGURO_FIJO

    def ocupar(self) -> None:
        if self._unidades_disponibles <= 0 or not self._disponible:
            raise ServicioNoDisponibleError(
                f"No hay unidades disponibles para el equipo '{self.id} - {self.nombre}'."
            )
        self._unidades_disponibles -= 1
        self._disponible = self._unidades_disponibles > 0

    def liberar(self) -> None:
        self._unidades_disponibles += 1
        self._disponible = True


class AsesoriaEspecializada(Servicio):
    """Servicio de asesoría técnica especializada por horas (mínimo 2 horas)."""

    def __init__(
        self,
        servicio_id: str,
        nombre: str,
        tarifa_base: float,
        especialidad: str,
    ):
        super().__init__(servicio_id, nombre, tarifa_base)
        self.especialidad = especialidad

    @property
    def especialidad(self) -> str:
        return self._especialidad

    @especialidad.setter
    def especialidad(self, valor: str) -> None:
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise DatoInvalidoError(
                "El área de especialidad técnica debe tener al menos 3 caracteres."
            )
        self._especialidad = valor.strip()

    @property
    def tipo_servicio(self) -> str:
        return "AsesoriaEspecializada"

    @property
    def unidad_duracion(self) -> str:
        return "hora"

    @property
    def detalle_especifico(self) -> str:
        return f"Especialidad: {self.especialidad}"

    def validar_parametros_reserva(self, duracion: int) -> None:
        if not isinstance(duracion, int) or isinstance(duracion, bool):
            raise DatoInvalidoError("La duración de la asesoría debe ser un número entero de horas.")
        if duracion < 2:
            raise DatoInvalidoError(
                f"La asesoría especializada requiere un mínimo de 2 horas (recibido: {duracion})."
            )
        if duracion > 40:
            raise DatoInvalidoError(
                f"La asesoría especializada no puede exceder 40 horas (recibido: {duracion})."
            )

    def calcular_costo_base(self, duracion: int) -> float:
        return self.tarifa_base * duracion


class Reserva(EntidadSistema):
    """Integra Cliente, Servicio, duración, cálculo financiero y ciclo de vida."""

    ESTADO_PENDIENTE = "PENDIENTE"
    ESTADO_CONFIRMADA = "CONFIRMADA"
    ESTADO_CANCELADA = "CANCELADA"

    def __init__(
        self,
        reserva_id: str,
        cliente: Cliente,
        servicio: Servicio,
        duracion: int,
        descuento: float = 0.0,
        impuesto: float = 0.19,
        recargo_extra: float = 0.0,
    ):
        super().__init__(reserva_id)
        if not isinstance(cliente, Cliente):
            raise DatoInvalidoError("La reserva requiere una instancia válida de Cliente.")
        if not isinstance(servicio, Servicio):
            raise DatoInvalidoError("La reserva requiere una instancia válida de Servicio.")

        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.descuento = descuento
        self.impuesto = impuesto
        self.recargo_extra = recargo_extra
        self.fecha_creacion = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._estado = self.ESTADO_PENDIENTE

        # Validar parámetros y calcular el costo total inmediatamente
        self.valor_total = self.servicio.calcular_costo_total(
            duracion=self.duracion,
            impuesto=self.impuesto,
            descuento=self.descuento,
            recargo_extra=self.recargo_extra,
        )

    @property
    def estado(self) -> str:
        return self._estado

    def confirmar(self) -> None:
        """Confirma la reserva y ocupa el servicio asociado."""
        if self._estado == self.ESTADO_CONFIRMADA:
            raise OperacionReservaError(
                f"La reserva '{self.id}' ya se encuentra CONFIRMADA."
            )
        if self._estado == self.ESTADO_CANCELADA:
            raise OperacionReservaError(
                f"No se puede confirmar la reserva '{self.id}' porque ya fue CANCELADA."
            )
        self.servicio.ocupar()
        self._estado = self.ESTADO_CONFIRMADA

    def cancelar(self) -> None:
        """Cancela la reserva y libera el servicio si estaba confirmada."""
        if self._estado == self.ESTADO_CANCELADA:
            raise OperacionReservaError(
                f"La reserva '{self.id}' ya se encuentra CANCELADA."
            )
        if self._estado == self.ESTADO_CONFIRMADA:
            self.servicio.liberar()
        self._estado = self.ESTADO_CANCELADA

    def obtener_resumen(self) -> str:
        return (
            f"Reserva [{self.id}] Cliente: {self.cliente.id} | "
            f"Servicio: {self.servicio.id} | Duración: {self.duracion} {self.servicio.unidad_duracion}(s) | "
            f"Total: ${self.valor_total:,.2f} | Estado: {self.estado}"
        )
