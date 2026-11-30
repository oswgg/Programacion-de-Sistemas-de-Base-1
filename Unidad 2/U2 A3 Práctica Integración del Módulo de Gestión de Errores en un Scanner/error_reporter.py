from typing import List, Optional
from error_types import CompilerError, NivelError


class ErrorReporter:

    # Ícono que acompaña a cada nivel de error
    ICONOS = {
        NivelError.WARNING: "⚠",
        NivelError.ERROR: "❌",
        NivelError.FATAL: "⛔",
    }

    # =================================================================
    # EXTRACCIÓN DE LA LÍNEA Y CONSTRUCCIÓN DEL PUNTERO
    # =================================================================

    @staticmethod
    def obtener_linea(source_code: str, numero_linea: int) -> Optional[str]:
        """
        Devuelve la línea exacta del código fuente (la línea 1 es la primera).
        Se divide solo con '\\n', igual que el Scanner cuenta las líneas, y se
        limpian los retornos de carro (\\r) de archivos guardados en Windows.
        """
        lineas = source_code.split('\n')
        if 1 <= numero_linea <= len(lineas):
            return lineas[numero_linea - 1].rstrip('\r').replace('\r', ' ')
        return None

    @staticmethod
    def construir_puntero(linea: str, columna: int) -> str:
        """
        Coloca el '^' debajo de la columna del error. Antes del '^' copia un
        tabulador donde la línea original tiene tabulador y un espacio en los
        demás caracteres, así el puntero queda alineado aunque haya tabs.
        """
        prefijo = linea[:max(0, columna - 1)]
        relleno = ''.join('\t' if ch == '\t' else ' ' for ch in prefijo)
        # Si el error está después del último carácter (ej. fin de línea)
        relleno += ' ' * max(0, columna - 1 - len(prefijo))
        return relleno + '^'

    # =================================================================
    # FORMATO
    # =================================================================

    @staticmethod
    def format_error(error: CompilerError) -> str:
        """Error en una sola línea, sin contexto"""
        return f"{ErrorReporter.ICONOS.get(error.nivel, '')} {error}"

    @staticmethod
    def format_error_with_context(error: CompilerError, source_code: str) -> str:
        """
        Formatea un error mostrando la línea exacta del código fuente y el puntero '^',
        preservando tabuladores (\\t) y limpiando retornos de carro (\\r).

        Ejemplo:
            ❌ [Léxico] Error L001: Carácter no reconocido: '@' (Línea 1, Columna 7)
               1 | x = 5 @ 3
                 |       ^
        """
        encabezado = ErrorReporter.format_error(error)
        linea = ErrorReporter.obtener_linea(source_code, error.linea)
        if linea is None:
            return encabezado

        numero = str(error.linea)
        margen = ' ' * len(numero)
        puntero = ErrorReporter.construir_puntero(linea, error.columna)
        # El margen de las dos líneas tiene el mismo ancho para que los tabs coincidan
        return (f"{encabezado}\n"
                f"   {numero} | {linea}\n"
                f"   {margen} | {puntero}")

    @staticmethod
    def formatear(error: CompilerError, source_code: Optional[str] = None) -> str:
        if source_code:
            return ErrorReporter.format_error_with_context(error, source_code)
        return ErrorReporter.format_error(error)

    # =================================================================
    # IMPRESIÓN Y REPORTES
    # =================================================================

    @staticmethod
    def resumen(errores: List[CompilerError], warnings: List[CompilerError]) -> str:
        fatales = sum(1 for error in errores if error.nivel == NivelError.FATAL)
        texto = f"{len(errores)} error(es)"
        if fatales:
            texto += f" ({fatales} fatal)"
        return f"{texto}, {len(warnings)} advertencia(s)."

    @staticmethod
    def print_errors(errores: List[CompilerError], warnings: List[CompilerError], show_warnings: bool = True,
                     source_code: Optional[str] = None):
        """Imprime todos los errores y advertencias registrados."""
        if errores:
            print("\n=== ERRORES ===")
            for error in errores:
                print(ErrorReporter.formatear(error, source_code))

        if warnings and show_warnings:
            print("\n=== ADVERTENCIAS ===")
            for warning in warnings:
                print(ErrorReporter.formatear(warning, source_code))

        print(f"\nResumen: {ErrorReporter.resumen(errores, warnings)}")

    @staticmethod
    def generate_error_report(errores: List[CompilerError], warnings: List[CompilerError],
                              source_code: Optional[str] = None) -> str:
        """Genera un reporte consolidado en formato texto (para guardar en archivo)."""
        report = []
        if errores:
            report.append("=== ERRORES ===")
            for error in errores:
                report.append(f"[{error.nivel.name}] {ErrorReporter.formatear(error, source_code)}")

        if warnings:
            report.append("\n=== ADVERTENCIAS ===")
            for warning in warnings:
                report.append(f"[{warning.nivel.name}] {ErrorReporter.formatear(warning, source_code)}")

        report.append(f"\nTotal: {ErrorReporter.resumen(errores, warnings)}")
        return "\n".join(report)
