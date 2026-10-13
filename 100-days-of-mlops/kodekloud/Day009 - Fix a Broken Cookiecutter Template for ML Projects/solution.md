# Day 009: Fix a Broken Cookiecutter Template for ML Projects

## Question

The xFusionCorp Industries Machine Learning platform team maintains a Cookiecutter template from which new ML projects are generated. A draft template is available at `/root/code/mlops-template/`, but it currently does not render properly. Correct the template and use it to generate a new project.

A Cookiecutter template exists at `/root/code/mlops-template/`. `cookiecutter` is installed system-wide, and the template is visible in the VS Code explorer. Run `cookiecutter /root/code/mlops-template/` to see how it currently fails to render.

The end state must satisfy every one of the following:

- **The `cookiecutter.json` declares four variables:**
- `project_name` (default `my-ml-project`)
- `author` (default `xFusionCorp`)
- `python_version` (default `3.11`)
- `ml_framework` with the choices `sklearn`, `pytorch`, and `tensorflow`
- **The generated `requirements.txt` logic:**
- Contains `scikit-learn` when `ml_framework` is `sklearn`
- Contains `torch` when `ml_framework` is `pytorch`
- Contains `tensorflow` when `ml_framework` is `tensorflow`
- **The generated `README.md` content:**
- Must reference both the `project_name` and the `author` from cookiecutter variables.
- **The template directory structure `{{cookiecutter.project_name}}/` must contain:**
- **Files:** `README.md` and `requirements.txt`
- **Directories:** `data/`, `models/`, `src/`, and `tests/`
- **A project generated from the corrected template at `/root/code/churn-model/`** (with `project_name=churn-model` and `ml_framework=sklearn`) contains a `requirements.txt` listing `scikit-learn` and a `README.md` that mentions `xFusionCorp`.

## Objective

Repair the template variable definitions and Jinja conditional dependency
logic, then generate and inspect an `sklearn` churn-model project.

## Concepts

Cookiecutter copies a template directory while rendering names and file
contents with Jinja. The directory name `{{cookiecutter.project_name}}` is a
Jinja expression, so one template can produce consistently named projects.

`cookiecutter.json` defines the prompt variables. A JSON array presents a
choice; its first value is the default. The generated `requirements.txt` uses
Jinja `if` blocks to select exactly one ML framework dependency. Empty
directories need a placeholder file such as `.gitkeep`, otherwise Git and
many template archives do not retain them.

## Inspect the Draft Template

```bash
cd /root/code/mlops-template
find . -maxdepth 3 -print
cat cookiecutter.json
cookiecutter /root/code/mlops-template/
```

## Correct the Template

The completed template structure is:

```text
mlops-template/
├── cookiecutter.json
└── {{cookiecutter.project_name}}/
    ├── README.md
    ├── requirements.txt
    ├── data/.gitkeep
    ├── models/.gitkeep
    ├── src/.gitkeep
    └── tests/.gitkeep
```

Replace `cookiecutter.json` with valid JSON. The list used for `ml_framework`
creates the requested prompt choices and defaults to `sklearn`:

```json
{
  "project_name": "my-ml-project",
  "author": "xFusionCorp",
  "python_version": "3.11",
  "ml_framework": ["sklearn", "pytorch", "tensorflow"]
}
```

The supplied template already contains `data/`, `models/`, `src/`, and
`tests/`, each retained with a `.gitkeep` file. Leave that directory structure
in place; this exercise requires repairing the template files, not recreating
the folders.

Create `{{cookiecutter.project_name}}/README.md`:

```markdown
# {{ cookiecutter.project_name }}

An ML project maintained by {{ cookiecutter.author }}.

## Runtime

- Python: {{ cookiecutter.python_version }}
- Framework: {{ cookiecutter.ml_framework }}
```

Use the lowercase variable name exactly as it appears in `cookiecutter.json`.
For example, `{{ cookiecutter.Author }}` is invalid because `Author` was never
declared; Cookiecutter will stop rendering with an error similar to:

```text
'collections.OrderedDict object' has no attribute 'Author'
```

Correct that expression to `{{ cookiecutter.author }}` before generating the
project again.

Correct `{{cookiecutter.project_name}}/requirements.txt`. Jinja equality uses
`==`, not `=`; using a single equals sign causes
`TemplateSyntaxError: expected token 'end of statement block', got '='`.
Apply this to every conditional branch, including both `elif` statements:

```bash
sed -i 's/cookiecutter\.ml_framework = /cookiecutter.ml_framework == /g' \
  '{{cookiecutter.project_name}}/requirements.txt'
```

Keep the Jinja tags on their own lines so no unwanted whitespace is written to
the generated file:

```jinja
{% if cookiecutter.ml_framework == "sklearn" %}
scikit-learn
{% elif cookiecutter.ml_framework == "pytorch" %}
torch
{% elif cookiecutter.ml_framework == "tensorflow" %}
tensorflow
{% endif %}
```

## Generate the Churn Model Project

Generate non-interactively from `/root/code` so the requested output path is
`/root/code/churn-model`:

```bash
cd /root/code
rm -rf churn-model
cookiecutter mlops-template --no-input \
  project_name=churn-model \
  ml_framework=sklearn
```

`--no-input` uses `xFusionCorp` and Python `3.11` from `cookiecutter.json`
while overriding only the values required by the task.

## Verify

```bash
cd /root/code
find churn-model -maxdepth 2 -type d | sort
find churn-model -maxdepth 2 -type f | sort
grep -Fx 'scikit-learn' churn-model/requirements.txt
grep -F 'xFusionCorp' churn-model/README.md
grep -F 'churn-model' churn-model/README.md
```

Expected result:

- `churn-model/` contains `README.md`, `requirements.txt`, `data/`, `models/`,
  `src/`, and `tests/`.
- `requirements.txt` contains `scikit-learn` and does not select the other two
  framework dependencies.
- `README.md` contains both `churn-model` and `xFusionCorp`.

To test the other conditional paths, generate to separate directories with
`ml_framework=pytorch` and `ml_framework=tensorflow`, then check for `torch`
and `tensorflow` respectively.

## Troubleshooting Evidence

![Intermediate Cookiecutter generation: the README renders, but the invalid requirements condition prevents requirements.txt from being created.](day-9-mlops.png)

This capture shows the result after correcting `cookiecutter.Author`: the
generated project, `.gitkeep` directories, author, and project name are
present. It also shows that `requirements.txt` is absent, which matches the
single-equals Jinja syntax error. Correct that condition to `==`, regenerate,
and rerun the verification commands before marking the exercise complete.

## Validation Evidence

After correcting all three Jinja comparisons, adding the closing `{% endif %}`,
and restoring the `ml_framework` choices in `cookiecutter.json`, the requested
project was generated successfully. The verification output confirmed:

```text
churn-model
churn-model/data
churn-model/models
churn-model/src
churn-model/tests
churn-model/README.md
churn-model/data/.gitkeep
churn-model/models/.gitkeep
churn-model/requirements.txt
churn-model/src/.gitkeep
churn-model/tests/.gitkeep
scikit-learn
Created by xFusionCorp.
# churn-model
```

This proves the required template structure rendered and that the selected
`sklearn` dependency, author, and project name were substituted correctly.

## References

- [Cookiecutter documentation](https://cookiecutter.readthedocs.io/)
- [Cookiecutter command-line usage](https://cookiecutter.readthedocs.io/en/stable/usage.html)
- [Jinja template designer documentation](https://jinja.palletsprojects.com/en/stable/templates/)