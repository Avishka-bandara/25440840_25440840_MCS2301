"""Interpreter for MiniLang (Task 4) - TO BE WRITTEN.

scope is 'static' or 'dynamic'. Raise RuntimeErrorML(message) for run-time
errors such as division by zero.

Integer division rounds toward zero, so (0 - 7) / 2 is -3. Python's // rounds
down (-7 // 2 is -4), so do not use it directly for negative operands.
A negative exponent in ^ is a run-time error.
"""
from .ast_nodes import (Node, Num, Bool, Var, BinOp, Not, Let, If, FunDef, Call, Neg,)
from .errors import RuntimeErrorML  # noqa: F401  (you will need it)

from dataclasses import dataclass
from typing import Optional

@dataclass(frozen= True)
class _Function:
    parameter: str
    body: Node
    defining_env: Optional[dict] 

def _truncating_division(left: int, right: int) -> int:
    if right == 0:
        raise RuntimeErrorML("division by zero")
    quotient = abs(left) // abs(right)
    if (left < 0) != (right < 0):
        return -quotient
    return quotient

def _remainder_toward_zero(left: int, right: int) -> int:
    if right == 0:
        raise RuntimeErrorML("modulo by zero")
    return left - _truncating_division(left, right) * right

def evaluate(node: Node, env: dict, scope: str):
    if scope not in ("static", "dynamic"):
        raise RuntimeErrorML("scope must be 'static' or 'dynamic'")

    # Literals.
    if isinstance(node, Num):
        return node.value
    if isinstance(node, Bool):
        return node.value

    # Variable lookup.
    if isinstance(node, Var):
        if node.name not in env:
            raise RuntimeErrorML(f"undeclared variable '{node.name}'")
        return env[node.name]

    # Unary operators.
    if isinstance(node, Not):
        value = evaluate(node.expr, env, scope)
        if not isinstance(value, bool):
            raise RuntimeErrorML("operator 'not' requires a Boolean operand")
        return not value

    if isinstance(node, Neg):
        value = evaluate(node.expr, env, scope)
        if isinstance(value, bool) or not isinstance(value, int):
            raise RuntimeErrorML("unary minus requires an integer operand")
        return -value

    # Binary operators. MiniLang evaluates both operands from left to right.
    if isinstance(node, BinOp):
        left = evaluate(node.left, env, scope)
        right = evaluate(node.right, env, scope)
        op = node.op

        if op in ("+", "-", "*", "/", "%", "^"):
            if (isinstance(left, bool) or not isinstance(left, int)
                    or isinstance(right, bool) or not isinstance(right, int)):
                    raise RuntimeErrorML(f"operator '{op}' requires integer operands")
            if op == "+":
                return left + right
            if op == "-":
                return left - right
            if op == "*":
                return left * right
            if op == "/":
                return _truncating_division(left, right)
            if op == "%":
                return _remainder_toward_zero(left, right)
            if op == "^":
                if right < 0:
                    raise RuntimeErrorML("negative exponent")
                return left ** right

        if op in ("<", "=="):
            if (isinstance(left, bool) or not isinstance(left, int)
                    or isinstance(right, bool) or not isinstance(right, int)):
                raise RuntimeErrorML(f"operator '{op}' requires integer operands")
            if op == "<":
                return left < right

            if op == "==":
                return left == right
            
        if op in ("and", "or"):
            if not isinstance(left, bool) or not isinstance(right, bool):
                raise RuntimeErrorML(f"operator '{op}' requires Boolean operands")
            return left and right if op == "and" else left or right

        raise RuntimeErrorML(f"unsupported binary operator '{op}'")

    if isinstance(node, Let):
        value = evaluate(node.value, env, scope)
        body_env = env.copy()
        body_env[node.name] = value
        return evaluate(node.body, body_env, scope)

    if isinstance(node, If):
        condition = evaluate(node.cond, env, scope)
        if not isinstance(condition, bool):
            raise RuntimeErrorML("if condition must be Boolean")
        if condition:
            return evaluate(node.then_branch, env, scope)
        return evaluate(node.else_branch, env, scope)

    if isinstance(node, FunDef):
        defining_env = env.copy() if scope == "static" else None
        function_value = _Function(
            parameter=node.param,
            body=node.body,
            defining_env=defining_env,
        )
        rest_env = env.copy()
        rest_env[node.name] = function_value
        return evaluate(node.rest, rest_env, scope)

    if isinstance(node, Call):
        if node.name not in env:
            raise RuntimeErrorML(f"undeclared function '{node.name}'")

        function_value = env[node.name]
        if not isinstance(function_value, _Function):
            raise RuntimeErrorML(f"'{node.name}' is not a function")

        argument_value = evaluate(node.arg, env, scope)
        if isinstance(argument_value, bool) or not isinstance(argument_value, int):
            raise RuntimeErrorML(
                f"argument to function '{node.name}' must be an integer"
            )
        if scope == "static":
            # Lexical/defining environment captured when the function was made.
            if function_value.defining_env is None:
                raise RuntimeErrorML("invalid static function closure")
            call_env = function_value.defining_env.copy()
        else:
            # Dynamic environment: bindings visible at the call site.
            call_env = env.copy()

        call_env[function_value.parameter] = argument_value
        return evaluate(function_value.body, call_env, scope)

    raise RuntimeErrorML(
        f"unsupported expression node '{type(node).__name__}'"
    )


def format_value(value) -> str:
    """Print values as required: 7, true or false."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
