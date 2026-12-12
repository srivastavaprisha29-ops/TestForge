# Controlled benchmark

Run python -m testforge.benchmark. Three synthetic defects exercise boundary, negative-input and arithmetic behavior. The baseline uses a subset of oracle cases; the candidate uses the complete curated cases. This is a regression demonstration, not a fair equal-budget comparison or held-out evaluation. The evidence module stores canonical JSON under its SHA-256 filename and detects corruption; hashes are not signatures. All executable inputs are bundled trusted fixtures. No sandbox or external execution is provided.
