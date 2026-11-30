from typing import Any
from dataclasses import dataclass
from TokenTypes import TokenType


@dataclass
class Token:
    type: TokenType
    value: Any
    linea: int
    columna: int = 1
    posicion: int = 0

    def __str__(self) -> str:
        return f"Token({self.type}, {repr(self.value)}, linea = {self.linea}, columna = {self.columna})"

    def __repr__(self) -> str:
        return (f"Token(type={self.type}, value={self.value!r}, "
                f"linea={self.linea}, columna={self.columna}, posicion={self.posicion})")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Token):
            return False
        return self.type == other.type and self.value == other.value

    #token.is_type(TokenType.NUMERO)
    def is_type(self, token_type: TokenType) -> bool:
        return self.type == token_type

    #token.has_value("avanzar")
    def has_value(self, expected_value: Any) -> bool:
        return self.value == expected_value

    #token.matches(TokenType.NUMERO, 100)
    def matches(self, token_type: TokenType, value: Any = None) -> bool:
        if value is None:
            return self.is_type(token_type)
        return self.is_type(token_type) and self.has_value(value)

    #Metodos especificos para tipos comunes
    def is_sentence(self) -> bool:
        return self.is_type(TokenType.SENTENCIA)

    def is_numeric(self) -> bool:
        return self.is_type(TokenType.NUMERO)

    def is_identifier(self) -> bool:
        return self.is_type(TokenType.ID)

    def is_string(self) -> bool:
        return self.is_type(TokenType.CADENA)

    def is_boolean(self) -> bool:
        return self.is_type(TokenType.BOOLEANO)

    def is_keyword(self) -> bool:
        # Palabras clave de apertura e intermedias + las de cierre
        return self.type in [
            TokenType.SI,
            TokenType.ENTONCES,
            TokenType.SINO,
            TokenType.MIENTRAS,
            TokenType.PARA,
            TokenType.REPETIR,
            TokenType.FUNCION,
        ] or self.is_closing_keyword()

    def is_operator(self) -> bool:
        # Reutiliza los validadores de cada grupo en lugar de repetir la lista
        return (self.is_assignment()
                or self.is_arithmetic_operator()
                or self.is_comparison_operator()
                or self.is_logical_operator())

    def is_comparison_operator(self) -> bool:
        return self.type in [
            TokenType.IGUAL,
            TokenType.DIFERENTE,
            TokenType.MENOR,
            TokenType.MAYOR,
            TokenType.MENOR_IGUAL,
            TokenType.MAYOR_IGUAL,
        ]

    def is_arithmetic_operator(self) -> bool:
        return self.type in [
            TokenType.SUMA,
            TokenType.RESTA,
            TokenType.MULTIPLICACION,
            TokenType.DIVISION,
            TokenType.MODULO,
        ]

    def is_logical_operator(self) -> bool:
        return self.type in [
            TokenType.AND,
            TokenType.OR,
            TokenType.NOT,
        ]

    #clase 10 de septiembre
    def is_delimiter(self) -> bool:
        return self.type in [
            TokenType.DOSPUNTOS,
            TokenType.COMA,
            TokenType.PUNTO,
            TokenType.PUNTO_COMA,
        ]

    def is_grouping(self) -> bool:
        return self.type in [
            TokenType.CORCHETE_IZQ,
            TokenType.CORCHETE_DER,
            TokenType.PAREN_IZQ,
            TokenType.PAREN_DER,
            TokenType.LLAVE_IZQ,
            TokenType.LLAVE_DER,
        ]

    def is_color(self) -> bool:
        return self.is_type(TokenType.COLOR)

    def is_direction(self) -> bool:
        return self.is_type(TokenType.DIRECCION)

    def is_eof(self) -> bool:
        return self.is_type(TokenType.EOF)

    def is_comment(self) -> bool:
        return self.is_type(TokenType.COMENTARIO)

    def is_new_line(self) -> bool:
        return self.is_type(TokenType.NUEVA_LINEA)

    #Metodos adicionales para estructuras de control especificas
    def is_if(self) -> bool:
        return self.matches(TokenType.SI, "si")

    def is_else(self) -> bool:
        return self.matches(TokenType.SINO, "sino")

    def is_while(self) -> bool:
        return self.matches(TokenType.MIENTRAS, "mientras")

    def is_for(self) -> bool:
        return self.matches(TokenType.PARA, "para")

    def is_repeat(self) -> bool:
        return self.matches(TokenType.REPETIR, "repetir")

    def is_then(self) -> bool:
        return self.matches(TokenType.ENTONCES, "entonces")

    def is_function(self) -> bool:
        return self.matches(TokenType.FUNCION, "funcion")

    # =================================================================
    # U2 A2: VALIDADORES INDIVIDUALES
    # =================================================================

    # ---------- OPERADORES ----------

    # Asignación
    def is_assignment(self) -> bool:
        return self.matches(TokenType.ASIGNACION, "=")

    # Aritméticos:  +  -  *  /  %
    def is_addition(self) -> bool:
        return self.is_type(TokenType.SUMA) and self.has_value("+")

    def is_subtraction(self) -> bool:
        return self.is_type(TokenType.RESTA) and self.has_value("-")

    def is_multiplication(self) -> bool:
        return self.is_type(TokenType.MULTIPLICACION) and self.has_value("*")

    def is_division(self) -> bool:
        return self.is_type(TokenType.DIVISION) and self.has_value("/")

    def is_modulo(self) -> bool:
        return self.is_type(TokenType.MODULO) and self.has_value("%")

    # Comparación:  ==  !=  <  >  <=  >=
    def is_equal(self) -> bool:
        return self.is_type(TokenType.IGUAL) and self.has_value("==")

    def is_different(self) -> bool:
        return self.is_type(TokenType.DIFERENTE) and self.has_value("!=")

    def is_less(self) -> bool:
        return self.is_type(TokenType.MENOR) and self.has_value("<")

    def is_greater(self) -> bool:
        return self.is_type(TokenType.MAYOR) and self.has_value(">")

    def is_less_equal(self) -> bool:
        return self.is_type(TokenType.MENOR_IGUAL) and self.has_value("<=")

    def is_greater_equal(self) -> bool:
        return self.is_type(TokenType.MAYOR_IGUAL) and self.has_value(">=")

    # Lógicos:  y  o  !
    def is_and(self) -> bool:
        return self.is_type(TokenType.AND) and self.has_value("y")

    def is_or(self) -> bool:
        return self.is_type(TokenType.OR) and self.has_value("o")

    def is_not(self) -> bool:
        return self.is_type(TokenType.NOT) and self.has_value("!")

    # ---------- DELIMITADORES:  ,  .  ;  : ----------

    def is_comma(self) -> bool:
        return self.is_type(TokenType.COMA) and self.has_value(",")

    def is_dot(self) -> bool:
        return self.is_type(TokenType.PUNTO) and self.has_value(".")

    def is_semicolon(self) -> bool:
        return self.is_type(TokenType.PUNTO_COMA) and self.has_value(";")

    def is_colon(self) -> bool:
        return self.is_type(TokenType.DOSPUNTOS) and self.has_value(":")

    # ---------- AGRUPACIÓN:  ( )  { }  [ ] ----------

    def is_left_paren(self) -> bool:
        return self.is_type(TokenType.PAREN_IZQ) and self.has_value("(")

    def is_right_paren(self) -> bool:
        return self.is_type(TokenType.PAREN_DER) and self.has_value(")")

    def is_left_brace(self) -> bool:
        return self.is_type(TokenType.LLAVE_IZQ) and self.has_value("{")

    def is_right_brace(self) -> bool:
        return self.is_type(TokenType.LLAVE_DER) and self.has_value("}")

    def is_left_bracket(self) -> bool:
        return self.is_type(TokenType.CORCHETE_IZQ) and self.has_value("[")

    def is_right_bracket(self) -> bool:
        return self.is_type(TokenType.CORCHETE_DER) and self.has_value("]")

    # ---------- PALABRAS CLAVE DE CIERRE ----------

    def is_end_if(self) -> bool:
        return self.is_type(TokenType.FIN_SI) and self.has_value("fin_si")

    def is_end_while(self) -> bool:
        return self.is_type(TokenType.FIN_MIENTRAS) and self.has_value("fin_mientras")

    def is_end_for(self) -> bool:
        return self.is_type(TokenType.FIN_PARA) and self.has_value("fin_para")

    def is_end_repeat(self) -> bool:
        return self.is_type(TokenType.FIN_REPETIR) and self.has_value("fin_repetir")

    def is_closing_keyword(self) -> bool:
        return self.type in [
            TokenType.FIN_SI,
            TokenType.FIN_MIENTRAS,
            TokenType.FIN_PARA,
            TokenType.FIN_REPETIR,
        ]

    # ---------- CLASIFICACIÓN (reutiliza los validadores de grupo) ----------

    def categoria(self) -> str:
        """Devuelve el nombre de la categoría léxica del token"""
        if self.is_arithmetic_operator():
            return "Operador aritmético"
        if self.is_comparison_operator():
            return "Operador de comparación"
        if self.is_logical_operator():
            return "Operador lógico"
        if self.is_assignment():
            return "Operador de asignación"
        if self.is_delimiter():
            return "Delimitador"
        if self.is_grouping():
            return "Agrupación"
        if self.is_closing_keyword():
            return "Palabra clave de cierre"
        if self.is_keyword():
            return "Palabra clave"
        if self.is_numeric():
            return "Número"
        if self.is_string():
            return "Cadena"
        if self.is_boolean():
            return "Booleano"
        if self.is_sentence():
            return "Instrucción turtle"
        if self.is_color():
            return "Color"
        if self.is_direction():
            return "Dirección"
        if self.is_identifier():
            return "Identificador"
        if self.is_new_line():
            return "Nueva línea"
        if self.is_eof():
            return "Fin de archivo"
        return "Otro"
