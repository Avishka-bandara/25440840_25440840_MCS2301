# Original scoping test 2: a function uses two captured variables
# expect ast: (let fee 2 (let base 100 (fun total quantity (+ base (* fee quantity)) (let fee 5 (let base 20 (call total 3))))))
# expect check: OK
# expect static: 106
# expect dynamic: 35
let fee = 2 in
let base = 100 in
let fun total(quantity) = base + fee * quantity in
let fee = 5 in
let base = 20 in
total(3)
