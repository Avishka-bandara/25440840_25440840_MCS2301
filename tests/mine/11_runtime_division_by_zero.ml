# Runtime error: division by zero
# expect ast: (/ 10 0)
# expect check: OK
# expect static: RUNTIME ERROR: division by zero
# expect dynamic: RUNTIME ERROR: division by zero
10 / 0
