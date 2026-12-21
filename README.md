# Cargo Selection Contract

Catch drift between a platform's reviewed list of Rust crates and the packages actually selected by its CI test command. No dependencies beyond Python 3.9+. The checker does not execute Cargo or parse YAML.

1. Save the expected crate names, one per line, in `windows-packages.txt`.
2. Put the exact CI `cargo test` command in `windows-test.txt`. In your workflow, use the same command file as the source for both the check and the test step, or extract the `run` scalar explicitly in your existing build tooling.
3. Run `python cargo_selection_contract.py windows-packages.txt windows-test.txt`.

A difference prints the missing and unexpected names and exits 1. Invalid or unsupported input exits 2. Only direct commands with explicit literal package names are supported. Cargo workspace defaults, exclusions, glob selectors, and generated commands are deliberately not interpreted.

This checks selection, not compilation, portability, or whether tests executed.

Run the tests with `python -m unittest -v`.
