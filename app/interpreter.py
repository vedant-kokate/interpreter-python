from app.expr import Binary, Grouping, Literal, Unary


def evaluate(expr):
    """Return the value of a syntax tree."""
    if isinstance(expr, Literal):
        return expr.value
    if isinstance(expr, Grouping):
        return evaluate(expr.expression)
    if isinstance(expr, Unary):
        right = evaluate(expr.right)
        if expr.operator.type == "MINUS":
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
        return left * right
    if operator == "SLASH":
        return left / right
    if operator == "PLUS":
        return left + right
    if operator == "MINUS":
        return left - right
    if operator == "GREATER":
        return left > right
    if operator == "GREATER_EQUAL":
        return left >= right
    if operator == "LESS":
        return left < right
    if operator == "LESS_EQUAL":
        return left <= right

    raise NotImplementedError(f"Cannot evaluate {expr.operator.lexeme} yet")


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
