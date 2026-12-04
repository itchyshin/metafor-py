# Publication bias page: three funnel figures (R). Canvas 6.5 x 5 in at 150 dpi.
.libPaths(c(path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "Rlib-5.3-4")), .libPaths()))
suppressMessages(library(metafor))
res <- rma(yi, vi, data = dat.hackshaw1998)
tf <- trimfill(res)
png2 <- function(name) png(sprintf("img/%s-r.png", name), width = 6.5, height = 5, units = "in", res = 150)
lab <- "Log odds ratio"
shade <- c("white", "gray55", "gray75")
png2("funnel-contour");   funnel(res, level = c(90, 95, 99), shade = shade, refline = 0, xlab = lab); dev.off()
png2("funnel-trimfill");  funnel(tf, level = c(90, 95, 99), shade = shade, refline = 0, xlab = lab); dev.off()
png2("funnel-precision"); funnel(res, yaxis = "seinv", level = c(90, 95, 99), shade = shade, refline = 0, xlab = lab); dev.off()
# selection function of the negative exponential selection model
sm <- selmodel(res, type = "negexp")
png2("selmodel-negexp");  plot(sm); dev.off()
