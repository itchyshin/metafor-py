"""Addresses of R's own pages that the Python site links to (one place; every address is fetched and its text checked by
verify_r_links.py: the metafor project wiki answers 200 for pages that do not exist, so the body is read as well)."""
MP = "https://www.metafor-project.org/doku.php/"
REF = "https://wviechtb.github.io/metafor/reference/"
META = "https://wviechtb.github.io/metadat/reference/"
NEWS = "https://wviechtb.github.io/metafor/news/index.html"

# analysis page -> (wiki page id, how close). exact: the same analysis; data: the same data set; related: a neighbouring page
ANALYSIS_DOKU = {
    **{s: (f"analyses:{s}", "exact") for s in (
        "berkey1995", "crede2010", "dersimonian2007", "gleser2009", "henmi2010", "konstantopoulos2011", "miller1978", "morris2008",
        "normand1999", "raudenbush1985", "raudenbush2009", "rothman2008", "stijnen2010", "vanhouwelingen1993", "vanhouwelingen2002",
        "viechtbauer2005", "viechtbauer2007a", "viechtbauer2007b", "yusuf1985")},
    "multilevel": ("analyses:konstantopoulos2011", "data"), "multivariate": ("analyses:berkey1998", "data"),
    "p2-ee-vs-re-smd": ("analyses:normand1999", "data"),
    "p1-bcg-metaregression": ("analyses:berkey1995", "related"), "p3-tau2-estimators": ("analyses:viechtbauer2005", "related"),
    "proportions-glmm": ("analyses:stijnen2010", "related"), "binary": ("analyses:rothman2008", "related"),
    "cumulative-lau1992": ("plots:cumulative_forest_plot", "related"), "influence": ("plots:plot_of_influence_diagnostics", "related"),
    "pubbias": ("plots:funnel_plot_variations", "related"), "rare-events-nissen2007": ("tips:comp_mh_different_software", "related"),
    "heterogeneity": ("tips:i2_multilevel_multivariate", "related"),
}
# analysis page with no wiki page of its own -> R function help pages that the analysis uses
ANALYSIS_FUNCS = {
    "cluster-robust": ["robust"], "funnel-asymmetry-magnesium": ["regtest", "trimfill"], "ishak2007": ["rma.mv"], "kalaian1996": ["rma.mv"],
    "location-scale": ["rma.uni"], "matreg-craft2003": ["matreg"], "multilevel-vcalc": ["vcalc", "rma.mv"], "network-hasselblad1998": ["rma.mv"],
    "network-senn2013": ["rma.mv"], "p4-knha-prediction": ["rma.uni", "predict.rma"], "phylogenetic-lim2014": ["rma.mv"],
    "selection-models": ["selmodel"], "spatial-maire2019": ["rma.mv"], "lipsey2001": ["rma.uni"], "cumulative-lau1992": ["cumul"],
}
# note page -> wiki tips page
NOTE_DOKU = {n: f"tips:{t}" for n, t in {
    "assembling-data-or": "assembling_data_or", "assembling-data-smd": "assembling_data_smd", "bootstrapping-with-ma": "bootstrapping_with_ma",
    "ci-for-r2": "ci_for_r2", "clogit-paired-binary-data": "clogit_paired_binary_data", "comp-mh-different-software": "comp_mh_different_software",
    "comp-two-independent-estimates": "comp_two_independent_estimates", "computing-adjusted-effects": "computing_adjusted_effects",
    "convergence-problems-rma": "convergence_problems_rma", "convergence-problems-rma-mv": "convergence_problems_rma_mv",
    "diff-omnibus-vs-individual-tests": "diff_omnibus_vs_individual_tests", "different-tau2-across-subgroups": "different_tau2_across_subgroups",
    "hunter-schmidt-method": "hunter_schmidt_method", "i2-multilevel-multivariate": "i2_multilevel_multivariate",
    "increasing-tau2-when-adding-moderators": "increasing_tau2_when_adding_moderators", "input-to-rma-function": "input_to_rma_function",
    "meta-regression-with-log-rr": "meta_regression_with_log_rr", "model-selection-with-glmulti": "model_selection_with_glmulti",
    "model-selection-with-glmulti-and-mumin": "model_selection_with_glmulti_and_mumin", "models-with-or-without-intercept": "models_with_or_without_intercept",
    "multiple-factors-interactions": "multiple_factors_interactions", "multiple-imputation-with-mice-and-metafor": "multiple_imputation_with_mice_and_metafor",
    "non-linear-meta-regression": "non_linear_meta_regression", "random-effects-mh-method": "random_effects_mh_method",
    "regression-with-rma": "regression_with_rma", "rma-vs-lm-lme-lmer": "rma_vs_lm_lme_lmer", "speeding-up-model-fitting": "speeding_up_model_fitting",
    "testing-factors-lincoms": "testing_factors_lincoms", "two-stage-analysis": "two_stage_analysis",
    "weights-in-rma-mv-models": "weights_in_rma.mv_models"}.items()}
# note page with no wiki page -> R function help pages
NOTE_FUNCS = {"blup-ranef-multilevel": ["blup", "ranef"], "deltamethod": ["deltamethod"], "effect-size-conversion": ["conv.2x2"],
              "rma-uni-vs-rma-mv": ["rma.uni", "rma.mv"]}
# plots page -> wiki plots/tips page
PLOT_DOKU = {
    "forest": "plots:forest_plot", "funnel": "plots:funnel_plot_variations", "radial": "plots:radial_plot", "baujat": "plots:baujat_plot",
    "qqnorm": "plots:normal_qq_plots", "regplot": "plots:meta_analytic_scatterplot", "cumul": "plots:cumulative_forest_plot",
    "influence": "plots:plot_of_influence_diagnostics", "forest-subgroups": "plots:forest_plot_with_subgroups", "forest-multici": "plots:forest_plot_with_multiple_cis",
    "forest-textpos": "plots:forest_plot_with_textpos", "forest-superscript": "plots:forest_plot_with_superscripts",
    "forest-grouped": "plots:forest_plot_with_grouped_estimates", "aggregated": "tips:forest_plot_with_aggregated_values", "exact-ci": "tips:forest_plot_with_exact_cis",
    "forest-plot-bmj": "plots:forest_plot_bmj", "forest-plot-orchard-style": "plots:forest_plot_orchard_style", "orchard": "plots:forest_plot_orchard_style",
    "forest-plot-revman": "plots:forest_plot_revman", "funnel-plot-with-limit-estimate": "plots:funnel_plot_with_limit_estimate",
    "contour-enhanced-funnel-plot-2": "plots:contour_enhanced_funnel_plot_2", "gosh-plot": "plots:gosh_plot", "labbe-plot": "plots:labbe_plot", "gosh": "plots:gosh_plot", "labbe": "plots:labbe_plot",
    "caterpillar": "plots:caterpillar_plot"}


def wiki(pid: str) -> str:
    return MP + pid


def all_urls() -> list[str]:
    out = {wiki(p) for p, _ in ANALYSIS_DOKU.values()} | {wiki(p) for p in NOTE_DOKU.values()} | {wiki(p) for p in PLOT_DOKU.values()}
    fns = {f for v in ANALYSIS_FUNCS.values() for f in v} | {f for v in NOTE_FUNCS.values() for f in v}
    out |= {REF + f + ".html" for f in fns}
    out.add(NEWS)
    return sorted(out)
