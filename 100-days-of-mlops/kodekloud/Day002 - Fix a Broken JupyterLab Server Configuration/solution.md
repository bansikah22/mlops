# Day 002: Fix a Broken JupyterLab Server Configuration

## Question

A teammate has configured a JupyterLab server for the xFusionCorp Industries data science team; however, the server is not functioning as expected. Inspect the configuration, diagnose any issues, and start the server.

JupyterLab is already installed in the virtual environment at `/root/code/ml-env/`. The team's configuration file is at `/root/code/jupyter_lab_config.py` and is visible in the file explorer. Start the server with the config (e.g. `/root/code/ml-env/bin/jupyter lab --config /root/code/jupyter_lab_config.py`) and observe how it comes up so you can see what is misconfigured.

The end state must satisfy the following:

- the running server listens on port `8888`;
- it binds on `0.0.0.0`;
- the notebook root directory is `/root/notebooks/`, and that directory exists on disk.

With the configuration corrected and JupyterLab running, the **Jupyter UI** button at the top of the lab opens the notebook interface.

## Objective

Inspect the supplied JupyterLab configuration, correct its server address, port,
and notebook root directory, then start and verify JupyterLab on `controlplane`.

## Concepts

JupyterLab uses Jupyter Server's `ServerApp` configuration. The relevant
settings are `ip`, `port`, `root_dir`, and `allow_root`. Binding to `0.0.0.0`
accepts connections on all host interfaces; `root_dir` defines the directory
exposed in the notebook browser. This lab runs JupyterLab as `root`, so
`allow_root` is required for the server to start.

## Inspect the Existing Configuration

Run JupyterLab with the supplied configuration and inspect both its settings and
the startup output before changing anything:

```bash
cat /root/code/jupyter_lab_config.py
/root/code/ml-env/bin/jupyter lab --config /root/code/jupyter_lab_config.py
```

Use `Ctrl+C` to stop the server after observing the incorrect startup behavior.

## Solution

Create the notebook directory, then replace the incorrect server settings in
`/root/code/jupyter_lab_config.py` with the following configuration:

```bash
mkdir -p /root/notebooks
cat > /root/code/jupyter_lab_config.py <<'EOF'
c.ServerApp.ip = "0.0.0.0"
c.ServerApp.port = 8888
c.ServerApp.root_dir = "/root/notebooks/"
c.ServerApp.open_browser = False
c.ServerApp.allow_root = True
EOF
```

Start JupyterLab using the virtual environment and configuration file:

```bash
/root/code/ml-env/bin/jupyter lab --config /root/code/jupyter_lab_config.py
```

Keep this process running while using the lab's **Jupyter UI** button.

The startup output may warn that the optional `notebook` extension is absent.
That warning does not prevent JupyterLab from starting when the `jupyterlab`
extension loads successfully. The `Running as root` message is different: it
stops the server until `allow_root` is enabled.

## Verify

In a second terminal on `controlplane`, verify the directory and listening
socket:

```bash
test -d /root/notebooks
ss -ltnp | grep ':8888'
```

Expected results:

- `/root/notebooks` exists.
- `ss` shows JupyterLab listening on `0.0.0.0:8888`.
- The JupyterLab startup output identifies `/root/notebooks` as its root
  directory.
- The **Jupyter UI** button opens the JupyterLab interface.

## Completion Evidence

The corrected configuration includes the required bind address, port, notebook
directory, and root-runtime permission.

![Corrected JupyterLab configuration](running-state-day-2.png)

The second terminal confirms that `/root/notebooks` exists and JupyterLab is
listening on `0.0.0.0:8888`.

![JupyterLab listener verification](verification-2-mlops-day-2.png)

The Jupyter UI opens the running server. Its token prompt is expected because
Jupyter Server authentication remains enabled.

![Jupyter Server token authentication page](day-2-mlops-jupiter.png)

## References

- [Jupyter Server configuration](https://jupyter-server.readthedocs.io/en/latest/users/configuration/configuring.html)
- [JupyterLab](https://jupyterlab.readthedocs.io/en/stable/)