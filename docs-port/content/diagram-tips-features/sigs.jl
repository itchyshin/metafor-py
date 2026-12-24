# Julia signatures: positional names and explicit keyword names per exported function (union over methods)
using Metafor
funcs = split(read(joinpath(get(ENV, "METAFOR_WORK", joinpath(homedir(), "metafor-work")), "content-shared", "diagram-tips-features", "_funcs.txt"), String))
open(joinpath(get(ENV, "METAFOR_WORK", joinpath(homedir(), "metafor-work")), "content-shared", "diagram-tips-features", "sigs-julia.tsv"), "w") do io
    for n in funcs
        k = Symbol(replace(n, "." => "_"))
        isdefined(Metafor, k) || continue
        f = getfield(Metafor, k)
        f isa Function || continue
        pos = Set{String}(); kw = Set{String}(); passthru = false
        for m in methods(f)
            m.module === Metafor || continue
            for a in Base.method_argnames(m)[2:end]; push!(pos, string(a)); end
            for a in Base.kwarg_decl(m); s = string(a); (endswith(s, "...") ? (passthru = true) : push!(kw, s)); end
        end
        println(io, n, "\t", join(sort(collect(pos)), ","), "\t", join(sort(collect(kw)), ","), "\t", passthru)
    end
end
