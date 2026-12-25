from app.errors import LoxRuntimeError


class Environment:
    """The variables that are currently defined, and their values."""

    def __init__(self):
        self.values = {}

    def define(self, name, value):
        self.values[name.lexeme] = value

    def get(self, name):
        if name.lexeme not in self.values:
            raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")
        return self.values[name.lexeme]
