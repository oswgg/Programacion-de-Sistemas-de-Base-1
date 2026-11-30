"""
main.py — Punto de entrada y script de pruebas
Programación de Sistemas de Base 1
U2 A2: Práctica Extensión de Validadores Léxicos en Token

Usa el Scanner real para analizar código fuente y comprueba los
validadores de la clase Token:
  1. Análisis léxico de un programa de prueba completo
  2. Operadores aritméticos, de comparación y lógicos
  3. Símbolos delimitadores y de agrupación
  4. Palabras clave de cierre (diccionario -> TokenType -> validador)
  5. Cobertura: todos los elementos pedidos aparecen en el programa
"""
from typing import Callable, List, Tuple

from Scanner import Scanner
from Token import Token
from TokenTypes import TokenType

# Un validador es cualquier método de Token que regresa True/False
Validador = Callable[[Token], bool]


# =====================================================================
# PROGRAMA DE PRUEBA
# Contiene todos los operadores, delimitadores, agrupadores y las
# cuatro palabras clave de cierre que pide la práctica.
# =====================================================================

PROGRAMA_PRUEBA = """// Programa de prueba: validadores léxicos (U2 A2)
contador = 0
limite = 10
terminado = falso
lista = [1, 2, 3, 4.5]
figura = {lado: 100, giro: 90}

si (contador == 0 y limite != 5) entonces
    escribir("inicio del programa");
sino
    escribir("otro caso");
fin_si

mientras (contador < limite o !terminado)
    contador = contador + 1
    resto = contador % 2
fin_mientras

para i = 1 : 4
    avanzar(figura.lado * 2);
    derecha(figura.giro / 1);
fin_para

repetir 3
    si (resto >= 1 y limite <= 20 y contador > 0) entonces
        circulo(50 - 10)
    fin_si
fin_repetir
"""


# =====================================================================
# CASOS DE PRUEBA
# =====================================================================

# (fuente, tipo esperado, validador individual, validador de grupo)
CASOS_OPERADORES = [
    # Aritméticos
    ("+",  TokenType.SUMA,           Token.is_addition,       Token.is_arithmetic_operator),
    ("-",  TokenType.RESTA,          Token.is_subtraction,    Token.is_arithmetic_operator),
    ("*",  TokenType.MULTIPLICACION, Token.is_multiplication, Token.is_arithmetic_operator),
    ("/",  TokenType.DIVISION,       Token.is_division,       Token.is_arithmetic_operator),
    ("%",  TokenType.MODULO,         Token.is_modulo,         Token.is_arithmetic_operator),
    # Comparación
    ("==", TokenType.IGUAL,          Token.is_equal,          Token.is_comparison_operator),
    ("!=", TokenType.DIFERENTE,      Token.is_different,      Token.is_comparison_operator),
    ("<",  TokenType.MENOR,          Token.is_less,           Token.is_comparison_operator),
    (">",  TokenType.MAYOR,          Token.is_greater,        Token.is_comparison_operator),
    ("<=", TokenType.MENOR_IGUAL,    Token.is_less_equal,     Token.is_comparison_operator),
    (">=", TokenType.MAYOR_IGUAL,    Token.is_greater_equal,  Token.is_comparison_operator),
    # Lógicos
    ("y",  TokenType.AND,            Token.is_and,            Token.is_logical_operator),
    ("o",  TokenType.OR,             Token.is_or,             Token.is_logical_operator),
    ("!",  TokenType.NOT,            Token.is_not,            Token.is_logical_operator),
]

# (fuente, tipos esperados en orden, descripción)
CASOS_LIMITE_OPERADORES = [
    ("a==b",    [TokenType.ID, TokenType.IGUAL, TokenType.ID],           "'==' es un solo token aunque no haya espacios"),
    ("x!=0",    [TokenType.ID, TokenType.DIFERENTE, TokenType.NUMERO],   "'!=' no se parte en '!' y '='"),
    ("x<=10",   [TokenType.ID, TokenType.MENOR_IGUAL, TokenType.NUMERO], "'<=' es un solo token"),
    ("x>=10",   [TokenType.ID, TokenType.MAYOR_IGUAL, TokenType.NUMERO], "'>=' es un solo token"),
    ("< =",     [TokenType.MENOR, TokenType.ASIGNACION],                 "con espacio son dos operadores distintos"),
    ("!x",      [TokenType.NOT, TokenType.ID],                           "'!' seguido de una letra es negación"),
    ("yo",      [TokenType.ID],                                          "'yo' es identificador, no el operador 'y'"),
    ("oso",     [TokenType.ID],                                          "'oso' es identificador, no el operador 'o'"),
    ("y_total", [TokenType.ID],                                          "'y_total' es identificador"),
]

# (fuente, validador que debe dar False, descripción)
CASOS_NEGATIVOS_OPERADORES = [
    ("=", Token.is_arithmetic_operator, "la asignación no es operador aritmético"),
    ("=", Token.is_equal,               "'=' no es la igualdad '=='"),
    ("!", Token.is_different,           "'!' no es '!='"),
    ("<", Token.is_less_equal,          "'<' no es '<='"),
    ("y", Token.is_comparison_operator, "'y' es lógico, no de comparación"),
]

CASOS_DELIMITADORES = [
    # Delimitadores
    (",", TokenType.COMA,         Token.is_comma,         Token.is_delimiter),
    (".", TokenType.PUNTO,        Token.is_dot,           Token.is_delimiter),
    (";", TokenType.PUNTO_COMA,   Token.is_semicolon,     Token.is_delimiter),
    (":", TokenType.DOSPUNTOS,    Token.is_colon,         Token.is_delimiter),
    # Agrupación
    ("(", TokenType.PAREN_IZQ,    Token.is_left_paren,    Token.is_grouping),
    (")", TokenType.PAREN_DER,    Token.is_right_paren,   Token.is_grouping),
    ("{", TokenType.LLAVE_IZQ,    Token.is_left_brace,    Token.is_grouping),
    ("}", TokenType.LLAVE_DER,    Token.is_right_brace,   Token.is_grouping),
    ("[", TokenType.CORCHETE_IZQ, Token.is_left_bracket,  Token.is_grouping),
    ("]", TokenType.CORCHETE_DER, Token.is_right_bracket, Token.is_grouping),
]

CASOS_LIMITE_DELIMITADORES = [
    ("3.5",      [TokenType.NUMERO],                                       "el punto decimal es parte del número"),
    ("a.b",      [TokenType.ID, TokenType.PUNTO, TokenType.ID],            "el punto entre identificadores es delimitador"),
    ("3.",       [TokenType.NUMERO, TokenType.PUNTO],                      "punto sin dígitos después: número + delimitador"),
    ("lista[0]", [TokenType.ID, TokenType.CORCHETE_IZQ, TokenType.NUMERO,
                  TokenType.CORCHETE_DER],                                 "acceso con corchetes"),
    ("f(a, b);", [TokenType.ID, TokenType.PAREN_IZQ, TokenType.ID, TokenType.COMA,
                  TokenType.ID, TokenType.PAREN_DER, TokenType.PUNTO_COMA], "llamada con argumentos y punto y coma"),
    ("{a: 1}",   [TokenType.LLAVE_IZQ, TokenType.ID, TokenType.DOSPUNTOS,
                  TokenType.NUMERO, TokenType.LLAVE_DER],                  "llaves con dos puntos"),
]

CASOS_NEGATIVOS_DELIMITADORES = [
    (".", Token.is_grouping,  "el punto no es símbolo de agrupación"),
    ("]", Token.is_delimiter, "el corchete no es delimitador"),
    ("(", Token.is_operator,  "el paréntesis no es operador"),
]

# (palabra, tipo esperado, validador individual)
PALABRAS_DE_CIERRE = [
    ("fin_si",       TokenType.FIN_SI,       Token.is_end_if),
    ("fin_mientras", TokenType.FIN_MIENTRAS, Token.is_end_while),
    ("fin_para",     TokenType.FIN_PARA,     Token.is_end_for),
    ("fin_repetir",  TokenType.FIN_REPETIR,  Token.is_end_repeat),
]

# Palabra de apertura y el validador de cierre que NO debe aceptarla
APERTURAS = [
    ("si",       Token.is_end_if),
    ("mientras", Token.is_end_while),
    ("para",     Token.is_end_for),
    ("repetir",  Token.is_end_repeat),
]

# Lexemas que deben aparecer en el programa de prueba, por categoría
REQUERIDOS = {
    "Operador aritmético":     ["+", "-", "*", "/", "%"],
    "Operador de comparación": ["==", "!=", "<", ">", "<=", ">="],
    "Operador lógico":         ["y", "o", "!"],
    "Delimitador":             [",", ".", ";", ":"],
    "Agrupación":              ["(", ")", "{", "}", "[", "]"],
    "Palabra clave de cierre": ["fin_si", "fin_mientras", "fin_para", "fin_repetir"],
}


# =====================================================================
# UTILIDADES
# =====================================================================

class Resultados:
    """Lleva la cuenta de las pruebas aprobadas y fallidas"""

    def __init__(self):
        self.aprobadas = 0
        self.fallidas = 0

    def verificar(self, condicion: bool, descripcion: str) -> None:
        if condicion:
            self.aprobadas += 1
            print(f"  ✅ {descripcion}")
        else:
            self.fallidas += 1
            print(f"  ❌ {descripcion}")

    @property
    def total(self) -> int:
        return self.aprobadas + self.fallidas


def escanear(fuente: str) -> Tuple[List[Token], Scanner]:
    """Analiza la fuente con el Scanner y regresa los tokens y el propio Scanner"""
    scanner = Scanner(fuente)
    tokens = scanner.scan_tokens()
    return tokens, scanner


def tokens_utiles(fuente: str) -> List[Token]:
    """Tokens de la fuente sin NUEVA_LINEA ni EOF"""
    tokens, _ = escanear(fuente)
    return [t for t in tokens if not t.is_new_line() and not t.is_eof()]


def nombres(tipos: List[TokenType]) -> str:
    return " ".join(t.name for t in tipos)


def titulo(texto: str) -> None:
    print("\n" + "=" * 78)
    print(f" {texto}")
    print("=" * 78)


def subtitulo(texto: str) -> None:
    print(f"\n  --- {texto} ---")


# =====================================================================
# FUNCIONES DE PRUEBA
# =====================================================================

def probar_simbolo(r: Resultados, fuente: str, tipo: TokenType,
                   individual: Validador, grupo: Validador) -> None:
    """Escanea un símbolo solo y comprueba su tipo, su validador individual y el de grupo"""
    tokens = tokens_utiles(fuente)
    ok = (len(tokens) == 1
          and tokens[0].type == tipo
          and individual(tokens[0])
          and grupo(tokens[0]))
    detalle = f"{fuente!r:<6} → {tipo.name:<15} {individual.__name__}()  {grupo.__name__}()"
    if not ok:
        detalle += f"   [obtenido: {[(t.type.name, t.value) for t in tokens]}]"
    r.verificar(ok, detalle)


def probar_secuencia(r: Resultados, fuente: str, esperados: List[TokenType], descripcion: str) -> None:
    """Comprueba que el Scanner genere exactamente esa secuencia de tipos"""
    obtenidos = [t.type for t in tokens_utiles(fuente)]
    detalle = f"{fuente!r:<11} → {nombres(esperados):<46} {descripcion}"
    if obtenidos != esperados:
        detalle += f"   [obtenido: {nombres(obtenidos)}]"
    r.verificar(obtenidos == esperados, detalle)


def probar_negativo(r: Resultados, fuente: str, validador: Validador, descripcion: str) -> None:
    """Comprueba que un validador NO acepte el token"""
    token = tokens_utiles(fuente)[0]
    r.verificar(not validador(token), f"{fuente!r:<6} → {validador.__name__}() = False   {descripcion}")


# =====================================================================
# SECCIONES
# =====================================================================

def seccion_programa(r: Resultados) -> List[Token]:
    titulo("1. ANÁLISIS LÉXICO DEL PROGRAMA DE PRUEBA")

    print("\n  Código fuente:\n")
    for numero, linea in enumerate(PROGRAMA_PRUEBA.splitlines(), start=1):
        print(f"  {numero:>3} | {linea}")

    tokens, scanner = escanear(PROGRAMA_PRUEBA)

    print(f"\n  {'LÍN:COL':<9}{'TIPO':<16}{'LEXEMA':<24}CATEGORÍA")
    print("  " + "-" * 74)
    for token in tokens:
        if token.is_new_line():
            continue
        posicion = f"{token.linea}:{token.columna}"
        print(f"  {posicion:<9}{token.type.name:<16}{token.value!r:<24}{token.categoria()}")

    print()
    r.verificar(not scanner.errores, "El programa de prueba se analizó sin errores léxicos")
    r.verificar(tokens[-1].is_eof(), "El último token generado es EOF")
    return tokens


def seccion_operadores(r: Resultados) -> None:
    titulo("2. OPERADORES ARITMÉTICOS, DE COMPARACIÓN Y LÓGICOS")

    subtitulo("Cada operador: tipo de token, validador individual y validador de grupo")
    for fuente, tipo, individual, grupo in CASOS_OPERADORES:
        probar_simbolo(r, fuente, tipo, individual, grupo)

    todos_son_operadores = all(tokens_utiles(fuente)[0].is_operator() for fuente, *_ in CASOS_OPERADORES)
    r.verificar(todos_son_operadores, "is_operator() reconoce los 14 operadores")

    subtitulo("Operadores de doble carácter y casos límite")
    for fuente, esperados, descripcion in CASOS_LIMITE_OPERADORES:
        probar_secuencia(r, fuente, esperados, descripcion)

    subtitulo("Validadores que NO deben confundirse")
    for fuente, validador, descripcion in CASOS_NEGATIVOS_OPERADORES:
        probar_negativo(r, fuente, validador, descripcion)


def seccion_delimitadores(r: Resultados) -> None:
    titulo("3. SÍMBOLOS DELIMITADORES Y DE AGRUPACIÓN")

    subtitulo("Cada símbolo: tipo de token, validador individual y validador de grupo")
    for fuente, tipo, individual, grupo in CASOS_DELIMITADORES:
        probar_simbolo(r, fuente, tipo, individual, grupo)

    subtitulo("Símbolos dentro de expresiones")
    for fuente, esperados, descripcion in CASOS_LIMITE_DELIMITADORES:
        probar_secuencia(r, fuente, esperados, descripcion)

    subtitulo("Validadores que NO deben confundirse")
    for fuente, validador, descripcion in CASOS_NEGATIVOS_DELIMITADORES:
        probar_negativo(r, fuente, validador, descripcion)


def seccion_palabras_cierre(r: Resultados) -> None:
    titulo("4. PALABRAS CLAVE DE CIERRE (diccionario → TokenType → validador)")

    diccionario = Scanner("").keywords
    validadores_cierre = [validador for _, _, validador in PALABRAS_DE_CIERRE]

    for palabra, tipo, validador in PALABRAS_DE_CIERRE:
        subtitulo(palabra)
        r.verificar(diccionario.get(palabra) == tipo,
                    f"Registrada en el diccionario del Scanner → TokenType.{tipo.name}")

        tokens = tokens_utiles(palabra)
        if len(tokens) != 1:
            r.verificar(False, f"El Scanner debía generar un solo token para '{palabra}'")
            continue
        token = tokens[0]

        r.verificar(token.type == tipo, f"El Scanner genera TokenType.{tipo.name}")
        r.verificar(validador(token), f"{validador.__name__}() = True")
        otros = [v.__name__ for v in validadores_cierre if v is not validador and v(token)]
        r.verificar(not otros, "Ningún otro validador de cierre la acepta"
                    + (f"   [la aceptan: {otros}]" if otros else ""))
        r.verificar(token.is_closing_keyword() and token.is_keyword(),
                    "is_closing_keyword() = True  e  is_keyword() = True")

    subtitulo("Palabras de apertura")
    for apertura, validador in APERTURAS:
        token = tokens_utiles(apertura)[0]
        r.verificar(not validador(token) and not token.is_closing_keyword(),
                    f"'{apertura}' es palabra clave de apertura, no de cierre ({validador.__name__}() = False)")


def seccion_cobertura(r: Resultados, tokens: List[Token]) -> None:
    titulo("5. COBERTURA: ELEMENTOS PEDIDOS DENTRO DEL PROGRAMA DE PRUEBA")
    print()
    for categoria, lexemas in REQUERIDOS.items():
        encontrados = {token.value for token in tokens if token.categoria() == categoria}
        faltantes = [lexema for lexema in lexemas if lexema not in encontrados]
        detalle = f"{categoria:<25} {'  '.join(lexemas)}"
        if faltantes:
            detalle += f"   [faltan: {faltantes}]"
        r.verificar(not faltantes, detalle)


# =====================================================================
# PUNTO DE ENTRADA
# =====================================================================

def main():
    print("=" * 78)
    print(" U2 A2 — PRÁCTICA: EXTENSIÓN DE VALIDADORES LÉXICOS EN TOKEN")
    print(" Programación de Sistemas de Base 1")
    print("=" * 78)

    resultados = Resultados()

    tokens = seccion_programa(resultados)
    seccion_operadores(resultados)
    seccion_delimitadores(resultados)
    seccion_palabras_cierre(resultados)
    seccion_cobertura(resultados, tokens)

    titulo("RESUMEN")
    print(f"\n  Pruebas aprobadas: {resultados.aprobadas}/{resultados.total}")
    if resultados.fallidas == 0:
        print("  ✅ Todos los validadores léxicos funcionan correctamente.\n")
    else:
        print(f"  ❌ {resultados.fallidas} prueba(s) fallaron.\n")


if __name__ == "__main__":
    main()
