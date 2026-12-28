# Runtime error: modulo by zero
# expect ast: (% 9 0)
# expect check: OK
# expect static: RUNTIME ERROR: modulo by zero
# expect dynamic: RUNTIME ERROR: modulo by zero
9 % 0
