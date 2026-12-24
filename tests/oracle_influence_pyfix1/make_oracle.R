# R 5.3-4 oracle for tests/test_influence_pyfix1.py
# Run: Rscript make_oracle.R   (needs jsonlite and metafor 5.3-4 in ~/metafor-work/Rlib-5.3-4)
suppressMessages(library(metafor, lib.loc = "~/metafor-work/Rlib-5.3-4"))
yi <- c(-0.889311333920205, -1.58538865720143, -0.786115585818864, -1.34807314829969, -1.37134480347278, -0.469417648738149, 0.445913400571379, -0.217547322211296, -1.62089822359839, -0.339358828338391, -0.0173139482168798, -1.44155119002131, 0.0119523335238405)
vi <- c(0.325584765003961, 0.194581121398144, 0.00690561845590876, 0.415367965367965, 0.0730247936130289, 0.056434210463249, 0.532505845200153, 0.0512101721696309, 0.223017247572315, 0.0124122139715597, 0.0714046596839863, 0.0200100319022476, 0.00396157929781773)
res <- rma(yi, vi, method = "REML", test = "knha")
cm <- cumul(res)
lo <- leave1out(res)
res3 <- rma(yi[1:3], vi[1:3], method = "REML", test = "knha")
lo3 <- leave1out(res3)
tm <- sapply(c(0.1, 0.123, 0.5, 59.99, 60, 61, 125.4, 3600, 3661.5, 7322, 7200, 59.994), function(z) {
  paste(capture.output(metafor:::.print.time(z)), collapse = "\n")
})
# values where the rounding of the seconds is a tie in double arithmetic (R's round() and a correctly rounded
# decimal conversion differ on these), with 2 digits below 60 seconds and 0 digits above
tie_x <- c(0.005, 0.065, 0.155, 0.165, 0.215, 0.225, 0.505, 2.675, 30.125, 45.335, 59.995, 60.5, 61.5, 62.5, 90.5, 3601.5, 3662.5)
tie <- sapply(tie_x, function(z) paste(capture.output(metafor:::.print.time(z)), collapse = "\n"))
out <- list(yi = yi, vi = vi,
            cumul = list(ci.lb = cm$ci.lb, ci.ub = cm$ci.ub, se = cm$se, tau2 = cm$tau2),
            leave1out = list(ci.lb = lo$ci.lb, ci.ub = lo$ci.ub, se = lo$se),
            leave1out3 = list(ci.lb = lo3$ci.lb, ci.ub = lo3$ci.ub),
            time_x = c(0.1, 0.123, 0.5, 59.99, 60, 61, 125.4, 3600, 3661.5, 7322, 7200, 59.994), time_txt = unname(tm),
            time_tie_x = tie_x, time_tie_txt = unname(tie))
writeLines(jsonlite::toJSON(out, digits = NA, auto_unbox = FALSE, na = "null"), "oracle.json")
