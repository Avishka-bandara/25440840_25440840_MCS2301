"""Type checker for MiniLang (Task 3) - TO BE WRITTEN.

Follow your attribute grammar: the environment `env` is the inherited
attribute (variable name -> type) and the returned type is the synthesised
attribute. Raise TypeCheckError(message) for type errors.
"""
from .ast_nodes import (Node,Num, Bool, Var, BinOp,Not, Let, If, FunDef,Call, Neg)
from .errors import TypeCheckError  # noqa: F401  (you will need it)

INT, BOOL, FUN = "int", "bool", "int -> int"

_INT_BINARY_OPERATORS = {"+", "-", "*", "/", "^", "%"}
_INT_COMPARISON_OPERATORS = {"<", "=="}
_BOOL_BINARY_OPERATORS = {"and", "or"}

def _require_type(actual: str, expected: str, context: str) -> None:
    if actual != expected:
        raise TypeCheckError(
            f"{context} requires {expected}, but received {actual}"
        )


def type_of(node: Node, env: dict[str, str]) -> str:
    
    if isinstance(node, Num):
        return INT
    
    if isinstance(node, Bool):
        return BOOL
    
    if isinstance(node, Var):
        if node.name not in env:
            raise TypeCheckError(f"Uncleared variable '{node.name}'")
        return env[node.name]

    if isinstance(node, Not):
        operand_type = type_of(node.expr, env)
        _require_type(operand_type, BOOL, "operator 'not'")
        return BOOL

    if isinstance(node, Neg):
        operand_type = type_of(node.expr, env)
        _require_type(operand_type, INT, "unary minus")
        return INT

    if isinstance(node, BinOp):
        left_type = type_of(node.left, env)
        right_type = type_of(node.right, env)
        op = node.op

        if op in _INT_BINARY_OPERATORS:
            _require_type(left_type, INT, f"left operand of '{op}'")
            _require_type(right_type, INT, f"right operand of '{op}'") 
            return INT
        
        if op in _INT_COMPARISON_OPERATORS:
            _require_type(left_type, INT, f"left operand of '{op}'")
            _require_type(right_type, INT, f"right operand of '{op}'")
            return BOOL
        
        if op in _BOOL_BINARY_OPERATORS:
            _require_type(left_type, BOOL, f"left operand of '{op}'")
            _require_type(right_type, BOOL, f"right operand of '{op}'")
            return BOOL

        raise TypeCheckError(f"unsupported binary operator '{op}'")

    if isinstance(node, Let):
            value_type = type_of(node.value, env)
            body_env = env.copy()
            body_env[node.name] = value_type
            return type_of(node.body, body_env)

    if isinstance(node, If):
        condition_type = type_of(node.cond, env)
        _require_type(condition_type, BOOL, "if condition")

        then_type = type_of(node.then_branch, env)
        else_type = type_of(node.else_branch, env)
        if then_type != else_type:
            raise TypeCheckError(
                "if branches must have the same type, "
                f"but then branch is {then_type} and else branch is {else_type}"
            )
        return then_type

    if isinstance(node, FunDef):
        function_body_env = env.copy()
        function_body_env[node.param] = INT
        function_body_type = type_of(node.body, function_body_env)
        _require_type(
            function_body_type,
            INT,
            f"body of function '{node.name}'",
        )

        rest_env = env.copy()
        rest_env[node.name] = FUN
        return type_of(node.rest, rest_env)

    if isinstance(node, Call):
        if node.name not in env:
            raise TypeCheckError(f"undeclared function '{node.name}'")
        function_type = env[node.name]
        if function_type != FUN:
            raise TypeCheckError(
                f"'{node.name}' is not a function (found type {function_type})"
            )

        argument_type = type_of(node.arg, env)
        _require_type(argument_type, INT, f"argument to function '{node.name}'")
        return INT

    raise TypeCheckError(
        f"unsupported expression node '{type(node).__name__}'"
    )

def check(node: Node) -> str:
    return type_of(node, {})
