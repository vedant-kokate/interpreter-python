from app.expr import Binary, Grouping, Literal, Unary
from app.stmt import Expression, Print


class LoxRuntimeError(Exception):
    def __init__(self, token, message):
        super().__init__(f"{message}\n[line {token.line}]")


def execute(stmt):
    """Run a statement."""
    if isinstance(stmt, Print):
        print(stringify(evaluate(stmt.expression)))
    elif isinstance(stmt, Expression):
        evaluate(stmt.expression)
    else:
        raise TypeError(f"Unknown statement: {stmt!r}")


def evaluate(expr):
    """Return the value of a syntax tree."""
    if isinstance(expr, Literal):
        return expr.value
    if isinstance(expr, Grouping):
        return evaluate(expr.expression)
    if isinstance(expr, Unary):
        right = evaluate(expr.right)
        if expr.operator.type == "MINUS":
            if not is_number(right):
                raise LoxRuntimeError(expr.operator, "Operand must be a number.")
            return -right
        return not is_truthy(right)
    if isinstance(expr, Binary):
        return evaluate_binary(expr)

    raise TypeError(f"Unknown expression: {expr!r}")


def evaluate_binary(expr):
    left = evaluate(expr.left)
    right = evaluate(expr.right)
    operator = expr.operator.type

    if operator == "STAR":
        check_numbers(expr.operator, left, right)
        return left * right
    if operator == "SLASH":
        check_numbers(expr.operator, left, right)
        return left / right
    if operator == "PLUS":
        both_strings = isinstance(left, str) and isinstance(right, str)
        if not both_strings and not (is_number(left) and is_number(right)):
            raise LoxRuntimeError(
                expr.operator, "Operands must be two numbers or two strings."
            )
        return left + right
    if operator == "MINUS":
        check_numbers(expr.operator, left, right)
        return left - right
    if operator == "GREATER":
        check_numbers(expr.operator, left, right)
        return left > right
    if operator == "GREATER_EQUAL":
        check_numbers(expr.operator, left, right)
        return left >= right
    if operator == "LESS":
        check_numbers(expr.operator, left, right)
        return left < right
    if operator == "LESS_EQUAL":
        check_numbers(expr.operator, left, right)
        return left <= right
    if operator == "EQUAL_EQUAL":
        return is_equal(left, right)
    if operator == "BANG_EQUAL":
        return not is_equal(left, right)

    raise ValueError(f"Unknown binary operator: {expr.operator.lexeme}")


def check_numbers(operator, left, right):
    if not (is_number(left) and is_number(right)):
        raise LoxRuntimeError(operator, "Operands must be numbers.")


def is_number(value):
    """Every Lox number is a float, so this also rejects booleans."""
    return isinstance(value, float)


def is_equal(left, right):
    """Compare types too, because Python treats 1.0 and True as equal."""
    return type(left) is type(right) and left == right


def is_truthy(value):
    """Only false and nil are falsy in Lox, so 0 and "" are truthy."""
    return value is not None and value is not False


def stringify(value):
    """Format a value the way Lox prints it."""
    if value is None:
        return "nil"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        # Lox prints whole numbers without a decimal point.
        text = str(value)
        return text[:-2] if text.endswith(".0") else text
    return value
