from __future__ import annotations

from dataclasses import dataclass
from typing import Union

from app.expr import Expr, Variable
from app.scanner import Token


@dataclass
class Expression:
    expression: Expr


@dataclass
class Print:
    expression: Expr


@dataclass
class Var:
    name: Token
    initializer: Expr | None


@dataclass
class Block:
    statements: list[Stmt]


@dataclass
class If:
    condition: Expr
    then_branch: Stmt
    else_branch: Stmt | None


@dataclass
class While:
    condition: Expr
    body: Stmt


@dataclass
class Function:
    name: Token
    parameters: list[Token]
    body: list[Stmt]


@dataclass
class Return:
    keyword: Token
    value: Expr | None


@dataclass
class Class:
    name: Token
    superclass: Variable | None
    methods: list[Function]


Stmt = Union[Expression, Print, Var, Block, If, While, Function, Return, Class]
