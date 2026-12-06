"""
Controlador en memoria (GestorSoftwareFJ).
Administra listas internas de clientes, servicios y reservas sin base de datos,
aplicando bloques try/except/else/finally y registrando cada operación en el log.
"""

import logging
from typing import Dict, List, Optional

from exceptions import (
    DatoInvalidoError,
    ErrorSistemaFJ,
    OperacionReservaError,
)
from logger_config import configurar_logger
from models import (
    AlquilerEquipo,
    AsesoriaEspecializada,
    Cliente,
    Reserva,
    ReservaSala,
    Servicio,
)


class GestorSoftwareFJ:
    """Gestor principal en memoria para clientes, servicios y reservas."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        self.clientes: List[Cliente] = []
        self.servicios: List[Servicio] = []
        self.reservas: List[Reserva] = []
        self.logger = logger or configurar_logger()
        self._contador_reservas = 100

    # --- Búsquedas internas ---

    def buscar_cliente(self, cliente_id: str) -> Optional[Cliente]:
        clave = cliente_id.strip().upper()
        for cliente in self.clientes:
            if cliente.id == clave:
                return cliente
        return None

    def buscar_servicio(self, servicio_id: str) -> Optional[Servicio]:
        clave = servicio_id.strip().upper()
        for servicio in self.servicios:
            if servicio.id == clave:
                return servicio
        return None

    def buscar_reserva(self, reserva_id: str) -> Optional[Reserva]:
        clave = reserva_id.strip().upper()
        for reserva in self.reservas:
            if reserva.id == clave:
                return reserva
        return None

    def generar_id_reserva(self) -> str:
        self._contador_reservas += 1
        candidato = f"RES-{self._contador_reservas}"
        while self.buscar_reserva(candidato) is not None:
            self._contador_reservas += 1
            candidato = f"RES-{self._contador_reservas}"
        return candidato

    # --- Operaciones CRUD en memoria ---

    def registrar_cliente(
        self, cliente_id: str, nombre: str, correo: str, telefono: str
    ) -> Cliente:
        """Registra un nuevo cliente en memoria con validación y auditoría."""
        try:
            if self.buscar_cliente(cliente_id) is not None:
                raise DatoInvalidoError(
                    f"Ya existe un cliente registrado con el ID '{cliente_id.strip().upper()}'."
                )
            cliente = Cliente(cliente_id, nombre, correo, telefono)
        except ErrorSistemaFJ as err:
            self.logger.error(f"Error al registrar cliente '{cliente_id}': {err}")
            raise
        else:
            self.clientes.append(cliente)
            self.logger.info(f"Cliente registrado exitosamente: {cliente.obtener_resumen()}")
            return cliente
        finally:
            self.logger.debug("Finalizó intento de registro de cliente.")

    def agregar_servicio(
        self,
        tipo_servicio: str,
        servicio_id: str,
        nombre: str,
        tarifa_base: float,
        parametro_extra: str,
    ) -> Servicio:
        """Agrega un servicio (ReservaSala, AlquilerEquipo o AsesoriaEspecializada)."""
        try:
            if self.buscar_servicio(servicio_id) is not None:
                raise DatoInvalidoError(
                    f"Ya existe un servicio registrado con el ID '{servicio_id.strip().upper()}'."
                )

            if tipo_servicio == "ReservaSala":
                servicio: Servicio = ReservaSala(
                    servicio_id, nombre, tarifa_base, int(parametro_extra)
                )
            elif tipo_servicio == "AlquilerEquipo":
                servicio = AlquilerEquipo(
                    servicio_id, nombre, tarifa_base, int(parametro_extra)
                )
            elif tipo_servicio == "AsesoriaEspecializada":
                servicio = AsesoriaEspecializada(
                    servicio_id, nombre, tarifa_base, str(parametro_extra)
                )
            else:
                raise DatoInvalidoError(f"Tipo de servicio desconocido: '{tipo_servicio}'.")
        except ValueError as exc:
            error = DatoInvalidoError(
                f"Parámetro numérico inválido para {tipo_servicio}: '{parametro_extra}'."
            )
            self.logger.error(f"Error al agregar servicio '{servicio_id}': {error}")
            raise error from exc
        except ErrorSistemaFJ as err:
            self.logger.error(f"Error al agregar servicio '{servicio_id}': {err}")
            raise
        else:
            self.servicios.append(servicio)
            self.logger.info(f"Servicio agregado exitosamente: {servicio.obtener_resumen()}")
            return servicio
        finally:
            self.logger.debug("Finalizó intento de registro de servicio.")

    def crear_y_confirmar_reserva(
        self,
        cliente_id: str,
        servicio_id: str,
        duracion: int,
        descuento_porcentaje: float = 0.0,
        reserva_id: Optional[str] = None,
        impuesto: float = 0.19,
        recargo_extra: float = 0.0,
    ) -> Reserva:
        """Crea una reserva, calcula su costo y la confirma ocupando el servicio."""
        id_final = reserva_id.strip().upper() if reserva_id else self.generar_id_reserva()
        try:
            if self.buscar_reserva(id_final) is not None:
                raise DatoInvalidoError(
                    f"Ya existe una reserva con el ID '{id_final}'."
                )

            cliente = self.buscar_cliente(cliente_id)
            if cliente is None:
                raise DatoInvalidoError(f"No existe un cliente con ID '{cliente_id}'.")

            servicio = self.buscar_servicio(servicio_id)
            if servicio is None:
                raise DatoInvalidoError(f"No existe un servicio con ID '{servicio_id}'.")

            try:
                duracion_int = int(duracion)
            except (TypeError, ValueError) as exc:
                raise DatoInvalidoError(
                    f"La duración debe ser un número entero (recibido: '{duracion}')."
                ) from exc

            try:
                descuento_decimal = float(descuento_porcentaje) / 100.0
            except (TypeError, ValueError) as exc:
                raise DatoInvalidoError(
                    f"El descuento debe ser numérico (recibido: '{descuento_porcentaje}')."
                ) from exc

            reserva = Reserva(
                reserva_id=id_final,
                cliente=cliente,
                servicio=servicio,
                duracion=duracion_int,
                descuento=descuento_decimal,
                impuesto=impuesto,
                recargo_extra=recargo_extra,
            )
            reserva.confirmar()
        except ErrorSistemaFJ as err:
            causa = f" | Causa original: {err.__cause__}" if err.__cause__ else ""
            self.logger.error(f"Error al crear/confirmar reserva '{id_final}': {err}{causa}")
            raise
        else:
            self.reservas.append(reserva)
            self.logger.info(f"Reserva confirmada exitosamente: {reserva.obtener_resumen()}")
            return reserva
        finally:
            self.logger.debug(f"Finalizó proceso de reserva '{id_final}'.")

    def cancelar_reserva(self, reserva_id: str) -> Reserva:
        """Cancela una reserva existente y libera el servicio asociado."""
        try:
            reserva = self.buscar_reserva(reserva_id)
            if reserva is None:
                raise OperacionReservaError(
                    f"No se encontró la reserva con ID '{reserva_id}'."
                )
            reserva.cancelar()
        except ErrorSistemaFJ as err:
            self.logger.error(f"Error al cancelar reserva '{reserva_id}': {err}")
            raise
        else:
            self.logger.info(
                f"Reserva cancelada exitosamente: {reserva.obtener_resumen()} "
                f"(Servicio {reserva.servicio.id} liberado)"
            )
            return reserva
        finally:
            self.logger.debug(f"Finalizó intento de cancelación '{reserva_id}'.")

    # --- Simulación obligatoria de 12 operaciones ---

    def ejecutar_simulacion_12_operaciones(self) -> Dict[str, int]:
        """
        Ejecuta automáticamente los 12 escenarios obligatorios de prueba,
        capturando errores esperados sin interrumpir el flujo.
        """
        self.logger.info("=" * 65)
        self.logger.info("INICIO DE SIMULACIÓN AUTOMÁTICA (12 OPERACIONES - SOFTWARE FJ)")
        self.logger.info("=" * 65)

        exitosas = 0
        controladas = 0

        operaciones = [
            (
                "Op 1 - Registro válido cliente CLI-01",
                lambda: self.registrar_cliente(
                    "CLI-01", "Laura Gómez", "laura.gomez@softwarefj.com", "3104567890"
                ),
            ),
            (
                "Op 2 - Registro válido cliente CLI-02",
                lambda: self.registrar_cliente(
                    "CLI-02", "Carlos Ramírez", "carlos.ramirez@empresa.co", "3209876543"
                ),
            ),
            (
                "Op 3 - Error controlado: cliente con correo sin @ y teléfono inválido",
                lambda: self.registrar_cliente(
                    "CLI-03", "Pedro Pérez", "pedro.perez.sinarroba.com", "ABC123"
                ),
            ),
            (
                "Op 4 - Registro válido servicio sala SRV-01",
                lambda: self.agregar_servicio(
                    "ReservaSala", "SRV-01", "Sala Innovación Norte", 85000, "20"
                ),
            ),
            (
                "Op 5 - Registro válido servicio alquiler equipos SRV-02",
                lambda: self.agregar_servicio(
                    "AlquilerEquipo", "SRV-02", "Workstation Pro i9", 120000, "3"
                ),
            ),
            (
                "Op 6 - Registro válido servicio asesoría SRV-03",
                lambda: self.agregar_servicio(
                    "AsesoriaEspecializada",
                    "SRV-03",
                    "Arquitectura Cloud & DevOps",
                    150000,
                    "Cloud Computing",
                ),
            ),
            (
                "Op 7 - Error controlado: servicio con tarifa negativa",
                lambda: self.agregar_servicio(
                    "ReservaSala", "SRV-04", "Sala Negativa", -50000, "10"
                ),
            ),
            (
                "Op 8 - Reserva exitosa de sala SRV-01 por 6 horas con 10% descuento (RES-101)",
                lambda: self.crear_y_confirmar_reserva(
                    "CLI-01", "SRV-01", 6, descuento_porcentaje=10.0, reserva_id="RES-101"
                ),
            ),
            (
                "Op 9 - Error controlado: reservar sala SRV-01 ya ocupada",
                lambda: self.crear_y_confirmar_reserva(
                    "CLI-02", "SRV-01", 3, descuento_porcentaje=0.0, reserva_id="RES-102"
                ),
            ),
            (
                "Op 10 - Error controlado: asesoría SRV-03 por 1 hora (mínimo 2 horas)",
                lambda: self.crear_y_confirmar_reserva(
                    "CLI-02", "SRV-03", 1, descuento_porcentaje=0.0, reserva_id="RES-103"
                ),
            ),
            (
                "Op 11 - Error controlado encadenado: reserva con descuento del 150%",
                lambda: self.crear_y_confirmar_reserva(
                    "CLI-02", "SRV-02", 2, descuento_porcentaje=150.0, reserva_id="RES-104"
                ),
            ),
            (
                "Op 12 - Reserva exitosa de asesoría (RES-105) y posterior cancelación",
                self._operacion_12_reserva_y_cancelacion,
            ),
        ]

        for descripcion, accion in operaciones:
            try:
                self.logger.info(f"Ejecutando -> {descripcion}")
                accion()
            except ErrorSistemaFJ as err:
                controladas += 1
                self.logger.info(
                    f"Excepción controlada correctamente en simulación ({type(err).__name__}): {err}"
                )
            else:
                exitosas += 1
            finally:
                pass

        self.logger.info("=" * 65)
        self.logger.info(
            f"FIN DE SIMULACIÓN | Exitosas: {exitosas} | Errores controlados: {controladas}"
        )
        self.logger.info("=" * 65)
        return {"exitosas": exitosas, "controladas": controladas, "total": len(operaciones)}

    def _operacion_12_reserva_y_cancelacion(self) -> None:
        self.crear_y_confirmar_reserva(
            "CLI-02", "SRV-03", 3, descuento_porcentaje=5.0, reserva_id="RES-105"
        )
        self.cancelar_reserva("RES-105")
