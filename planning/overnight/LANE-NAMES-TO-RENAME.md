# Lane-prefixed names visible to Python users (owner decision: rename or keep)

Nothing below was renamed. Only comments and docstrings were reworded in src/metafor/.

## Modules (36 files, all importable as metafor.<name>)
- w2: w2_confint_ls, w2_formula, w2_print, w2_util
- w3: w3_addpoly, w3_baujat, w3_common, w3_cumul, w3_forest, w3_funnel, w3_gosh, w3_infl, w3_labbe, w3_llplot, w3_plot_rma, w3_profile, w3_qqnorm, w3_radial, w3_regplot, w3_render, w3_rfun, w3_trace
- w4: w4_bias, w4_influence, w4_permutest_ls, w4_profile, w4_profile_ls, w4_profile_sel, w4_robust, w4_rrng, w4_selmodel
- w5: w5_matreg
- w6: w6_data, w6_glmm_cm, w6_glmm_methods, w6_util

## Where each is visible to a user
- help(metafor.gosh), help(metafor.radial), help(metafor.labbe), help(metafor.baujat), help(metafor.llplot), help(metafor.qqnorm), help(metafor.regplot), help(metafor.addpoly), help(metafor.plot_rma), help(metafor.plot_infl), help(metafor.plot_cumul), help(metafor.plot_profile) and the other public functions re-exported in src/metafor/__init__.py (lines 74 onward): the header shows "Help on function ... in module metafor.w3_gosh" and fn.__module__ is the lane-prefixed name.
- Tracebacks and warnings: file paths such as .../metafor/w4_bias.py appear in every error raised from those modules.
- repr of result objects and classes (for example <class 'metafor.w4_selmodel...'>, <class 'metafor.w6_glmm_methods...'>).
- Direct imports that users may copy from the docs: metafor.w4_influence (documented in __init__.py comment as the source of the influence family), metafor.w3_gosh.gosh, metafor.w3_gosh.plot_gosh, metafor.w4_profile.profile, metafor.w5_matreg, metafor.w6_util (getmfopt, setmfopt, reporter), metafor.w4_robust.
- The built Python site (docs-port/gen.py, docs-port/extra_pages.py) mentions these module names in "module" lines of reference pages and in code examples.
- Docstring cross references that name modules: tr_print_permutest_gosh_profile_selmodel.py (w3_gosh.gosh, w4_profile.profile), tr_list_rma_vcovmat.py (w2_print.render_confint), robust.py (w4_robust.py), w4_selmodel.py (_selmodel.py), rma_uni.py/_optim.py.

## Other lane-flavoured names (visible)
- Exception class NotImplementedInPort (exported; shown in tracebacks and by help()). Contains the word "Port". Not renamed because it is an identifier tested in tests/port/ and matched by name.
- Private but visible in tracebacks: _w2um and use_w2 in __init__.py (the weights() router), _w4_weights.
- Test directory tests/port/ and docs-port/ (names only in the repository, not in the installed package).
- Provenance files named in docstrings and comments (PROVENANCE-W1-escalc.md, PROVENANCE-W3-A.md, PROVENANCE-W4-*.md, PROVENANCE-W5-mv.md, PROVENANCE-W6-python.md and similar): these are real file names, so the lane label remains in a few docstrings (escalc.py, reshape.py, escalc_methods.py, _mv_optim.py, w3_gosh.py, w3_cumul.py, w3_llplot.py, w4_robust.py, w4_bias.py, w4_selmodel.py, w6_glmm_cm.py, rma_glmm.py, _rhelp.py). Renaming the files would need those references updated together.

## Still contains the word "port" at runtime (not comments or docstrings)
About 85 lines of exception and warning message strings still say "is not ported" or "is ported for" (for example rma_mv.py:300, _selmodel.py:808, w3_forest.py:120, rma_uni.py:780 warning, vcalc.py:94 "in this port"). These are runtime text, not help() text. They were left alone because tests/crosslang/errors_cases.R and errors_r_oracle.json match error messages with the regular expression "not ported|is ported for"; changing the messages needs the same change in those keys (for example to "not implemented|is implemented for"). Say if you want that done as one coordinated edit.

# Julia (Metafor.jl-m2)

Prose clean-up done in src (comments and docstrings only): "port" and "ported" now read "translation", "translated" or "this version"; "Wave W3 (plots)", "slice W1", "W4:" and similar labels were removed or reworded. No identifier, file or include path was changed. The path component `port/` (src/port, test/port) and the class name `NotImplementedInPort` are real names and remain.

## Lane-prefixed names that are real identifiers or files (renaming needs a coordinated edit)
- Source files in src/port: w2_print.jl, w3_baujat.jl, w3_forest_default.jl, w3_forest_trace.jl, w3_funnel_c.jl, w3_funnel_trace.jl, w3_labbe.jl, w3_llplot.jl, w3_plot_rma.jl, w3_qqnorm.jl, w3_radial.jl, w3_regplot.jl, w3_render.jl, w3_rutil.jl, w3_trace.jl, w4_bias.jl, w4_influence.jl, w4_permutest_ls.jl, w4_profile.jl, w4_profile_ls.jl, w4_profile_sel.jl, w4_robust.jl, w4_rrng.jl, w5_matreg.jl, w6_cmel.jl, w6_datasets.jl, w6_methods.jl, w6_util.jl. Their names appear in comments and in the include list of src/Metafor.jl.
- Module names: W4Influence, W4Mv, W4Mh, W4Robust, W4Profile, W4ProfileLs, W4ProfileSel, W4PermutestLs, W4RRNG.
- Function names that can be seen by users (not exported, reached as Metafor.w3_gosh and so on, and shown in docstrings): w3_gosh, w3_cumul, w3_density, w3_fmtx, w3_hist. Many internal helpers use the prefixes _w3_, _w4_, _w6_ (for example _w3_seq, _w4_uniroot, _w6_getpm). The Julia gosh figure script no longer calls w3_gosh; it uses the public gosh().
- Repository-root files: PROVENANCE-W1-*.md to PROVENANCE-W6-julia.md and W1-EXPORTS-*.txt to W6-EXPORTS-julia.txt (named in several comments).
- Local variables W1 to W4 in src/port/w4_bias.jl (lines 1065 to 1081) are sums of weights, not lane names, and were left alone.
- Stray backup files src/port/conv.jl-E and src/port/fmt.jl-E (left by an earlier sed run) still contain the old wording; they are not part of the package and could be deleted.

## Runtime text still saying "ported"
Error and warning messages (throw, @warn) were left unchanged, because test/crosslang/errors_r_oracle.jl matches them with the key regular expression "not ported|is ported for|...". Change both together if wanted.
