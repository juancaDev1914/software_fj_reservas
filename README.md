# Sistema Integral Software FJ (Interfaz Tkinter)

Aplicación de escritorio en **Python** con interfaz gráfica **Tkinter**, desarrollada bajo principios de **Programación Orientada a Objetos (POO)** y **manejo avanzado de excepciones**, que gestiona clientes, servicios y reservas completamente en memoria y registra auditoría en `sistema_fj.log`.

## Estructura del Proyecto

```text
software_fj_reservas/
├── exceptions.py      # Jerarquía de excepciones personalizadas (ErrorSistemaFJ)
├── logger_config.py   # Configuración de sistema_fj.log y handler en vivo para Tkinter
├── models.py          # EntidadSistema, Cliente, Servicio (3 subclases) y Reserva
├── gestor.py          # Controlador en memoria y simulación de 12 operaciones
├── gui.py             # Interfaz gráfica en Tkinter (Notebook, Treeview, Formularios)
├── main.py            # Punto de entrada de la aplicación
├── sistema_fj.log     # Archivo generado automáticamente con eventos INFO y ERROR
└── README.md          # Documentación del proyecto
```

## Características Principales

- **POO en memoria (sin base de datos):**
  - Clase abstracta base `EntidadSistema`.
  - Encapsulación y validación estricta en `Cliente` (`@property` / `@setter`, regex de correo, teléfono numérico).
  - Herencia y polimorfismo en `Servicio` con `ReservaSala`, `AlquilerEquipo` y `AsesoriaEspecializada`.
  - Sobrecarga por parámetros opcionales en `calcular_costo_total(duracion, impuesto=0.19, descuento=0.0, recargo_extra=0.0)`.
  - Control de ciclo de vida y disponibilidad en `Reserva` (`PENDIENTE`, `CONFIRMADA`, `CANCELADA`).
- **Manejo robusto de excepciones y auditoría:**
  - Excepciones personalizadas: `ErrorSistemaFJ`, `DatoInvalidoError`, `ServicioNoDisponibleError`, `OperacionReservaError` y `CalculoInconsistenteError`.
  - Bloques `try / except / else / finally` y encadenamiento de excepciones (`raise ... from e`).
  - Registro persistente en `sistema_fj.log` y visor en tiempo real dentro de la pestaña **Auditoría y Logs en Vivo**.

## Requisitos y Ejecución

No requiere librerías externas (solo la biblioteca estándar de Python 3.10+ con `tkinter`).

```bash
python main.py
```

Dentro de la ventana principal puedes usar los formularios de cada pestaña o hacer clic en **"Ejecutar Simulación Automática (12 Operaciones)"** para probar todos los escenarios válidos y de error controlado.
