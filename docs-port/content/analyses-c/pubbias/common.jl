# Shared set-up for the Julia scripts: write results as JSON.
using Metafor

_num(x) = x === nothing || x === missing ? NaN : Float64(x)

function grab(r)
    # the numbers every page compares, taken from a fitted rma.uni model
    Dict("b" => collect(r.beta), "se" => collect(r.se), "stat" => collect(r.zval),
         "pval" => collect(r.pval), "ci_lb" => collect(r.ci_lb), "ci_ub" => collect(r.ci_ub),
         "tau2" => _num(r.tau2), "se_tau2" => _num(r.se_tau2), "I2" => _num(r.I2),
         "H2" => _num(r.H2), "QE" => _num(r.QE), "QEp" => _num(r.QEp),
         "QM" => _num(r.QM), "QMp" => _num(r.QMp), "R2" => _num(r.R2), "k" => _num(r.k))
end

_js(x::AbstractString) = "\"" * x * "\""
_js(x::Real) = (isnan(x) || isinf(x)) ? "null" : repr(Float64(x))
_js(::Nothing) = "null"
_js(x::AbstractVector) = "[" * join((_js(v) for v in x), ", ") * "]"
_js(x::AbstractDict) = "{" * join((_js(string(k)) * ": " * _js(x[k]) for k in sort(collect(keys(x)))), ", ") * "}"

save_json(obj, path) = open(io -> write(io, _js(obj), "\n"), path, "w")
