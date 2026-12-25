import sys

from app.expr import to_string
from app.parser import ParseError, Parser
from app.scanner import scan


def main():
    if len(sys.argv) < 3:
        print("Usage: ./your_program.sh <tokenize|parse> <filename>", file=sys.stderr)
        exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]

    if command not in ("tokenize", "parse"):
        print(f"Unknown command: {command}", file=sys.stderr)
        exit(1)

    with open(filename) as file:
        source = file.read()

    tokens, had_error = scan(source)

    if command == "tokenize":
        for token in tokens:
            print(token)

    if had_error:
        exit(65)

    if command == "parse":
        try:
            expression = Parser(tokens).parse()
        except ParseError as error:
            print(error, file=sys.stderr)
            exit(65)
        print(to_string(expression))


if __name__ == "__main__":
    main()
