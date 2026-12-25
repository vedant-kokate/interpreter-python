import sys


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
    }

    line = 1
    had_error = False

    for character in file_contents:
        if character == "\n":
            line += 1
        if character.isspace():
            continue
        if character not in token_types:
            print(
                f"[line {line}] Error: Unexpected character: {character}",
                file=sys.stderr,
            )
            had_error = True
            continue
        print(f"{token_types[character]} {character} null")

    print("EOF  null")

    if had_error:
        exit(65)


if __name__ == "__main__":
    main()
