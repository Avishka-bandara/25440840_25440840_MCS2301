# Type error: function requires an integer argument
# expect ast: (fun identity n n (call identity true))
# expect check: TYPE ERROR
let fun identity(n) = n in identity(true)
