"""Recursive-descent parser for MiniLang (Task 2) - TO BE WRITTEN.

The helper methods below handle the token stream and produce parse errors
in the required format. Write one parse_... method per nonterminal of your
grammar (grammar.ebnf), and rewrite left-recursive rules as loops
(left-associative) or right recursion (right-associative).
"""
from .ast_nodes import (Node, FunDef, Let, If, BinOp, Not, Neg, Num, Bool, Var, Call)
from .errors import ParseError
from .lexer import Token, tokenize


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ---- helpers ----

    def peek(self) -> Token:
        return self.tokens[self.pos]
    
    def peeek_next(self) -> Token:
        """Return the token after the current token (EOF-safe)."""
        next_pos =min(self.pos + 1, len(self.tokens)-1)
        return self.tokens[next_pos]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def check(self, kind: str, value: str | None = None) -> bool:
        tok = self.peek()
        return tok.kind == kind and (value is None or tok.value == value)

    def match(self, kind: str, value: str | None = None) -> bool:
        """Consume the next token if it matches; return whether it did."""
        if self.check(kind, value):
            self.advance()
            return True
        return False

    def expect(self, kind: str, value: str | None = None) -> Token:
        """Consume the next token, or raise a parse error at its position."""
        if self.check(kind, value):
            return self.advance()
        tok = self.peek()
        wanted = value if value is not None else kind.lower()
        raise ParseError(tok.line, tok.col, wanted)

    # ---- grammar ----

    def parse_program(self) -> Node:
        node = self.parse_expr()
        self.expect("EOF")          
        return node

    def parse_expr(self) -> Node:
        if self.check("KEYWORD","let"):
            return self.parse_let()
        if self.check("KEYWORD","if"):
            return self.parse_if()
        return self.parse_or()

    def parse_let(self) -> Node:
        self.expect("KEYWORD","let")

        if self.match("KEYWORD","fun"):
            name =self.expect("IDENT").value
            self.expect("OP","(")
            param = self.expect("IDENT").value
            self.expect("OP",")")
            self.expect("OP","=")
            function_body = self.parse_expr()
            self.expect("KEYWORD","in")
            rest = self.parse_expr()
            return FunDef(name,param,function_body,rest)
        
        name = self.expect("IDENT").value
        self.expect("OP","=")
        value = self.parse_expr()
        self.expect("KEYWORD","in")
        body = self.parse_expr()
        return Let(name,value,body)

    def parse_if(self) -> Node:
            self.expect("KEYWORD", "if")
            condition = self.parse_expr()
            self.expect("KEYWORD", "then")
            then_branch = self.parse_expr()
            self.expect("KEYWORD", "else")
            else_branch = self.parse_expr()
            return If(condition, then_branch, else_branch)


#*boolean operators

    def parse_or(self) -> Node:
        expression = self.parse_and()
        while self.match("KEYWORD", "or"):
            right = self.parse_and()
            expression = BinOp("or", expression, right)
        return expression
    
    def parse_and(self) -> Node:
                expression = self.parse_not()
                while self.match("KEYWORD", "and"):
                    right = self.parse_not()
                    expression = BinOp("and", expression, right)
                return expression

    def parse_not(self) -> Node:
               
                if self.match("KEYWORD", "not"):
                    return Not(self.parse_not())
                return self.parse_comparison()

#* comparison / arithmetic operators 
 
    def parse_comparison(self) -> Node:
           left = self.parse_additive()
           if self.check("OP", "<") or self.check("OP", "=="):
               operator = self.advance().value
               right = self.parse_additive()
               # Comparisons are non-associative: a < b < c needs parentheses.
               if self.check("OP", "<") or self.check("OP", "=="):
                   tok = self.peek()
                   raise ParseError(
                       tok.line,
                       tok.col,
                       "end of comparison (comparisons are non-associative)",
                   )
               return BinOp(operator, left, right)
           return left 
    
    def parse_additive(self) -> Node:
            expression = self.parse.multiplicative()
            while self.check("OP", "+") or self.check("OP", "-"):
                operator = self.advance().value
                right = self.parse_multiplicative()
                expression = BinOp(operator, expression, right)
            return expression

    def parse_multiplicative(self) -> Node:
            expression = self.parse_unary()
            while (self.check("OP", "*") or self.check("OP", "/") or self.check("OP", "%")):
                operator = self.advance().value
                right = self.parse_unary()
                expression = BinOp(operator, expression, right)
            return expression
    
    def parse_unary(self) -> Node:
            if self.match("OP", "-"):
                return Neg(self.parse_unary())
            return self.parse_power()

    def parse_power(self) -> Node:
            left = self.parse_primary()
            if self.match("OP", "^"):
                right = self.parse_unary()
                return BinOp("^", left, right)
            return left 

#*primary expressions
    
    def parse_primary(self) -> Node:
            if self.check("INT"):
                return Num(int(self.advance().value))
    
            if self.match("KEYWORD", "true"):
                return Bool(True)
            if self.match("KEYWORD", "false"):
                return Bool(False)
    
            if self.check("IDENT"):
                name = self.advance().value
                if self.match("OP", "("):
                    argument = self.parse_expr()
                    self.expect("OP", ")")
                    return Call(name, argument)
                return Var(name)
    
            if self.match("OP", "("):
                expression = self.parse_expr()
                self.expect("OP", ")")
                return expression
    
            tok = self.peek()
            raise ParseError(
                tok.line,
                tok.col,
                "integer, boolean, identifier, or '('",
            )

def parse(source: str) -> Node:
    return Parser(tokenize(source)).parse_program()
