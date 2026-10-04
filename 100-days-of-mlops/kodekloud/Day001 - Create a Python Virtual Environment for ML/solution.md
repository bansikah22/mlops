# Day 001: Create a Python Virtual Environment for ML

## Question

The xFusionCorp Industries data science team requires a standardized Python
environment for their new machine learning project. Set up a virtual environment
on the `controlplane` host that includes all necessary ML libraries.

The work is done on the `controlplane` host under `/root/code/`.

The end state must satisfy the following:

- a Python virtual environment named `ml-env` exists under `/root/code/`;
- the environment has `numpy`, `pandas`, `scikit-learn`, and `matplotlib` installed;
- a `requirements.txt` capturing the installed packages is saved at
	`/root/code/requirements.txt`.

## Objective

Create the `ml-env` Python virtual environment on the `controlplane` host under
`/root/code/`, install the required machine-learning libraries, and record the
installed packages in `/root/code/requirements.txt`.

## Concepts

A virtual environment isolates project dependencies from the system Python.
`requirements.txt` makes the installed dependency set repeatable on another
machine or in a later lab.

## Prerequisites

- Access to the KodeKloud `controlplane` host as `root`.
- Python 3 and its virtual-environment support installed on that host.
- Network access from the host to the configured Python package index.

## Solution

Run the following commands on `controlplane`:

```bash
cd /root/code
python3 -m venv ml-env
source ml-env/bin/activate
python -m pip install --upgrade pip
python -m pip install numpy pandas scikit-learn matplotlib
python -m pip freeze > requirements.txt
```

## Verify

While the virtual environment remains active, verify the interpreter, imports,
and generated dependency file:

```bash
which python
python -c "import numpy, pandas, sklearn, matplotlib; print('ML dependencies imported successfully')"
python -m pip show numpy pandas scikit-learn matplotlib
test -d /root/code/ml-env
test -s /root/code/requirements.txt
grep -E '^(numpy|pandas|scikit-learn|matplotlib)==' /root/code/requirements.txt
```

Expected results:

- `which python` prints `/root/code/ml-env/bin/python`.
- The import command prints `ML dependencies imported successfully`.
- `pip show` displays all four packages.
- The environment directory and a non-empty `requirements.txt` exist.
- The final command prints pinned entries for the four required packages.
![results](./day-one-mlops-image-1.png)

## Completion Notes

The verification output is captured above. Day 001 is marked `Completed` in the
parent index. Do not commit the virtual environment or generated package files
from the lab host to this repository.

## References

- [KodeKloud 100 Days of MLOps](https://kodekloud.com/100-days-of-mlops)
- [Python virtual environments](https://docs.python.org/3/library/venv.html)
- [pip freeze](https://pip.pypa.io/en/stable/cli/pip_freeze/)