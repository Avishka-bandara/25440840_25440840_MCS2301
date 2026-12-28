# Variant test: unary minus binds less tightly than ^, and % shares */ precedence
# expect ast: (+ (neg (^ 2 2)) (% 7 3))
# expect check: OK
-2 ^ 2 + 7 % 3
