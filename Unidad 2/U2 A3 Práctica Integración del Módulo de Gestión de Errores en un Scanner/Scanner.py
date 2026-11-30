from TokenTypes import TokenType
from Token import Token
from typing import List, Dict, Any, Optional
from error_handler import ErrorHandler


class Scanner:
    # Secuencias de escape válidas dentro de una cadena: \n  \t  \"  \\
    SECUENCIAS_ESCAPE = {
        'n': '\n',
        't': '\t',
        '"': '"',
        '\\': '\\',
    }

    def __init__(self, fuente: str, error_handler: Optional[ErrorHandler] = None):
        self.fuente = fuente
        self.tokens: List[Token] = []
        self.inicio = 0
        self.actual = 0
        self.linea = 1
        self.columna = 1
        self.posicion = 0

        # Línea y columna donde empieza el lexema que se está leyendo
        self.linea_inicio = 1
        self.columna_inicio = 1

        # Inyección del manejador de errores: el Scanner NO lanza excepciones,
        # todas las anomalías léxicas se reportan a este objeto
        self.error_handler = error_handler if error_handler is not None else ErrorHandler()

        # Palabras clave y sus correspondientes tipos de token
        self.keywords: Dict[str, TokenType] = {
            # Estructuras de control (apertura e intermedias)
            'si': TokenType.SI,
            'entonces': TokenType.ENTONCES,
            'sino': TokenType.SINO,
            'mientras': TokenType.MIENTRAS,
            'para': TokenType.PARA,
            'repetir': TokenType.REPETIR,
            'funcion': TokenType.FUNCION,

            # Palabras clave de cierre
            'fin_si': TokenType.FIN_SI,
            'fin_mientras': TokenType.FIN_MIENTRAS,
            'fin_para': TokenType.FIN_PARA,
            'fin_repetir': TokenType.FIN_REPETIR,

            # Literales booleanos
            'verdadero': TokenType.BOOLEANO,
            'falso': TokenType.BOOLEANO,

            # Operadores lógicos escritos como palabra
            # ('!' es un símbolo y se reconoce en scan_token)
            'y': TokenType.AND,
            'o': TokenType.OR,
        }

        # Instrucciones específicas de turtle
        self.turtle_instructions = {
            'avanzar', 'retroceder', 'derecha', 'izquierda', 'posicionar', 'poner_x', 'poner_y', 'circulo', 'velocidad',
            'bajar_lapiz', 'levantar_lapiz', 'grosor_lapiz', 'color_lapiz', 'rellenar_color', 'comenzar_relleno',
            'terminar_relleno', 'reiniciar', 'limpiar', 'escribir', 'mostrar_tortuga', 'ocultar_tortuga', 'forma',
            'posicion', 'coord_x', 'coord_y', 'direccion', 'distancia', 'grados', 'radianes', 'esta_bajado', 'color',
            'es_visible', 'girar', 'grosor'
        }

        # Colores predefinidos
        self.colors = {
            'rojo', 'azul', 'verde', 'amarillo', 'negro', 'blanco', 'naranja', 'morado', 'rosa', 'gris', 'marron',
            'cyan'
        }

        # Direcciones predefinidas
        self.directions = {
            'norte', 'sur', 'este', 'oeste'
        }

    def scan_tokens(self) -> List[Token]:
        """
        Escanea todo el código fuente y devuelve una lista de tokens.
        Los errores se registran en el error_handler y el análisis continúa.
        Solo si el error_handler registra un error FATAL (ej. demasiados
        errores) lanza ErrorFatal, y el análisis se detiene.
        """
        while not self.is_at_end():
            self.marcar_inicio()
            self.scan_token()

        # Añadir token de fin de archivo
        self.marcar_inicio()
        self.add_token(TokenType.EOF, "")
        return self.tokens

    def marcar_inicio(self):
        """Guarda la posición, línea y columna donde empieza el siguiente lexema"""
        self.inicio = self.actual
        self.linea_inicio = self.linea
        self.columna_inicio = self.columna

    def scan_token(self):
        """Procesa el siguiente simbolo"""
        c = self.advance()

        # Símbolos de agrupación
        if c == '(':
            self.add_token(TokenType.PAREN_IZQ)
        elif c == ')':
            self.add_token(TokenType.PAREN_DER)
        elif c == '{':
            self.add_token(TokenType.LLAVE_IZQ)
        elif c == '}':
            self.add_token(TokenType.LLAVE_DER)
        elif c == '[':
            self.add_token(TokenType.CORCHETE_IZQ)
        elif c == ']':
            self.add_token(TokenType.CORCHETE_DER)

        # Delimitadores
        elif c == ',':
            self.add_token(TokenType.COMA)
        elif c == '.':
            self.add_token(TokenType.PUNTO)
        elif c == ';':
            self.add_token(TokenType.PUNTO_COMA)
        elif c == ':':
            self.add_token(TokenType.DOSPUNTOS)

        # Tokens adicionales
        elif c == '?':
            self.add_token(TokenType.PREGUNTA)
        elif c == '&':
            self.add_token(TokenType.AMPERSAND)

        # Operadores de uno o dos caracteres
        elif c == '=':
            self.add_token(TokenType.IGUAL if self.match('=') else TokenType.ASIGNACION)
        elif c == '!':
            self.add_token(TokenType.DIFERENTE if self.match('=') else TokenType.NOT)
        elif c == '<':
            self.add_token(TokenType.MENOR_IGUAL if self.match('=') else TokenType.MENOR)
        elif c == '>':
            self.add_token(TokenType.MAYOR_IGUAL if self.match('=') else TokenType.MAYOR)

        # Operadores aritméticos
        elif c == '+':
            self.add_token(TokenType.SUMA)
        elif c == '-':
            self.add_token(TokenType.RESTA)
        elif c == '*':
            self.add_token(TokenType.MULTIPLICACION)
        elif c == '/':
            # Lógica para ignorar comentarios con //
            if self.match('/'):
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.DIVISION)
        elif c == '%':
            self.add_token(TokenType.MODULO)

        # Espacios en blanco
        elif c in ' \t\r':
            pass  # Ignorar espacios en blanco

        # Nueva línea
        elif c == '\n':
            self.add_token(TokenType.NUEVA_LINEA)
            self.linea += 1
            self.columna = 1  # La siguiente línea empieza en la columna 1

        # Cadenas de texto
        elif c == '"':
            self.string()

        # Números
        elif self.is_digit(c):
            self.number()

        # Identificadores y palabras clave
        elif self.is_alpha(c):
            self.identifier()

        else:
            # Carácter desconocido: en lugar de lanzar una excepción,
            # se reporta al manejador y el análisis continúa
            self.error_handler.report_unknown_char(c, self.linea_inicio, self.columna_inicio, self.inicio)

    def add_token(self, token_type: TokenType, value: Any = None):
        """Añade un nuevo token a la lista"""
        if value is None:
            value = self.fuente[self.inicio:self.actual]

        self.tokens.append(Token(
            type=token_type,
            value=value,
            linea=self.linea_inicio,
            columna=self.columna_inicio,
            posicion=self.inicio
        ))

    def advance(self) -> str:
        """Devuelve el siguiente carácter a analizar y avanza la posición"""
        if self.is_at_end():
            return '\0'

        c = self.fuente[self.actual]
        self.actual += 1
        self.columna += 1
        self.posicion += 1
        return c

    def match(self, expected: str) -> bool:
        """Verifica si el siguiente carácter coincide con el esperado"""
        if self.is_at_end():
            return False
        if self.fuente[self.actual] != expected:
            return False

        self.actual += 1
        self.columna += 1
        self.posicion += 1
        return True

    def is_at_end(self) -> bool:
        """Verifica si se ha llegado al final del código fuente"""
        return self.actual >= len(self.fuente)

    @staticmethod
    def is_digit(c: str) -> bool:
        """Solo dígitos del 0 al 9 (evita aceptar caracteres como '²')"""
        return '0' <= c <= '9'

    @staticmethod
    def is_alpha(c: str) -> bool:
        """Letras (incluye acentos y ñ) o guion bajo"""
        return c.isalpha() or c == '_'

    def is_alphanumeric(self, c: str) -> bool:
        return self.is_alpha(c) or self.is_digit(c)

    def identifier(self):
        """Procesa un identificador o palabra clave"""
        while self.is_alphanumeric(self.peek()):
            self.advance()

        text = self.fuente[self.inicio:self.actual]

        # Verificar si es una palabra clave
        if text in self.keywords:
            token_type = self.keywords[text]
            self.add_token(token_type, text)
        # Verificar si es una instruccion de turtle
        elif text in self.turtle_instructions:
            self.add_token(TokenType.SENTENCIA, text)
        # Verificar si es un color
        elif text in self.colors:
            self.add_token(TokenType.COLOR, text)
        # Verificar si es una dirección
        elif text in self.directions:
            self.add_token(TokenType.DIRECCION, text)
        # Es un identificador regular
        else:
            self.add_token(TokenType.ID, text)

    def number(self):
        """Procesa un número (entero o decimal)"""
        while self.is_digit(self.peek()):
            self.advance()

        # Parte decimal
        if self.peek() == '.' and self.is_digit(self.peek_next()):
            self.advance()  # Consume el punto
            while self.is_digit(self.peek()):
                self.advance()

        # Número mal formado: letras pegadas (12abc) o un segundo punto decimal (4.5.6)
        if self.is_alpha(self.peek()) or (self.peek() == '.' and self.is_digit(self.peek_next())):
            while self.is_alphanumeric(self.peek()) or (self.peek() == '.' and self.is_alphanumeric(self.peek_next())):
                self.advance()
            text = self.fuente[self.inicio:self.actual]
            # Se reporta el error y se descarta el lexema completo
            self.error_handler.report_invalid_number(text, self.linea_inicio, self.columna_inicio, self.inicio)
            return

        text = self.fuente[self.inicio:self.actual]

        try:
            value = float(text) if '.' in text else int(text)
        except ValueError:
            self.error_handler.report_invalid_number(text, self.linea_inicio, self.columna_inicio, self.inicio)
            return

        # Ceros a la izquierda (007): es una advertencia, el número sí se acepta
        parte_entera = text.split('.')[0]
        if len(parte_entera) > 1 and parte_entera.startswith('0'):
            self.error_handler.report_leading_zeros(text, self.linea_inicio, self.columna_inicio, self.inicio)

        self.add_token(TokenType.NUMERO, value)

    def string(self):
        """Procesa una cadena de texto entre comillas"""
        caracteres: List[str] = []

        while self.peek() != '"' and not self.is_at_end():
            c = self.advance()
            if c == '\\':
                self.escape(caracteres)
            else:
                if c == '\n':
                    self.linea += 1
                    self.columna = 1
                caracteres.append(c)

        if self.is_at_end():
            # Cadena sin terminar: se reporta al manejador en lugar de lanzar una excepción
            self.error_handler.report_unterminated_string(
                linea=self.linea_inicio,
                columna=self.columna_inicio,
                posicion=self.inicio
            )
            return

        self.advance()  # Consume la comilla de cierre

        # El valor ya no lleva comillas y las secuencias de escape están convertidas
        self.add_token(TokenType.CADENA, ''.join(caracteres))

    def escape(self, caracteres: List[str]):
        """Procesa lo que sigue a una '\\' dentro de una cadena"""
        # Posición de la '\' (ya fue consumida por advance)
        linea, columna, posicion = self.linea, self.columna - 1, self.actual - 1

        if self.is_at_end():
            return  # string() reportará la cadena sin terminar

        siguiente = self.advance()

        if siguiente in self.SECUENCIAS_ESCAPE:
            caracteres.append(self.SECUENCIAS_ESCAPE[siguiente])
        elif siguiente == '\n':
            # '\' al final de la línea: la cadena continúa en la siguiente línea
            self.linea += 1
            self.columna = 1
        else:
            # Secuencia inválida (ej. \q): se reporta y se conserva el carácter
            self.error_handler.report_invalid_escape('\\' + siguiente, linea, columna, posicion)
            caracteres.append(siguiente)

    def peek(self) -> str:
        """Mira el siguiente carácter sin consumirlo"""
        if self.is_at_end():
            return '\0'
        return self.fuente[self.actual]

    def peek_next(self) -> str:
        """Mira el carácter después del siguiente sin consumirlo"""
        if self.actual + 1 >= len(self.fuente):
            return '\0'
        return self.fuente[self.actual + 1]
