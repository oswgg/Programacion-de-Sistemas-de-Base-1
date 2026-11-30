"""
main.py — Punto de entrada
Programación de Sistemas de Base 1
U2 A3: Integración del Módulo de Gestión de Errores en un Scanner

Sigue el flujo visto en clase (28 de septiembre):
  1. Instanciar el manejador de errores
  2. Instanciar el Scanner pasando el error_handler
  3. Escanear tokens
  4. Mostrar tokens reconocidos
  5. Imprimir errores y advertencias formateados con contexto de código
  6. Resumen de estado (si hay errores, se detiene la ejecución)

Se ejecuta con tres códigos de prueba: uno correcto (con una advertencia),
uno con errores léxicos y uno que provoca un error fatal.
"""
from Scanner import Scanner
from error_handler import ErrorHandler, ErrorFatal
from error_reporter import ErrorReporter


# =====================================================================
# CÓDIGOS DE PRUEBA
# =====================================================================

# Caso 1: código correcto. Solo tiene una advertencia (090) que NO detiene el análisis
CODIGO_CORRECTO = """// Dibuja un cuadrado
lado = 100
repetir 4
    avanzar(lado)
    derecha(090)
fin_repetir
escribir("Listo:\\tcuadrado")"""

# Caso 2: errores léxicos (las líneas 3 a 5 tienen tabulador al inicio)
CODIGO_CON_ERRORES = """contador = 0
mientras (contador < 10)
\tcontador = contador + 1 @
\tescribir("valor: \\q")
\tx = 12abc
fin_mientras
escribir("sin cerrar"""

# Caso 3: tantos errores que se alcanza el límite y se lanza un error FATAL
CODIGO_FATAL = """x = 5 # 3
y = $ ~ ¿"""

# (título, código, límite de errores)
CASOS = [
    ("CASO 1: Código correcto (con una advertencia)", CODIGO_CORRECTO, 10),
    ("CASO 2: Código con errores léxicos", CODIGO_CON_ERRORES, 10),
    ("CASO 3: Error fatal por límite de errores (máximo 3)", CODIGO_FATAL, 3),
]


# =====================================================================
# FLUJO DE ANÁLISIS
# =====================================================================

def analizar(titulo: str, code: str, max_errores: int) -> bool:
    """Ejecuta el flujo completo. Regresa True si se puede continuar a la siguiente fase."""
    print("\n" + "=" * 70)
    print(f" {titulo}")
    print("=" * 70)
    for numero, linea in enumerate(code.split('\n'), start=1):
        print(f"  {numero:>3} | {linea}")

    # 1. Instanciar el manejador de errores
    error_handler = ErrorHandler(max_errores=max_errores)

    # 2. Instanciar el Scanner pasando el error_handler
    scanner = Scanner(code, error_handler)

    # 3. Escanear tokens (solo un error FATAL detiene el escaneo)
    try:
        tokens = scanner.scan_tokens()
    except ErrorFatal as fatal:
        tokens = scanner.tokens
        print(f"\n⛔ Escaneo interrumpido: {fatal.error.error_codigo.descripcion}")

    # 4. Mostrar tokens reconocidos
    print("\n=== TOKENS GENERADOS ===")
    for token in tokens:
        print(token)

    # 5. Imprimir errores y advertencias formateados con contexto de código
    ErrorReporter.print_errors(
        error_handler.errores,
        error_handler.warnings,
        source_code=code
    )

    # 6. Resumen de estado
    if error_handler.has_errores:
        print("\n⚠ El análisis léxico encontró errores. La ejecución posterior se ha detenido.")
        return False
    else:
        print("\n✅ Análisis léxico completado sin errores.")
        return True


def main():
    print("--- INICIANDO ANÁLISIS LÉXICO ---")

    resultados = []
    for titulo, code, max_errores in CASOS:
        continua = analizar(titulo, code, max_errores)
        resultados.append((titulo, continua))

    print("\n" + "=" * 70)
    print(" RESUMEN")
    print("=" * 70)
    for titulo, continua in resultados:
        estado = "✅ continúa a la siguiente fase" if continua else "❌ ejecución detenida"
        print(f"  {titulo:<55} {estado}")


if __name__ == "__main__":
    main()
