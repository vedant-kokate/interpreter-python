import sys

from app.errors import LoxRuntimeError, ParseError
from app.expr import to_string
from app.interpreter import create_globals, evaluate, execute, stringify
from app.parser import Parser
from app.resolver import Resolver
from app.scanner import scan

# Each Lox call uses several Python calls, so the default of 1000 is too low.
RECURSION_LIMIT = 10_000


def main():
    if len(sys.argv) < 3:
        print(
            "Usage: ./your_program.sh <tokenize|parse|evaluate|run> <filename>",
            file=sys.stderr,
        )
        exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]

    if command not in ("tokenize", "parse", "evaluate", "run"):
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

    if command == "tokenize":
        return

    parser = Parser(tokens)
    try:
        if command == "run":
            statements = parser.parse_program()
            Resolver().resolve_all(statements)
        else:
            expression = parser.parse()
    except ParseError as error:
        print(error, file=sys.stderr)
        exit(65)

    if command == "parse":
        print(to_string(expression))
        return

    sys.setrecursionlimit(RECURSION_LIMIT)
    environment = create_globals()
    try:
        if command == "run":
            for statement in statements:
                execute(statement, environment)
        else:
            print(stringify(evaluate(expression, environment)))
    except LoxRuntimeError as error:
        print(error, file=sys.stderr)
        exit(70)


if __name__ == "__main__":
    main()
