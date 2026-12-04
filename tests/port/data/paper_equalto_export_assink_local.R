# LOCAL ONLY.  Writes the real dat.assink2016 (metadat) to a git-ignored folder so the skipped-if-absent test in
# tests/test_paper_equalto_regression.py can check the numbers printed in Williams et al. (2026), Research Synthesis Methods,
# doi 10.1017/rsm.2026.10128.  Never commit the output; local_only/.gitignore ignores everything in that folder.
# Run from this directory:  Rscript paper_equalto_export_assink_local.R
suppressMessages(library(metadat))
dir.create("local_only", showWarnings = FALSE)
write.csv(dat.assink2016[, c("study", "esid", "id", "yi", "vi")], "local_only/assink2016.csv", row.names = FALSE)
cat("wrote local_only/assink2016.csv:", nrow(dat.assink2016), "rows\n")
