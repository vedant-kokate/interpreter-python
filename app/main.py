import re
import sys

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


def main():
    if len(sys.argv) < 3:
        print("Usage: ./your_program.sh tokenize <filename>", file=sys.stderr)
        exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]

    if command != "tokenize":
        print(f"Unknown command: {command}", file=sys.stderr)
        exit(1)

    with open(filename) as file:
        file_contents = file.read()

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    token_types = {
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

    line = 1
    had_error = False
    position = 0

    while position < len(file_contents):
        if file_contents.startswith("//", position):
            # Skip the comment but leave the newline, so it still gets counted.
            while position < len(file_contents) and file_contents[position] != "\n":
                position += 1
            continue

        if file_contents[position] == '"':
            end = file_contents.find('"', position + 1)
            if end == -1:
                # Like the book, report the line where scanning stopped (end of file).
                line += file_contents.count("\n", position)
                print(f"[line {line}] Error: Unterminated string.", file=sys.stderr)
                had_error = True
                break

            literal = file_contents[position + 1 : end]
            print(f'STRING "{literal}" {literal}')
            line += literal.count("\n")
            position = end + 1
            continue

        number = NUMBER_PATTERN.match(file_contents, position)
        if number:
            print(f"NUMBER {number.group()} {float(number.group())}")
            position = number.end()
            continue

        identifier = IDENTIFIER_PATTERN.match(file_contents, position)
        if identifier:
            word = identifier.group()
            token_type = word.upper() if word in RESERVED_WORDS else "IDENTIFIER"
            print(f"{token_type} {word} null")
            position = identifier.end()
            continue

        # Prefer the longest match, so "==" is one token rather than two.
        lexeme = file_contents[position : position + 2]
        if lexeme not in token_types:
            lexeme = file_contents[position]
        position += len(lexeme)

        if lexeme == "\n":
            line += 1
        if lexeme.isspace():
            continue
        if lexeme not in token_types:
            print(
                f"[line {line}] Error: Unexpected character: {lexeme}",
                file=sys.stderr,
            )
            had_error = True
            continue
        print(f"{token_types[lexeme]} {lexeme} null")

    print("EOF  null")

    if had_error:
        exit(65)


if __name__ == "__main__":
    main()
