# MiniLang remainder has the sign of the dividend
# expect ast: (% (- 0 7) 2)
# expect check: OK
# expect static: -1
# expect dynamic: -1
(0 - 7) % 2
