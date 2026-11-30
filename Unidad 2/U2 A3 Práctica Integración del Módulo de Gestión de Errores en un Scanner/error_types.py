from enum import Enum
from dataclasses import dataclass
from typing import Optional, Any
from Token import Token


# =====================================================================
# ENUMERADORES
# =====================================================================

class NivelError(Enum):
    """Gravedad del error: define si se detiene o no el análisis"""
    WARNING = "Advertencia"   # Se registra, pero no detiene la compilación
    ERROR = "Error"           # Se registra y la compilación falla al terminar
    FATAL = "Fatal"           # Detiene el análisis inmediatamente


class FaseError(Enum):
    """Fase del compilador en la que se detecta el error"""
    LEXICO = "Léxico"
    SINTAXIS = "Sintáctico"
    SEMANTICO = "Semántico"
    RUNTIME = "Ejecución"


# =====================================================================
# ESTRUCTURAS
# =====================================================================

@dataclass(frozen=True)
class ErrorCode:
    """Entrada del catálogo: código, descripción, nivel y fase"""
    codigo: str
    descripcion: str
    nivel: NivelError
    fase: FaseError


# =====================================================================
# CATÁLOGOS DE CÓDIGOS DE ERROR
# =====================================================================

# Catálogo de errores léxicos (los usa el Scanner)
ERRORES_LEXICOS = {
    "UNKNOWN_CHAR": ErrorCode("L001", "Carácter desconocido", NivelError.ERROR, FaseError.LEXICO),
    "UNTERMINATED_STRING": ErrorCode("L002", "Cadena sin terminar", NivelError.ERROR, FaseError.LEXICO),
    "INVALID_NUMBER": ErrorCode("L003", "Número inválido", NivelError.ERROR, FaseError.LEXICO),
    "INVALID_ESCAPE": ErrorCode("L004", "Secuencia de escape inválida", NivelError.ERROR, FaseError.LEXICO),
    "LEADING_ZEROS": ErrorCode("L005", "Número con ceros a la izquierda", NivelError.WARNING, FaseError.LEXICO),
    "TOO_MANY_ERRORS": ErrorCode("L006", "Demasiados errores léxicos", NivelError.FATAL, FaseError.LEXICO),
}

# Catálogo de errores sintácticos (preparado para la siguiente fase)
ERRORES_SINTAXIS = {
    "UNEXPECTED_TOKEN": ErrorCode("S001", "Token inesperado", NivelError.ERROR, FaseError.SINTAXIS),
    "MISSING_TOKEN": ErrorCode("S002", "Token esperado no encontrado", NivelError.ERROR, FaseError.SINTAXIS),
    "INCOMPLETE_EXPRESSION": ErrorCode("S003", "Expresión incompleta", NivelError.ERROR, FaseError.SINTAXIS),
}

# Catálogo de errores semánticos (preparado para fases posteriores)
ERRORES_SEMANTICOS = {
    "UNDEFINED_VARIABLE": ErrorCode("E001", "Variable no definida", NivelError.ERROR, FaseError.SEMANTICO),
    "TYPE_MISMATCH": ErrorCode("E002", "Incompatibilidad de tipos", NivelError.ERROR, FaseError.SEMANTICO),
    "DIVISION_BY_ZERO": ErrorCode("E003", "División por cero", NivelError.FATAL, FaseError.SEMANTICO),
    "USE_BEFORE_INITIALIZATION": ErrorCode("E004", "Variable usada sin inicializar", NivelError.ERROR, FaseError.SEMANTICO),
    "UNUSED_VARIABLE": ErrorCode("E005", "Variable declarada pero no utilizada", NivelError.WARNING, FaseError.SEMANTICO),
}


@dataclass
class CompilerError:
    """Error concreto detectado en el código fuente"""
    error_codigo: ErrorCode
    mensaje: str
    linea: int
    columna: int
    posicion: int = 0
    token: Optional[Token] = None
    contexto: Optional[Any] = None

    @property
    def nivel(self) -> NivelError:
        return self.error_codigo.nivel

    @property
    def fase(self) -> FaseError:
        return self.error_codigo.fase

    def __str__(self) -> str:
        # Ejemplo: [Léxico] Error L001: Carácter no reconocido: '@' (Línea 1, Columna 7)
        return (f"[{self.fase.value}] {self.nivel.value} {self.error_codigo.codigo}: "
                f"{self.mensaje} (Línea {self.linea}, Columna {self.columna})")
