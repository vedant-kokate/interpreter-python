from app.callables import NATIVE_FUNCTIONS, NativeFunction
from app.environment import Environment
from app.errors import LoxRuntimeError
from app.expr import (
    Assign,
    Binary,
    Call,
    Get,
    Grouping,
    Literal,
    Logical,
    Set,
    Super,
    This,
    Unary,
    Variable,
)
from app.stmt import Block, Class, Expression, Function, If, Print, Return, Var, While


class ReturnSignal(Exception):
    """Raised by a return statement to unwind to the function call."""

    def __init__(self, value):
        super().__init__()
        self.value = value


class LoxFunction:
    """A function declared in Lox code."""

    def __init__(self, declaration, closure, is_initializer=False):
        self.declaration = declaration
        self.closure = closure
        self.is_initializer = is_initializer
        self.arity = len(declaration.parameters)

    def call(self, arguments):
        scope = Environment(self.closure)
        for parameter, argument in zip(self.declaration.parameters, arguments):
            scope.define(parameter.lexeme, argument)
        result = None
        try:
            for statement in self.declaration.body:
                execute(statement, scope)
        except ReturnSignal as signal:
            result = signal.value
        # An initializer always returns its instance, even after a bare return.
        return self.closure.values["this"] if self.is_initializer else result

    def bind(self, instance):
        """Return a copy of this method with "this" set to the instance."""
        scope = Environment(self.closure)
        scope.define("this", instance)
        return LoxFunction(self.declaration, scope, self.is_initializer)

    def __str__(self):
        return f"<fn {self.declaration.name.lexeme}>"


class LoxClass:
    """A class declared in Lox code. Calling it creates an instance."""

    def __init__(self, name, superclass, methods):
        self.name = name
        self.superclass = superclass
        self.methods = methods
        self.initializer = self.find_method("init")
        self.arity = self.initializer.arity if self.initializer else 0

    def call(self, arguments):
        instance = LoxInstance(self)
        if self.initializer:
            self.initializer.bind(instance).call(arguments)
        return instance

    def find_method(self, name):
        """Return a method from this class or its nearest ancestor, or None."""
        if name in self.methods:
            return self.methods[name]
        if self.superclass is not None:
            return self.superclass.find_method(name)
        return None

    def __str__(self):
        return self.name


class LoxInstance:
    def __init__(self, lox_class):
        self.lox_class = lox_class
        self.fields = {}

    def get(self, name):
        """Return a field, or a method if there is no field with that name."""
        if name.lexeme in self.fields:
            return self.fields[name.lexeme]
        method = self.lox_class.find_method(name.lexeme)
        if method is not None:
            return method.bind(self)
        raise LoxRuntimeError(name, f"Undefined property '{name.lexeme}'.")

    def set(self, name, value):
        self.fields[name.lexeme] = value

    def __str__(self):
        return f"{self.lox_class.name} instance"


def create_globals():
    """Return a global scope containing the native functions."""
    environment = Environment()
    for name, function in NATIVE_FUNCTIONS.items():
        environment.define(name, function)
    return environment


def execute(stmt, environment):
    """Run a statement."""
    if isinstance(stmt, Print):
        print(stringify(evaluate(stmt.expression, environment)))
    elif isinstance(stmt, Expression):
        evaluate(stmt.expression, environment)
    elif isinstance(stmt, Var):
        value = None
        if stmt.initializer is not None:
            value = evaluate(stmt.initializer, environment)
        environment.define(stmt.name.lexeme, value)
    elif isinstance(stmt, Block):
        scope = Environment(environment)
        for statement in stmt.statements:
            execute(statement, scope)
    elif isinstance(stmt, If):
        if is_truthy(evaluate(stmt.condition, environment)):
            execute(stmt.then_branch, environment)
        elif stmt.else_branch is not None:
            execute(stmt.else_branch, environment)
    elif isinstance(stmt, While):
        while is_truthy(evaluate(stmt.condition, environment)):
            execute(stmt.body, environment)
    elif isinstance(stmt, Function):
        environment.define(stmt.name.lexeme, LoxFunction(stmt, environment))
    elif isinstance(stmt, Class):
        superclass = None
        method_scope = environment
        if stmt.superclass is not None:
            superclass = evaluate(stmt.superclass, environment)
            if not isinstance(superclass, LoxClass):
                raise LoxRuntimeError(
                    stmt.superclass.name, "Superclass must be a class."
                )
            method_scope = Environment(environment)
            method_scope.define("super", superclass)
        methods = {
            method.name.lexeme: LoxFunction(
                method, method_scope, is_initializer=method.name.lexeme == "init"
            )
            for method in stmt.methods
        }
        lox_class = LoxClass(stmt.name.lexeme, superclass, methods)
        environment.define(stmt.name.lexeme, lox_class)
    elif isinstance(stmt, Return):
        value = None
        if stmt.value is not None:
            value = evaluate(stmt.value, environment)
        raise ReturnSignal(value)
    else:
        raise TypeError(f"Unknown statement: {stmt!r}")


def evaluate(expr, environment):
    """Return the value of a syntax tree."""
    if isinstance(expr, Literal):
        return expr.value
    if isinstance(expr, Grouping):
        return evaluate(expr.expression, environment)
    if isinstance(expr, Unary):
        right = evaluate(expr.right, environment)
        if expr.operator.type == "MINUS":
            if not is_number(right):
                raise LoxRuntimeError(expr.operator, "Operand must be a number.")
            return -right
        return not is_truthy(right)
    if isinstance(expr, Variable):
        return environment.get(expr.name, expr.depth)
    if isinstance(expr, This):
        return environment.get(expr.keyword, expr.depth)
    if isinstance(expr, Super):
        return evaluate_super(expr, environment)
    if isinstance(expr, Assign):
        value = evaluate(expr.value, environment)
        environment.assign(expr.name, expr.depth, value)
        return value
    if isinstance(expr, Logical):
        left = evaluate(expr.left, environment)
        # Skip the right side when the left side already decides the result.
        if is_truthy(left) == (expr.operator.type == "OR"):
            return left
        return evaluate(expr.right, environment)
    if isinstance(expr, Call):
        return evaluate_call(expr, environment)
    if isinstance(expr, Get):
        target = evaluate(expr.object, environment)
        if not isinstance(target, LoxInstance):
            raise LoxRuntimeError(expr.name, "Only instances have properties.")
        return target.get(expr.name)
    if isinstance(expr, Set):
        target = evaluate(expr.object, environment)
        if not isinstance(target, LoxInstance):
            raise LoxRuntimeError(expr.name, "Only instances have fields.")
        value = evaluate(expr.value, environment)
        target.set(expr.name, value)
        return value
    if isinstance(expr, Binary):
        return evaluate_binary(expr, environment)

    raise TypeError(f"Unknown expression: {expr!r}")


def evaluate_super(expr, environment):
    superclass = environment.get(expr.keyword, expr.depth)
    # LoxFunction.bind puts "this" in the scope just inside the one with "super".
    instance = environment.ancestor(expr.depth - 1).values["this"]

    method = superclass.find_method(expr.method.lexeme)
    if method is None:
        raise LoxRuntimeError(
            expr.method, f"Undefined property '{expr.method.lexeme}'."
        )
    return method.bind(instance)


def evaluate_call(expr, environment):
    callee = evaluate(expr.callee, environment)
    arguments = [evaluate(argument, environment) for argument in expr.arguments]

    if not isinstance(callee, (LoxClass, LoxFunction, NativeFunction)):
        raise LoxRuntimeError(expr.paren, "Can only call functions and classes.")
    if len(arguments) != callee.arity:
        raise LoxRuntimeError(
            expr.paren,
            f"Expected {callee.arity} arguments but got {len(arguments)}.",
        )
    return callee.call(arguments)


def evaluate_binary(expr, environment):
    left = evaluate(expr.left, environment)
    right = evaluate(expr.right, environment)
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
    return str(value)
