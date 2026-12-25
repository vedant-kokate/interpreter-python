from __future__ import annotations

import re
import sys
from dataclasses import dataclass

# A "." only belongs to the number if a digit follows it.
NUMBER_PATTERN = re.compile(r"[0-9]+(\.[0-9]+)?")
IDENTIFIER_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

RESERVED_WORDS = {
    "and",
    "class",
    "else",
    "false",
    "for",
    "fun",
    "if",
    "nil",
    "or",
    "print",
    "return",
    "super",
    "this",
    "true",
    "var",
    "while",
}

TOKEN_TYPES = {
    "(": "LEFT_PAREN",
    ")": "RIGHT_PAREN",
    "{": "LEFT_BRACE",
    "}": "RIGHT_BRACE",
    ",": "COMMA",
    ".": "DOT",
    "-": "MINUS",
    "+": "PLUS",
    ";": "SEMICOLON",
    "*": "STAR",
    "=": "EQUAL",
    "==": "EQUAL_EQUAL",
    "!": "BANG",
    "!=": "BANG_EQUAL",
    "<": "LESS",
    "<=": "LESS_EQUAL",
    ">": "GREATER",
    ">=": "GREATER_EQUAL",
    "/": "SLASH",
}


@dataclass
class Token:
    type: str
    lexeme: str
    literal: str | float | None
    line: int

    def __str__(self):
        literal = "null" if self.literal is None else self.literal
        return f"{self.type} {self.lexeme} {literal}"


def scan(source):
    """Return the tokens in source and whether there were any lexical errors."""
    tokens = []
    line = 1
    had_error = False
    position = 0

    while position < len(source):
        if source.startswith("//", position):
            # Skip the comment but leave the newline, so it still gets counted.
            while position < len(source) and source[position] != "\n":
                position += 1
            continue

        if source[position] == '"':
            end = source.find('"', position + 1)
            if end == -1:
                # Like the book, report the line where scanning stopped (end of file).
                line += source.count("\n", position)
                print(f"[line {line}] Error: Unterminated string.", file=sys.stderr)
                had_error = True
                break

            literal = source[position + 1 : end]
            line += literal.count("\n")
            tokens.append(Token("STRING", f'"{literal}"', literal, line))
            position = end + 1
            continue

        number = NUMBER_PATTERN.match(source, position)
        if number:
            lexeme = number.group()
            tokens.append(Token("NUMBER", lexeme, float(lexeme), line))
            position = number.end()
            continue

        identifier = IDENTIFIER_PATTERN.match(source, position)
        if identifier:
            word = identifier.group()
            token_type = word.upper() if word in RESERVED_WORDS else "IDENTIFIER"
            tokens.append(Token(token_type, word, None, line))
            position = identifier.end()
            continue

        # Prefer the longest match, so "==" is one token rather than two.
        lexeme = source[position : position + 2]
        if lexeme not in TOKEN_TYPES:
            lexeme = source[position]
        position += len(lexeme)

        if lexeme == "\n":
            line += 1
        if lexeme.isspace():
            continue
        if lexeme not in TOKEN_TYPES:
            print(
                f"[line {line}] Error: Unexpected character: {lexeme}",
                file=sys.stderr,
            )
            had_error = True
            continue
        tokens.append(Token(TOKEN_TYPES[lexeme], lexeme, None, line))

    tokens.append(Token("EOF", "", None, line))
    return tokens, had_error
