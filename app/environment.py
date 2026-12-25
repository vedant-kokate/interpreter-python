from app.errors import LoxRuntimeError


class Environment:
    """The variables that are currently defined, and their values."""

    def __init__(self):
        self.values = {}

    def define(self, name, value):
        self.values[name.lexeme] = value

    def get(self, name):
        self.check_defined(name)
        return self.values[name.lexeme]

    def assign(self, name, value):
        self.check_defined(name)
        self.values[name.lexeme] = value

    def check_defined(self, name):
        if name.lexeme not in self.values:
            raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")
