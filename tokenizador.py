from enum import Enum, auto

class TokenType(Enum):
    RESERVED_WORD = auto()
    IDENTIFIER = auto()
    LITERAL_NUM = auto()
    LITERAL_STR = auto()
    OPERATOR = auto()
    DELIMITER = auto()
    COMMENT = auto()

class Token:
    def __init__(self, type, lexeme, line, column):
        self.type = type
        self.lexeme = lexeme
        self.line = line
        self.column = column
    
    def __str__(self):
        return f"{self.type.name:20} | {self.lexeme:25} | line {self.line}, col {self.column}"

#Tabla de simbolos
class Symbol:
    def __init__(self, name, type, line):
        self.name = name
        self.type = type
        self.line = line

    def __str__(self):
        return f"{self.name:20} | {self.type:10} | line {self.line}"

class Lexer:
    RESERVED_WORDS = {
        "public", "class", "static", "final", "void",
        "int", "double", "if", "else", "return",
        "new", "String"
    }

    OPERATORS = {
        "+", "-", "*", "/", "=",
        "<", ">", "!", "&", "|"
    }

    DELIMITERS = {
        "(", ")", "{", "}", ";",
        ",", "[", "]"
    }

    def __init__(self, code):
        self.code = code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens = []
        self.symbol_table = {}
    
    def actual(self):
        if self.pos >= len(self.code):
            return None
        return self.code[self.pos]

    def advance(self):
        if self.actual() == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        self.pos += 1
    
    def add_token(self, type, lexeme, line, column):
        self.tokens.append(Token(type, lexeme, line, column))

    def is_letter(self, c):
        return c.isalpha() or c == "_"
    
    def is_digit(self, c):
        return c.isdigit()
    

    # Funcion principal para el analisis
    
    def analyze(self):
        while self.actual() is not None:
            c = self.actual()

            if c.isspace():
                self.advance()
                continue

            if self.is_letter(c):
                self.read_identifier()
            elif self.is_digit(c):
                self.read_digit()
            elif c == '"':
                self.read_string()
            elif c == "/":
                self.read_comment_or_operator()
            elif c in self.OPERATORS:
                self.read_operator()
            elif c in self.DELIMITERS:
                self.add_token(TokenType.DELIMITER, c, self.line, self.column)
                self.advance()
            else:
                #algun caracter que no esta previsto jeje :b
                self.advance()
            
        return self.tokens


    # --------------------
    # Lectores

    def read_identifier(self):
        starting_col = self.column
        lexeme = ""

        while self.actual() and (self.is_letter(self.actual()) or self.is_digit(self.actual())):
            lexeme += self.actual()
            self.advance()
        
        if lexeme in self.RESERVED_WORDS:
            type = TokenType.RESERVED_WORD
        else:
            type = TokenType.IDENTIFIER
            if lexeme not in self.symbol_table:
                self.symbol_table[lexeme] = Symbol(lexeme, "identifier", self.line)
        
        self.add_token(type, lexeme, self.line, starting_col)
    
    def read_digit(self):
        starting_col = self.column
        lexeme = ""
        point = False

        while self.actual() and (self.is_digit(self.actual()) or self.actual() == "."):
            if self.actual() == ".":
                if point:
                    break
                point = True
            lexeme += self.actual()
            self.advance()
        
        self.add_token(TokenType.LITERAL_NUM, lexeme, self.line, starting_col)

    def read_string(self):
        starting_col = self.column
        lexeme = ""
        self.advance()

        while self.actual() and self.actual() != '"':
            lexeme += self.actual()
            self.advance()
        
        self.advance()
        self.add_token(TokenType.LITERAL_STR, lexeme, self.line, starting_col)
    
    def read_operator(self):
        starting_col = self.column
        lexeme = self.actual()
        self.advance()

        if self.actual() and lexeme + self.actual() in {"==", "<=", ">=", "++", "--", "&&", "||"}:
            lexeme += self.actual()
            self.advance()
        
        self.add_token(TokenType.OPERATOR, lexeme, self.line, starting_col)

    def read_comment_or_operator(self):
        starting_col = self.column
        self.advance()

        if self.actual() == "/":  # comentario de linea
            self.advance()
            lexeme = ""
            while self.actual() and self.actual() != "\n":
                lexeme += self.actual()
                self.advance()
            self.add_token(TokenType.COMMENT, lexeme, self.line, starting_col)
        
        elif self.actual() == "*":  # comentario de bloque
            self.advance()
            lexeme = ""
            while self.actual() and not (self.actual() == "*" and self.code[self.pos + 1] == "/"):
                lexeme += self.actual()
                self.advance()
            self.advance()
            self.advance()
            self.add_token(TokenType.COMMENT, lexeme, self.line, starting_col)
        
        else:
            self.add_token(TokenType.OPERATOR, "/", self.line, starting_col)

# Main loop
if __name__ == "__main__":
    with open("programa.java", "r", encoding="utf-8") as file:
        code = file.read()

    lexer = Lexer(code)
    tokens = lexer.analyze()

    print("\n=== Tokens ===")
    for t in tokens:
        print(t)
    
    print("\n=== Tabla de Simbolos ===")
    for s in lexer.symbol_table.values():
        print(s)