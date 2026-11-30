from typing import List, Optional, Any
from error_types import CompilerError, NivelError, ErrorCode, ERRORES_LEXICOS
from Token import Token


class ErrorFatal(Exception):
    """Se lanza al registrar un error de nivel FATAL: detiene el análisis.
    Guarda el CompilerError para que main.py pueda mostrarlo con contexto."""

    def __init__(self, error: CompilerError):
        super().__init__(str(error))
        self.error = error


class ErrorHandler:
    def __init__(self, max_errores: Optional[int] = 10):
        # Almacenamiento dinámico de errores y advertencias
        self.errores: List[CompilerError] = []
        self.warnings: List[CompilerError] = []

        # Banderas de estado
        self.has_errores: bool = False
        self.has_warnings: bool = False
        self.has_fatal: bool = False

        # Límite de errores antes de detener el análisis (None = sin límite)
        self.max_errores = max_errores

    # =================================================================
    # REGISTRO
    # =================================================================

    def add_error(self, error: CompilerError):
        self.errores.append(error)
        self.has_errores = True

        # Mecanismo de error fatal: se detiene el análisis de inmediato
        if error.nivel == NivelError.FATAL:
            self.has_fatal = True
            raise ErrorFatal(error)

        # Si se llega al límite de errores, se reporta un error fatal
        if self.max_errores is not None and len(self.errores) >= self.max_errores:
            self.report_too_many_errors(error.linea, error.columna, error.posicion)

    def add_warning(self, warning: CompilerError):
        self.warnings.append(warning)
        self.has_warnings = True

    def report(self, error_codigo: ErrorCode, mensaje: str, linea: int, columna: int, posicion: int = 0,
               token: Optional[Token] = None, contexto: Any = None):
        """Método principal para registrar errores o advertencias."""
        error = CompilerError(
            error_codigo=error_codigo,
            mensaje=mensaje,
            linea=linea,
            columna=columna,
            posicion=posicion,
            token=token,
            contexto=contexto
        )
        if error_codigo.nivel == NivelError.WARNING:
            self.add_warning(error)
        else:
            self.add_error(error)

    # =================================================================
    # MÉTODOS UTILITARIOS PARA EL SCANNER
    # =================================================================

    def report_unknown_char(self, char: str, linea: int, columna: int, posicion: int):
        self.report(
            ERRORES_LEXICOS["UNKNOWN_CHAR"],
            f"Carácter no reconocido: '{char}'",
            linea, columna, posicion
        )

    def report_unterminated_string(self, linea: int, columna: int, posicion: int):
        self.report(
            ERRORES_LEXICOS["UNTERMINATED_STRING"],
            "Cadena de texto sin cerrar (falta comilla de cierre)",
            linea, columna, posicion
        )

    def report_invalid_number(self, text: str, linea: int, columna: int, posicion: int):
        self.report(
            ERRORES_LEXICOS["INVALID_NUMBER"],
            f"Formato numérico inválido: '{text}'",
            linea, columna, posicion
        )

    def report_invalid_escape(self, text: str, linea: int, columna: int, posicion: int):
        self.report(
            ERRORES_LEXICOS["INVALID_ESCAPE"],
            f"Secuencia de escape inválida: '{text}'",
            linea, columna, posicion
        )

    def report_leading_zeros(self, text: str, linea: int, columna: int, posicion: int):
        valor = float(text) if '.' in text else int(text)
        self.report(
            ERRORES_LEXICOS["LEADING_ZEROS"],
            f"Número con ceros a la izquierda: '{text}' (se interpreta como {valor})",
            linea, columna, posicion
        )

    def report_too_many_errors(self, linea: int, columna: int, posicion: int):
        self.report(
            ERRORES_LEXICOS["TOO_MANY_ERRORS"],
            f"Se alcanzó el límite de {self.max_errores} errores; se detiene el análisis léxico",
            linea, columna, posicion
        )

    # =================================================================
    # CONSULTA Y CONTROL
    # =================================================================

    def clear(self):
        """Limpia la colección de errores y advertencias."""
        self.errores.clear()
        self.warnings.clear()
        self.has_errores = False
        self.has_warnings = False
        self.has_fatal = False

    def get_error_count(self) -> int:
        return len(self.errores)

    def get_warning_count(self) -> int:
        return len(self.warnings)
