# Day 039: Make a PyTorch Trainer Device-Aware with Checkpointing

## Question

The xFusionCorp Industries ML platform team is tasked with deploying fraud-detection models utilizing a compact PyTorch network. It is essential that the training script operates seamlessly on any available accelerator, whether that be CUDA GPUs in the production cluster or standard CPUs on the lab's nodes. This ensures uniform functionality across all platforms.

Currently, a preliminary version of the trainer is available at `/root/code/fraud-detection/src/models/train_pytorch.py`. However, this script is not device-aware; it assumes the presence of CUDA, resulting in failures upon the first tensor operation on incompatible hardware. Additionally, the device parameter logged to MLflow is hardcoded, leading to inaccuracies in reporting.

Your objective is to enhance the trainer by implementing device awareness, enabling it to accurately reflect the utilized device in the MLflow logs. Furthermore, you are required to incorporate per-epoch checkpointing to facilitate resuming long training sessions.

1. The MLflow tracking server is already running on port `5000`. The **MLflow UI** button at the top of the lab can be opened to confirm—the dashboard loads with an empty `pytorch-training` experiment. PyTorch (CPU build) is baked into the lab image; `import torch` works out of the box. The host does not expose a GPU (`torch.cuda.is_available()` returns `False`).
2. The project layout under `/root/code/fraud-detection/`:

- `data/train.csv` – The same 200-row synthetic binary-classification dataset the rest of the Training section uses.
- `src/models/train_pytorch.py` – The trainer scaffold. The two-layer feedforward network, the optimiser, the loss function, the MLflow experiment setup, and the model-persistence call to `models/fraud_model.pt` are already wired; the work is confined to this file (two device corrections plus a per-epoch checkpointing TODO in the training loop).
3. Run the trainer once against the scaffold as-is—`python src/models/train_pytorch.py`—to see it fail on the first tensor operation.
4. The end state must include:

- The script completes successfully and writes a PyTorch state-dict to `/root/code/fraud-detection/models/fraud_model.pt`.
- One run exists in the `pytorch-training` experiment on MLflow, carrying `params.device = "cpu"` and `metrics.final_loss`.
- No bare `.cuda()` calls remain anywhere in `train_pytorch.py`.
- At least two resumable checkpoints exist under `/root/code/fraud-detection/checkpoints/` (named `ckpt_epoch_*.pt`), each a dict carrying the model and optimiser state (so training can resume).

## Concepts

Device-agnostic PyTorch code picks a device once and moves the model and every
tensor to it:

```python
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
```

A bare `.cuda()` fails on a CPU-only host. Logging `str(device)` records the
device the run actually used, unlike a hardcoded `"cuda"`.

A resumable checkpoint stores more than the final weights: the epoch, the model
`state_dict`, and the optimiser `state_dict` (for example SGD momentum buffers),
plus the loss. Loading those back lets an interrupted run continue where it
stopped.

The end state requires exactly one MLflow run. The draft should crash at
`model.cuda()`, before `mlflow.start_run`, so it should not create a run. The
steps confirm this before and after the draft runs.

## Follow the Steps

Run commands on **controlplane**. Edit only `src/models/train_pytorch.py`.

### 1. Confirm the starting state and read the code

```bash
cd /root/code/fraud-detection
curl --fail http://localhost:5000/health
python3 -c "import torch; print(torch.__version__, 'cuda?', torch.cuda.is_available())"
cat -n src/models/train_pytorch.py
```

`cuda?` should print `False`. In the file, find `model.cuda()`, the
`with mlflow.start_run(...)` line, the `X_t.cuda()` and `y_t.cuda()` moves, the
hardcoded `mlflow.log_param("device", "cuda")`, `CHECKPOINT_DIR`, and the
`# TODO` inside the epoch loop. Check that `model.cuda()` comes before
`mlflow.start_run`, so the crash happens before any run is created.

In the recorded attempt, the lab had PyTorch `2.14.1+cpu` and `cuda? False`. The
scaffold had `model.cuda()` on line 63, `with mlflow.start_run(run_name="fraud-mlp")`
on line 70, the hardcoded device on line 71, the `.cuda()` tensor moves on lines
73 and 74, and the checkpoint TODO comment on lines 86 to 91 at 12-space indent.
`EPOCHS` is 30, so a 10-epoch interval writes three checkpoints.

### 2. Run the draft and confirm no run was created

```bash
cd /root/code/fraud-detection
python3 src/models/train_pytorch.py
```

The script should stop with an error such as `Torch not compiled with CUDA
enabled`, pointing at `model.cuda()`. In the recorded attempt the traceback
ended:

```text
  File "/root/code/fraud-detection/src/models/train_pytorch.py", line 63, in main
    model = model.cuda()
...
AssertionError: Torch not compiled with CUDA enabled
```

Line 63 runs before the run starts on line 70. Then count the runs:

```bash
python3 - <<'EOF'
import mlflow

mlflow.set_tracking_uri("http://localhost:5000")
runs = mlflow.search_runs(experiment_names=["pytorch-training"])
print(len(runs), "run(s)")
EOF
```

This should print `0 run(s)`. If a failed run appears, do not run the fixed
trainer until you have decided how to handle it, since the end state allows
one run.

### 3. Select the device once

Inside `main()`, replace:

```python
    model = FraudNet()
    model = model.cuda()
```

with:

```python
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = FraudNet().to(device)
```

### 4. Move the tensors with the same handle

Inside the `with mlflow.start_run(...)` block, change the two tensor moves to:

```python
        xb = X_t.to(device)
        yb = y_t.to(device)
```

### 5. Log the device actually used

Replace the hardcoded parameter with:

```python
        mlflow.log_param("device", str(device))
```

### 6. Write a checkpoint every 10th epoch

Replace the `# TODO` inside the `for epoch in range(EPOCHS)` loop with the block
below. Match the loop body's indentation in your copy:

```python
            if epoch % 10 == 0:
                torch.save(
                    {
                        "epoch": epoch,
                        "model_state_dict": model.state_dict(),
                        "optimizer_state_dict": optimizer.state_dict(),
                        "loss": final_loss,
                    },
                    os.path.join(CHECKPOINT_DIR, f"ckpt_epoch_{epoch}.pt"),
                )
```

The scaffold already imports `os`, creates `CHECKPOINT_DIR` before the run, and
sets `final_loss` earlier in the loop body.

#### Apply steps 3 to 6 with one script

The script changes text only if it finds exactly one match, so it stops on a
different or already-fixed file without writing anything. The checkpoint block
goes right after the last TODO comment line:

```bash
cd /root/code/fraud-detection
python3 - <<'EOF'
import pathlib

p = pathlib.Path("src/models/train_pytorch.py")
text = p.read_text()
anchor = "            # needed to resume training from that point.\n"
checkpoint = (
    "            if epoch % 10 == 0:\n"
    "                torch.save(\n"
    "                    {\n"
    '                        "epoch": epoch,\n'
    '                        "model_state_dict": model.state_dict(),\n'
    '                        "optimizer_state_dict": optimizer.state_dict(),\n'
    '                        "loss": final_loss,\n'
    "                    },\n"
    '                    os.path.join(CHECKPOINT_DIR, f"ckpt_epoch_{epoch}.pt"),\n'
    "                )\n"
)
for old, new in [
    ("    model = FraudNet()\n    model = model.cuda()\n",
     '    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")\n'
     "    model = FraudNet().to(device)\n"),
    ("xb = X_t.cuda()", "xb = X_t.to(device)"),
    ("yb = y_t.cuda()", "yb = y_t.to(device)"),
    ('mlflow.log_param("device", "cuda")', 'mlflow.log_param("device", str(device))'),
    (anchor, anchor + checkpoint),
]:
    assert text.count(old) == 1, f"expected exactly one match for: {old.strip()}"
    text = text.replace(old, new)
p.write_text(text)
print("device and checkpoint edits applied")
EOF
python3 -m py_compile src/models/train_pytorch.py && echo compiles
grep -n '\.cuda()' src/models/train_pytorch.py || echo "no .cuda() left"
sed -n '62,104p' src/models/train_pytorch.py
```

The `grep` should print `no .cuda() left`, and the listing should show the
`device` handle, `.to(device)` moves, `str(device)` logging, and the checkpoint
block inside the epoch loop.

### 7. Run the fixed trainer once

```bash
cd /root/code/fraud-detection
python3 src/models/train_pytorch.py
ls -l models/fraud_model.pt
ls checkpoints/
```

The script should print a loss per epoch and finish with `Model saved to
/root/code/fraud-detection/models/fraud_model.pt`. With the 10-epoch interval,
`checkpoints/` holds one file per tenth epoch, such as `ckpt_epoch_0.pt`,
`ckpt_epoch_10.pt`, and `ckpt_epoch_20.pt`, depending on `EPOCHS`.

### 8. Verify the checkpoints and the run

```bash
cd /root/code/fraud-detection
python3 - <<'EOF'
import glob

import mlflow
import torch

for path in sorted(glob.glob("checkpoints/ckpt_epoch_*.pt")):
    ckpt = torch.load(path, map_location="cpu")
    print(path, sorted(ckpt))

mlflow.set_tracking_uri("http://localhost:5000")
runs = mlflow.search_runs(experiment_names=["pytorch-training"])
cols = ["tags.mlflow.runName", "status", "params.device", "metrics.final_loss"]
print(runs[[c for c in cols if c in runs.columns]].to_string(index=False))
EOF
```

Each checkpoint should list `epoch`, `loss`, `model_state_dict`, and
`optimizer_state_dict`. The experiment should hold one run with `device = cpu`
and a `final_loss` value. In **MLflow UI** → `pytorch-training`, open that run
to see the same values, then click the lab's **Verify** button.

## Validation Evidence

Before the fix, the draft crashed at `model.cuda()` (line 63) with
`AssertionError: Torch not compiled with CUDA enabled`, and the run count
afterwards was `0 run(s)`.

In the recorded attempt the one-shot script stopped on its first assertion
(`expected exactly one match for: model = FraudNet() ... model.cuda()`) without
writing, because `train_pytorch.py` had already been edited before it ran. The
follow-up `grep` printed `no .cuda() left` and the file compiled. The edited
file itself was not captured; the run below shows the device and checkpoint
changes took effect.

The fixed trainer ran once on CPU for 30 epochs. Epoch 01 printed a loss spike
(`561.9835`) before settling around `0.61`. The cause was not investigated;
the task does not judge model quality. It ended with:

```text
Model saved to /root/code/fraud-detection/models/fraud_model.pt
-rw-r--r-- 1 root root 2629 Nov 14 16:17 models/fraud_model.pt
ckpt_epoch_0.pt  ckpt_epoch_10.pt  ckpt_epoch_20.pt
checkpoints/ckpt_epoch_0.pt ['epoch', 'loss', 'model_state_dict', 'optimizer_state_dict']
checkpoints/ckpt_epoch_10.pt ['epoch', 'loss', 'model_state_dict', 'optimizer_state_dict']
checkpoints/ckpt_epoch_20.pt ['epoch', 'loss', 'model_state_dict', 'optimizer_state_dict']
tags.mlflow.runName   status params.device  metrics.final_loss
          fraud-mlp FINISHED           cpu            0.611017
```

The experiment holds exactly one run, `84f8f580fb1747b7af80a466d6b95ca1`.
The user confirmed the lab verification passed. The terminal output above
records the validation evidence. Day 39 is completed.

## References

- [PyTorch: saving and loading a general checkpoint](https://pytorch.org/tutorials/beginner/saving_loading_models.html)
- [PyTorch CUDA semantics](https://pytorch.org/docs/stable/notes/cuda.html)
- [torch.save](https://pytorch.org/docs/stable/generated/torch.save.html)
