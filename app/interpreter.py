from app.expr import Literal


def evaluate(expr):
    """Return the value of a syntax tree."""
    if isinstance(expr, Literal):
        return expr.value

    raise NotImplementedError(f"Cannot evaluate {type(expr).__name__} yet")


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
