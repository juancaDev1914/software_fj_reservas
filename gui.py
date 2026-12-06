"""
Interfaz gráfica de usuario (Tkinter + ttk) para el Sistema Integral Software FJ.
Implementa 4 pestañas (Clientes, Servicios, Reservas, Auditoría y Logs en Vivo)
conectadas en tiempo real con GestorSoftwareFJ y sistema_fj.log.
"""

import os
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from exceptions import ErrorSistemaFJ
from gestor import GestorSoftwareFJ
from logger_config import LOG_FILE_PATH, configurar_logger


class AplicacionSoftwareFJ(tk.Tk):
    """Ventana principal de la aplicación de escritorio Software FJ."""

    def __init__(self):
        super().__init__()
        self.title("Software FJ - Sistema Integral de Gestión de Reservas")
        self.geometry("1050x680")
        self.minsize(980, 620)
        self.configure(bg="#F3F5F9")

        self._configurar_estilos()

        # Referencia al visor de logs (se inicializa al construir la pestaña 4)
        self.txt_logs: scrolledtext.ScrolledText | None = None

        # Configurar logger con callback hacia la pestaña de Auditoría
        self.logger = configurar_logger(gui_callback=self._agregar_linea_log_gui)
        self.gestor = GestorSoftwareFJ(logger=self.logger)

        self._construir_barra_superior()
        self._construir_notebook()
        self._cargar_log_existente()
        self._refrescar_todo()

        self.logger.info("Aplicación gráfica Software FJ iniciada correctamente.")

    # ------------------------------------------------------------------
    # Estilos y estructura general
    # ------------------------------------------------------------------

    def _configurar_estilos(self) -> None:
        style = ttk.Style(self)
        temas = style.theme_names()
        if "clam" in temas:
            style.theme_use("clam")

        style.configure("TNotebook", background="#F3F5F9", borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            padding=(14, 8),
            font=("Segoe UI", 10, "bold"),
        )
        style.configure("Card.TLabelframe", background="#FFFFFF", padding=12)
        style.configure(
            "Card.TLabelframe.Label",
            background="#FFFFFF",
            foreground="#1B3A57",
            font=("Segoe UI", 10, "bold"),
        )
        style.configure("TLabel", background="#FFFFFF", font=("Segoe UI", 9))
        style.configure(
            "Primary.TButton",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 6),
        )
        style.configure(
            "Danger.TButton",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 6),
        )
        style.configure(
            "Treeview",
            font=("Segoe UI", 9),
            rowheight=26,
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            background="#1B3A57",
            foreground="#FFFFFF",
        )

    def _construir_barra_superior(self) -> None:
        barra = tk.Frame(self, bg="#1B3A57", height=64, padx=18, pady=10)
        barra.pack(fill=tk.X, side=tk.TOP)

        contenedor_titulo = tk.Frame(barra, bg="#1B3A57")
        contenedor_titulo.pack(side=tk.LEFT)

        tk.Label(
            contenedor_titulo,
            text="SOFTWARE FJ",
            bg="#1B3A57",
            fg="#FFFFFF",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor=tk.W)

        tk.Label(
            contenedor_titulo,
            text="Sistema Integral de Clientes, Servicios y Reservas (POO + Auditoría en Vivo)",
            bg="#1B3A57",
            fg="#D6E4F0",
            font=("Segoe UI", 9),
        ).pack(anchor=tk.W)

        btn_simular = tk.Button(
            barra,
            text="Ejecutar Simulación Automática (12 Operaciones)",
            bg="#E67E22",
            fg="#FFFFFF",
            activebackground="#D35400",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=14,
            pady=8,
            cursor="hand2",
            command=self._on_ejecutar_simulacion,
        )
        btn_simular.pack(side=tk.RIGHT, pady=2)

    def _construir_notebook(self) -> None:
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        self.tab_clientes = tk.Frame(self.notebook, bg="#F3F5F9")
        self.tab_servicios = tk.Frame(self.notebook, bg="#F3F5F9")
        self.tab_reservas = tk.Frame(self.notebook, bg="#F3F5F9")
        self.tab_logs = tk.Frame(self.notebook, bg="#F3F5F9")

        self.notebook.add(self.tab_clientes, text="1. Gestión de Clientes")
        self.notebook.add(self.tab_servicios, text="2. Catálogo de Servicios")
        self.notebook.add(self.tab_reservas, text="3. Gestión de Reservas")
        self.notebook.add(self.tab_logs, text="4. Auditoría y Logs en Vivo")

        self._construir_tab_clientes()
        self._construir_tab_servicios()
        self._construir_tab_reservas()
        self._construir_tab_logs()

    # ------------------------------------------------------------------
    # Pestaña 1: Gestión de Clientes
    # ------------------------------------------------------------------

    def _construir_tab_clientes(self) -> None:
        contenedor = tk.Frame(self.tab_clientes, bg="#F3F5F9")
        contenedor.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Panel izquierdo: Formulario
        frm_izq = ttk.LabelFrame(
            contenedor, text="Registrar Nuevo Cliente", style="Card.TLabelframe"
        )
        frm_izq.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        self.var_cli_id = tk.StringVar()
        self.var_cli_nombre = tk.StringVar()
        self.var_cli_correo = tk.StringVar()
        self.var_cli_telefono = tk.StringVar()

        campos = [
            ("ID Cliente (ej. CLI-01):", self.var_cli_id),
            ("Nombre completo:", self.var_cli_nombre),
            ("Correo electrónico:", self.var_cli_correo),
            ("Teléfono (numérico):", self.var_cli_telefono),
        ]
        for etiqueta, variable in campos:
            ttk.Label(frm_izq, text=etiqueta).pack(anchor=tk.W, pady=(6, 2))
            ttk.Entry(frm_izq, textvariable=variable, width=32).pack(
                fill=tk.X, pady=(0, 6)
            )

        ttk.Button(
            frm_izq,
            text="Registrar Cliente",
            style="Primary.TButton",
            command=self._on_registrar_cliente,
        ).pack(fill=tk.X, pady=(14, 4))

        # Panel derecho: Tabla Treeview
        frm_der = ttk.LabelFrame(
            contenedor, text="Clientes Registrados en Memoria", style="Card.TLabelframe"
        )
        frm_der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        columnas = ("id", "nombre", "correo", "telefono")
        self.tree_clientes = ttk.Treeview(
            frm_der, columns=columnas, show="headings", selectmode="browse"
        )
        self.tree_clientes.heading("id", text="ID")
        self.tree_clientes.heading("nombre", text="Nombre Completo")
        self.tree_clientes.heading("correo", text="Correo Electrónico")
        self.tree_clientes.heading("telefono", text="Teléfono")

        self.tree_clientes.column("id", width=90, anchor=tk.CENTER)
        self.tree_clientes.column("nombre", width=210)
        self.tree_clientes.column("correo", width=230)
        self.tree_clientes.column("telefono", width=120, anchor=tk.CENTER)

        scroll_y = ttk.Scrollbar(
            frm_der, orient=tk.VERTICAL, command=self.tree_clientes.yview
        )
        self.tree_clientes.configure(yscrollcommand=scroll_y.set)
        self.tree_clientes.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

    # ------------------------------------------------------------------
    # Pestaña 2: Catálogo de Servicios
    # ------------------------------------------------------------------

    def _construir_tab_servicios(self) -> None:
        contenedor = tk.Frame(self.tab_servicios, bg="#F3F5F9")
        contenedor.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Panel izquierdo: Formulario dinámico
        frm_izq = ttk.LabelFrame(
            contenedor, text="Agregar Servicio al Catálogo", style="Card.TLabelframe"
        )
        frm_izq.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        self.var_srv_tipo = tk.StringVar(value="ReservaSala")
        self.var_srv_id = tk.StringVar()
        self.var_srv_nombre = tk.StringVar()
        self.var_srv_tarifa = tk.StringVar()
        self.var_srv_extra = tk.StringVar()

        ttk.Label(frm_izq, text="Tipo de servicio:").pack(anchor=tk.W, pady=(4, 2))
        cmb_tipo = ttk.Combobox(
            frm_izq,
            textvariable=self.var_srv_tipo,
            values=("ReservaSala", "AlquilerEquipo", "AsesoriaEspecializada"),
            state="readonly",
            width=30,
        )
        cmb_tipo.pack(fill=tk.X, pady=(0, 8))
        cmb_tipo.bind("<<ComboboxSelected>>", self._on_cambio_tipo_servicio)

        ttk.Label(frm_izq, text="ID Servicio (ej. SRV-01):").pack(anchor=tk.W, pady=(4, 2))
        ttk.Entry(frm_izq, textvariable=self.var_srv_id, width=32).pack(
            fill=tk.X, pady=(0, 6)
        )

        ttk.Label(frm_izq, text="Nombre del servicio:").pack(anchor=tk.W, pady=(4, 2))
        ttk.Entry(frm_izq, textvariable=self.var_srv_nombre, width=32).pack(
            fill=tk.X, pady=(0, 6)
        )

        ttk.Label(frm_izq, text="Tarifa base ($):").pack(anchor=tk.W, pady=(4, 2))
        ttk.Entry(frm_izq, textvariable=self.var_srv_tarifa, width=32).pack(
            fill=tk.X, pady=(0, 6)
        )

        self.lbl_srv_extra = ttk.Label(frm_izq, text="Capacidad máxima (personas):")
        self.lbl_srv_extra.pack(anchor=tk.W, pady=(4, 2))
        ttk.Entry(frm_izq, textvariable=self.var_srv_extra, width=32).pack(
            fill=tk.X, pady=(0, 6)
        )

        ttk.Button(
            frm_izq,
            text="Agregar Servicio",
            style="Primary.TButton",
            command=self._on_agregar_servicio,
        ).pack(fill=tk.X, pady=(14, 4))

        # Panel derecho: Tabla Treeview
        frm_der = ttk.LabelFrame(
            contenedor, text="Servicios Disponibles y Ocupados", style="Card.TLabelframe"
        )
        frm_der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        columnas = ("id", "tipo", "nombre", "tarifa", "detalle", "estado")
        self.tree_servicios = ttk.Treeview(
            frm_der, columns=columnas, show="headings", selectmode="browse"
        )
        self.tree_servicios.heading("id", text="ID")
        self.tree_servicios.heading("tipo", text="Tipo")
        self.tree_servicios.heading("nombre", text="Nombre")
        self.tree_servicios.heading("tarifa", text="Tarifa Base")
        self.tree_servicios.heading("detalle", text="Detalle Específico")
        self.tree_servicios.heading("estado", text="Estado")

        self.tree_servicios.column("id", width=75, anchor=tk.CENTER)
        self.tree_servicios.column("tipo", width=140)
        self.tree_servicios.column("nombre", width=165)
        self.tree_servicios.column("tarifa", width=105, anchor=tk.E)
        self.tree_servicios.column("detalle", width=175)
        self.tree_servicios.column("estado", width=90, anchor=tk.CENTER)

        scroll_y = ttk.Scrollbar(
            frm_der, orient=tk.VERTICAL, command=self.tree_servicios.yview
        )
        self.tree_servicios.configure(yscrollcommand=scroll_y.set)
        self.tree_servicios.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

    # ------------------------------------------------------------------
    # Pestaña 3: Gestión de Reservas
    # ------------------------------------------------------------------

    def _construir_tab_reservas(self) -> None:
        contenedor = tk.Frame(self.tab_reservas, bg="#F3F5F9")
        contenedor.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Panel superior: Formulario
        frm_sup = ttk.LabelFrame(
            contenedor, text="Crear o Cancelar Reserva", style="Card.TLabelframe"
        )
        frm_sup.pack(fill=tk.X, pady=(0, 10))

        self.var_res_cliente = tk.StringVar()
        self.var_res_servicio = tk.StringVar()
        self.var_res_duracion = tk.StringVar()
        self.var_res_descuento = tk.StringVar(value="0")

        fila_campos = tk.Frame(frm_sup, bg="#FFFFFF")
        fila_campos.pack(fill=tk.X)

        # Cliente
        col1 = tk.Frame(fila_campos, bg="#FFFFFF")
        col1.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Label(col1, text="Cliente (ID):").pack(anchor=tk.W)
        self.cmb_res_cliente = ttk.Combobox(
            col1, textvariable=self.var_res_cliente, state="readonly"
        )
        self.cmb_res_cliente.pack(fill=tk.X, pady=4)

        # Servicio
        col2 = tk.Frame(fila_campos, bg="#FFFFFF")
        col2.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Label(col2, text="Servicio (ID):").pack(anchor=tk.W)
        self.cmb_res_servicio = ttk.Combobox(
            col2, textvariable=self.var_res_servicio, state="readonly"
        )
        self.cmb_res_servicio.pack(fill=tk.X, pady=4)

        # Duración
        col3 = tk.Frame(fila_campos, bg="#FFFFFF")
        col3.pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(col3, text="Duración (horas/días):").pack(anchor=tk.W)
        ttk.Entry(col3, textvariable=self.var_res_duracion, width=16).pack(pady=4)

        # Descuento (%)
        col4 = tk.Frame(fila_campos, bg="#FFFFFF")
        col4.pack(side=tk.LEFT)
        ttk.Label(col4, text="Descuento opcional (%):").pack(anchor=tk.W)
        ttk.Entry(col4, textvariable=self.var_res_descuento, width=16).pack(pady=4)

        # Botones de acción
        fila_botones = tk.Frame(frm_sup, bg="#FFFFFF")
        fila_botones.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(
            fila_botones,
            text="Crear y Confirmar Reserva",
            style="Primary.TButton",
            command=self._on_crear_reserva,
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            fila_botones,
            text="Cancelar Reserva Seleccionada",
            style="Danger.TButton",
            command=self._on_cancelar_reserva,
        ).pack(side=tk.LEFT)

        # Panel inferior: Tabla Treeview
        frm_inf = ttk.LabelFrame(
            contenedor, text="Historial de Reservas", style="Card.TLabelframe"
        )
        frm_inf.pack(fill=tk.BOTH, expand=True)

        columnas = (
            "id",
            "cliente",
            "servicio",
            "duracion",
            "descuento",
            "total",
            "estado",
        )
        self.tree_reservas = ttk.Treeview(
            frm_inf, columns=columnas, show="headings", selectmode="browse"
        )
        self.tree_reservas.heading("id", text="ID Reserva")
        self.tree_reservas.heading("cliente", text="Cliente")
        self.tree_reservas.heading("servicio", text="Servicio")
        self.tree_reservas.heading("duracion", text="Duración")
        self.tree_reservas.heading("descuento", text="Descuento")
        self.tree_reservas.heading("total", text="Valor Total (IVA incl.)")
        self.tree_reservas.heading("estado", text="Estado")

        self.tree_reservas.column("id", width=95, anchor=tk.CENTER)
        self.tree_reservas.column("cliente", width=165)
        self.tree_reservas.column("servicio", width=210)
        self.tree_reservas.column("duracion", width=95, anchor=tk.CENTER)
        self.tree_reservas.column("descuento", width=85, anchor=tk.CENTER)
        self.tree_reservas.column("total", width=155, anchor=tk.E)
        self.tree_reservas.column("estado", width=110, anchor=tk.CENTER)

        scroll_y = ttk.Scrollbar(
            frm_inf, orient=tk.VERTICAL, command=self.tree_reservas.yview
        )
        self.tree_reservas.configure(yscrollcommand=scroll_y.set)
        self.tree_reservas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

    # ------------------------------------------------------------------
    # Pestaña 4: Auditoría y Logs en Vivo
    # ------------------------------------------------------------------

    def _construir_tab_logs(self) -> None:
        contenedor = tk.Frame(self.tab_logs, bg="#F3F5F9")
        contenedor.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        barra_logs = tk.Frame(contenedor, bg="#F3F5F9")
        barra_logs.pack(fill=tk.X, pady=(0, 6))

        tk.Label(
            barra_logs,
            text=f"Archivo de auditoría: {LOG_FILE_PATH}",
            bg="#F3F5F9",
            fg="#34495E",
            font=("Segoe UI", 9, "italic"),
        ).pack(side=tk.LEFT)

        ttk.Button(
            barra_logs,
            text="Recargar sistema_fj.log",
            command=self._cargar_log_existente,
        ).pack(side=tk.RIGHT)

        self.txt_logs = scrolledtext.ScrolledText(
            contenedor,
            state=tk.DISABLED,
            wrap=tk.WORD,
            font=("Consolas", 9),
            bg="#1E1E1E",
            fg="#E8E8E8",
            insertbackground="#FFFFFF",
        )
        self.txt_logs.pack(fill=tk.BOTH, expand=True)
        self.txt_logs.tag_configure("ERROR", foreground="#FF6B6B")
        self.txt_logs.tag_configure("INFO", foreground="#A3E635")

    # ------------------------------------------------------------------
    # Manejadores de eventos con try / except / else / finally
    # ------------------------------------------------------------------

    def _on_cambio_tipo_servicio(self, _event=None) -> None:
        tipo = self.var_srv_tipo.get()
        etiquetas = {
            "ReservaSala": "Capacidad máxima (personas):",
            "AlquilerEquipo": "Unidades disponibles:",
            "AsesoriaEspecializada": "Especialidad técnica:",
        }
        self.lbl_srv_extra.config(text=etiquetas.get(tipo, "Parámetro específico:"))

    def _on_registrar_cliente(self) -> None:
        try:
            self.gestor.registrar_cliente(
                cliente_id=self.var_cli_id.get(),
                nombre=self.var_cli_nombre.get(),
                correo=self.var_cli_correo.get(),
                telefono=self.var_cli_telefono.get(),
            )
        except ErrorSistemaFJ as err:
            messagebox.showerror("Error al Registrar Cliente", str(err))
        except Exception as exc:
            self.logger.error(f"Error inesperado en registro de cliente: {exc}")
            messagebox.showerror("Error Inesperado", str(exc))
        else:
            self.var_cli_id.set("")
            self.var_cli_nombre.set("")
            self.var_cli_correo.set("")
            self.var_cli_telefono.set("")
            messagebox.showinfo("Éxito", "Cliente registrado correctamente.")
        finally:
            self._refrescar_todo()

    def _on_agregar_servicio(self) -> None:
        try:
            self.gestor.agregar_servicio(
                tipo_servicio=self.var_srv_tipo.get(),
                servicio_id=self.var_srv_id.get(),
                nombre=self.var_srv_nombre.get(),
                tarifa_base=self.var_srv_tarifa.get(),
                parametro_extra=self.var_srv_extra.get(),
            )
        except ErrorSistemaFJ as err:
            messagebox.showerror("Error al Agregar Servicio", str(err))
        except Exception as exc:
            self.logger.error(f"Error inesperado al agregar servicio: {exc}")
            messagebox.showerror("Error Inesperado", str(exc))
        else:
            self.var_srv_id.set("")
            self.var_srv_nombre.set("")
            self.var_srv_tarifa.set("")
            self.var_srv_extra.set("")
            messagebox.showinfo("Éxito", "Servicio agregado al catálogo correctamente.")
        finally:
            self._refrescar_todo()

    def _on_crear_reserva(self) -> None:
        try:
            cliente_sel = self.var_res_cliente.get().split(" - ")[0].strip()
            servicio_sel = self.var_res_servicio.get().split(" - ")[0].strip()
            descuento_txt = self.var_res_descuento.get().strip() or "0"

            reserva = self.gestor.crear_y_confirmar_reserva(
                cliente_id=cliente_sel,
                servicio_id=servicio_sel,
                duracion=self.var_res_duracion.get(),
                descuento_porcentaje=descuento_txt,
            )
        except ErrorSistemaFJ as err:
            messagebox.showerror("Error al Crear Reserva", str(err))
        except Exception as exc:
            self.logger.error(f"Error inesperado al crear reserva: {exc}")
            messagebox.showerror("Error Inesperado", str(exc))
        else:
            self.var_res_duracion.set("")
            self.var_res_descuento.set("0")
            messagebox.showinfo(
                "Reserva Confirmada",
                f"Reserva {reserva.id} confirmada.\nTotal a pagar: ${reserva.valor_total:,.2f}",
            )
        finally:
            self._refrescar_todo()

    def _on_cancelar_reserva(self) -> None:
        try:
            seleccion = self.tree_reservas.selection()
            if not seleccion:
                raise ErrorSistemaFJ(
                    "Seleccione una reserva de la tabla para cancelar.",
                    codigo="ERR_SELECCION",
                )
            reserva_id = self.tree_reservas.item(seleccion[0], "values")[0]
            reserva = self.gestor.cancelar_reserva(reserva_id)
        except ErrorSistemaFJ as err:
            messagebox.showerror("Error al Cancelar Reserva", str(err))
        except Exception as exc:
            self.logger.error(f"Error inesperado al cancelar reserva: {exc}")
            messagebox.showerror("Error Inesperado", str(exc))
        else:
            messagebox.showinfo(
                "Reserva Cancelada",
                f"La reserva {reserva.id} fue cancelada y el servicio {reserva.servicio.id} quedó liberado.",
            )
        finally:
            self._refrescar_todo()

    def _on_ejecutar_simulacion(self) -> None:
        try:
            resumen = self.gestor.ejecutar_simulacion_12_operaciones()
        except Exception as exc:
            self.logger.error(f"Error inesperado en simulación: {exc}")
            messagebox.showerror("Error en Simulación", str(exc))
        else:
            messagebox.showinfo(
                "Simulación Completada",
                (
                    f"Se ejecutaron las {resumen['total']} operaciones obligatorias:\n"
                    f"• Operaciones exitosas: {resumen['exitosas']}\n"
                    f"• Excepciones controladas y registradas: {resumen['controladas']}\n\n"
                    "Revise las pestañas de Clientes, Servicios, Reservas y Auditoría."
                ),
            )
        finally:
            self._refrescar_todo()

    # ------------------------------------------------------------------
    # Actualización de tablas, desplegables y visor de logs
    # ------------------------------------------------------------------

    def _refrescar_todo(self) -> None:
        self._refrescar_clientes()
        self._refrescar_servicios()
        self._refrescar_reservas()
        self._refrescar_comboboxes()

    def _refrescar_clientes(self) -> None:
        for item in self.tree_clientes.get_children():
            self.tree_clientes.delete(item)
        for c in self.gestor.clientes:
            self.tree_clientes.insert(
                "", tk.END, values=(c.id, c.nombre, c.correo, c.telefono)
            )

    def _refrescar_servicios(self) -> None:
        for item in self.tree_servicios.get_children():
            self.tree_servicios.delete(item)
        for s in self.gestor.servicios:
            estado = "Disponible" if s.disponible else "Ocupado"
            self.tree_servicios.insert(
                "",
                tk.END,
                values=(
                    s.id,
                    s.tipo_servicio,
                    s.nombre,
                    f"${s.tarifa_base:,.0f}/{s.unidad_duracion}",
                    s.detalle_especifico,
                    estado,
                ),
            )

    def _refrescar_reservas(self) -> None:
        for item in self.tree_reservas.get_children():
            self.tree_reservas.delete(item)
        for r in self.gestor.reservas:
            self.tree_reservas.insert(
                "",
                tk.END,
                values=(
                    r.id,
                    f"{r.cliente.id} - {r.cliente.nombre}",
                    f"{r.servicio.id} - {r.servicio.nombre}",
                    f"{r.duracion} {r.servicio.unidad_duracion}(s)",
                    f"{r.descuento * 100:.1f}%",
                    f"${r.valor_total:,.2f}",
                    r.estado,
                ),
            )

    def _refrescar_comboboxes(self) -> None:
        clientes_vals = [f"{c.id} - {c.nombre}" for c in self.gestor.clientes]
        servicios_vals = [
            f"{s.id} - {s.nombre} ({'Disponible' if s.disponible else 'Ocupado'})"
            for s in self.gestor.servicios
        ]
        self.cmb_res_cliente["values"] = clientes_vals
        self.cmb_res_servicio["values"] = servicios_vals

    def _agregar_linea_log_gui(self, mensaje: str) -> None:
        if self.txt_logs is None:
            return
        tag = "ERROR" if "| ERROR" in mensaje else "INFO"
        self.txt_logs.configure(state=tk.NORMAL)
        self.txt_logs.insert(tk.END, mensaje + "\n", tag)
        self.txt_logs.see(tk.END)
        self.txt_logs.configure(state=tk.DISABLED)

    def _cargar_log_existente(self) -> None:
        if self.txt_logs is None:
            return
        self.txt_logs.configure(state=tk.NORMAL)
        self.txt_logs.delete("1.0", tk.END)
        if os.path.exists(LOG_FILE_PATH):
            with open(LOG_FILE_PATH, "r", encoding="utf-8") as archivo:
                for linea in archivo:
                    tag = "ERROR" if "| ERROR" in linea else "INFO"
                    self.txt_logs.insert(tk.END, linea, tag)
        self.txt_logs.see(tk.END)
        self.txt_logs.configure(state=tk.DISABLED)
