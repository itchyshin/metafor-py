# Minimal JSON writer so the scripts need nothing beyond the package itself.
jval(x::AbstractString) = "\"" * x * "\""
jval(x::Integer) = string(x)
jval(x::Real) = isfinite(x) ? repr(Float64(x)) : "null"
jval(x::AbstractVector) = "[" * join((jval(v) for v in x), ",") * "]"
jval(x::AbstractMatrix) = "[" * join((jval(collect(x[i, :])) for i in 1:size(x, 1)), ",") * "]"
jval(x::AbstractDict) = "{" * join((jval(string(k)) * ":" * jval(v) for (k, v) in x), ",") * "}"
write_json(path, x) = open(io -> write(io, jval(x), "\n"), path, "w")
