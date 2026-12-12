# Oracle for tests/test_r19_rcontainers_*.py: base R behaviour of the containers the port mirrors with
# RArray (matrix / array), NamedVec (named numeric vector), NA (NA_real_), RDataFrame (data.frame) and the
# print layout of numeric NA / NaN and character matrices.
# Run from the tests folder: R_LIBS_SITE= R_LIBS=<lib> Rscript r19_rcontainers_make_oracle.R
# Writes oracle_r19/rcontainers.json.  Numbers: NA -> null, NaN -> "NaN"; every value is a list (no unboxing).
suppressPackageStartupMessages(library(jsonlite))
enc <- function(v) {
  v <- as.vector(v)
  lapply(seq_along(v), function(i) {
    z <- v[i]
    if (is.numeric(z) && is.nan(z)) "NaN" else if (is.na(z)) NULL else unname(z)
  })
}
arr <- function(x) list(dim = if (is.null(dim(x))) list(length(x)) else as.list(dim(x)),
                        values = enc(x),
                        dimnames = if (is.null(dim(x))) (if (is.null(names(x))) NULL else list(as.list(names(x))))
                                   else if (is.null(dimnames(x))) NULL
                                   else lapply(dimnames(x), function(d) if (is.null(d)) NULL else as.list(d)))
nv <- function(x) list(names = if (is.null(names(x))) NULL else as.list(ifelse(is.na(names(x)), "<NA>", names(x))),
                       values = enc(x))
pr <- function(x) paste(capture.output(print(x)), collapse = "\n")

m <- matrix(c(1, 2, 3, 4, 5, 6), 2, dimnames = list(c("r1", "r2"), c("a", "b", "c")))
s <- matrix(c(1, 2, 3, 4), 2, dimnames = list(c("r1", "r2"), c("c1", "c2")))
a3 <- array(as.numeric(1:8), c(2, 2, 2), dimnames = list(c("r1", "r2"), c("c1", "c2"), c("k1", "k2")))
a1 <- array(c(0.5, 1.5, 2.5), 3, dimnames = list(c("a", "b", "c")))
nodn <- matrix(c(1.5, 2.5, 3.5, 4.5), 2)

rarray <- list(
  m_rows = arr(m[c(2, 1), ]),
  m_row1 = arr(m[1, ]),
  m_col2 = arr(m[, 2]),
  m_cell = arr(m[1, 2]),
  m_slice = arr(m[1:2, 2:3]),
  m_lglcols = arr(m[, c(TRUE, FALSE, TRUE)]),
  m_mask = arr(m[m > 2]),
  m_t = arr(t(m)),
  m_mul2 = arr(m * 2),
  m_exp = arr(exp(m)),
  m_gt2 = arr(m > 2),
  m_neg = arr(-m),
  m_plus_m = arr(m + m),
  m_rev_rows = arr(m[2:1, ]),
  s_t = arr(t(s)),
  s_rows = arr(s[c(2, 1), ]),
  s_mul2 = arr(s * 2),
  a3_slice1 = arr(a3[, , 1]),
  a3_rows = arr(a3[c(2, 1), , ]),
  a3_perm = arr(aperm(a3, c(2, 1, 3))),
  a3_mask = arr(a3[a3 > 4]),
  a3_mul2 = arr(a3 * 2),
  a1_elems = arr(a1[c(3, 1)]),
  a1_mul2 = arr(a1 * 2),
  a1_slice = arr(a1[2:3]),
  nodn_mask = arr(nodn[nodn > 2]),
  nodn_rows = arr(nodn[c(2, 1), ]),
  nodn_t = arr(t(nodn))
)

v <- c(a = 1, b = NA, c = 3)
w <- c(ll = -12.5, dev = 25, AIC = 29, BIC = 30.2, AICc = 33)
namedvec <- list(
  v_slice12 = nv(v[1:2]),
  v_elems31 = nv(v[c(3, 1)]),
  v_mask = nv(v[c(TRUE, FALSE, TRUE)]),
  v_byname = nv(v[c("c", "a")]),
  v_gt0 = nv(v > 0),
  v_eq1 = nv(v == 1),
  v_ne1 = nv(v != 1),
  v_le1 = nv(v <= 1),
  w_slice23 = nv(w[2:3]),
  w_gt26 = nv(w > 26),
  w_mask_gt26 = nv(w[w > 26]),
  w_elems = nv(w[c(5, 1, 2)]),
  w_lt_vec = nv(w < c(0, 30, 0, 0, 40)),
  w_pos2 = nv(w[2]),
  v_gt0_and = nv((v > 0) & c(TRUE, TRUE, FALSE)),
  v_gt0_and_f = nv((v > 0) & c(FALSE, FALSE, FALSE)),
  v_gt0_or = nv((v > 0) | c(FALSE, FALSE, FALSE)),
  v_gt0_or_t = nv((v > 0) | c(TRUE, TRUE, TRUE)),
  v_gt0_not = nv(!(v > 0)),
  v_gt0_mask = nv(v[v > 0])
)

na <- list(eq1 = enc(NA_real_ == 1), eq_na = enc(NA_real_ == NA_real_), ne1 = enc(NA_real_ != 1),
           lt1 = enc(NA_real_ < 1), gt1 = enc(NA_real_ > 1), le1 = enc(NA_real_ <= 1), ge1 = enc(NA_real_ >= 1),
           one_eq = enc(1 == NA_real_), one_lt = enc(1 < NA_real_), add1 = enc(NA_real_ + 1),
           mul2 = enc(NA_real_ * 2), is_na_add1 = is.na(NA_real_ + 1) && !is.nan(NA_real_ + 1))

prints <- list(
  nv_nan = pr(c(a = 1, b = NaN, c = 3)),
  nv_na = pr(c(a = 1, b = NA, c = 3)),
  nv_na_nan = pr(c(a = 1, b = NA, c = NaN)),
  nv_nan_dec = pr(c(x = 1.25, y = NaN)),
  m_na_nan = pr(matrix(c(1, NA, 3, NaN), 2, dimnames = list(c("r1", "r2"), c("a", "b")))),
  m_nan_only = pr(matrix(c(NaN, 2.5, 1, 2), 2)),
  m_chr = pr(matrix(c("a", "bb", "ccc", "d"), 2, dimnames = list(c("r1", "r2"), c("x", "y")))),
  m_chr_nodn = pr(matrix(c("a", "bb", "ccc", "d"), 2)),
  m_chr_longhead = pr(matrix(c("a", "b"), 1, dimnames = list("r", c("long_name", "z")))),
  m_chr_na = pr(matrix(c("a", NA, "ccc", "d"), 2, dimnames = list(c("r1", "r2"), c("x", "y")))),
  a1_nan = pr(array(c(1, NaN, NA), 3, dimnames = list(c("p", "q", "r")))),
  list_vec_nan = pr(list(c(1, NaN, NA)))
)

df0 <- data.frame(x = numeric(0), y = character(0))
df1 <- data.frame(yi = c(0.1, 0.2, 0.3), vi = c(0.01, 0.02, 0.03), g = c("a", "b", "c"))
dfnc <- data.frame(row.names = c("r1", "r2"))
rdataframe <- list(
  df0 = list(length = length(df0), nrow = nrow(df0), ncol = ncol(df0)),
  df1 = list(length = length(df1), nrow = nrow(df1), ncol = ncol(df1)),
  dfnc = list(length = length(dfnc), nrow = nrow(dfnc), ncol = ncol(dfnc))
)

out <- list(meta = list(R = R.version.string), rarray = rarray, namedvec = namedvec, na = na, prints = prints,
            rdataframe = rdataframe)
dir.create("oracle_r19", showWarnings = FALSE)
writeLines(toJSON(out, auto_unbox = TRUE, null = "null", digits = NA, pretty = TRUE), "oracle_r19/rcontainers.json")
