# Day 003: Fix a Broken uv Lockfile Specification

## Question

The xFusionCorp Industries ML team utilizes `uv` and lockfiles to maintain consistent Python dependencies across different machines. A teammate has submitted a `requirements.in` specification that does not adhere to the team's standards. Correct the specification and compile it into a pinned lockfile.

A high-level dependency specification exists at `/root/code/fraud-detection/requirements.in`, but it does not match the team's standards. `uv` is already installed.

The end state must satisfy the following:

- the corrected `requirements.in` lists exactly these four top-level packages: `scikit-learn`, `mlflow`, `pandas`, and `numpy`, with any version constraint being one `uv` can satisfy against PyPI (bare package names are fine — `uv` pins exact versions when it compiles the lockfile);
- a pinned lockfile `requirements.txt` is compiled from the corrected specification, pinning each of the four top-level packages to an exact version using `==` and including the transitive dependencies that `uv` resolved.

## Objective

Replace the non-compliant dependency specification with the four approved ML
packages, then use `uv` to resolve and write a reproducible lockfile.

## Concepts

`requirements.in` is the human-maintained, high-level input list. A compiled
`requirements.txt` records the exact resolved package versions, including
transitive dependencies, so installations are consistent across machines.

## Inspect the Existing Specification

```bash
cd /root/code/fraud-detection
cat requirements.in
```

## Solution

Replace the specification with exactly the approved top-level packages:

```bash
cd /root/code/fraud-detection
cat > requirements.in <<'EOF'
scikit-learn
mlflow
pandas
numpy
EOF
```

Compile the lockfile from that specification:

```bash
uv pip compile requirements.in -o requirements.txt
```

## Verify

Confirm the input file has exactly four non-empty entries and no version pins:

```bash
grep -v '^[[:space:]]*$' requirements.in
test "$(grep -cv '^[[:space:]]*$' requirements.in)" -eq 4
```

Confirm the lockfile pins each requested top-level package and contains the
resolved dependency set:

```bash
grep -E '^(scikit-learn|mlflow|pandas|numpy)==' requirements.txt
cat requirements.txt
```

Expected results:

- `requirements.in` contains only `scikit-learn`, `mlflow`, `pandas`, and
  `numpy`.
- Each of those four packages appears in `requirements.txt` with an exact
  `==` version pin.
- `requirements.txt` also lists the transitive packages resolved by `uv`.

## Completion Notes

After validation, add any terminal output or screenshot evidence, update the
Day 003 status in the parent index to `Completed`, and commit the documentation.

## References

- [uv pip compile](https://docs.astral.sh/uv/pip/compile/)
- [uv requirements files](https://docs.astral.sh/uv/pip/packages/)