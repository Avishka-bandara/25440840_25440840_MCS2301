# Original scoping test 1: function uses rate from its definition/call environment
# expect ast: (let rate 4 (fun calculate x (* rate x) (let rate 10 (call calculate 3))))
# expect check: OK
# expect static: 12
# expect dynamic: 30
let rate = 4 in
let fun calculate(x) = rate * x in
let rate = 10 in
calculate(3)
