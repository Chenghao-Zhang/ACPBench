# Harbor parity preparation

These scripts operate on the pinned original ACPBench repository and do not import the Harbor adapter. The original upstream evaluator is used unchanged. No model experiments have run yet; the agent/model configuration awaits team coordination.

Generate input records (Python dependencies: `jinja2==3.1.6`, `PyYAML==6.0.2`):

```bash
python harbor_parity/prepare.py --output-dir /tmp/acp-inputs --split parity
```

`full` covers all 1,040 generative test examples. `parity` covers 104 examples: the first of each ten-example domain block in each of eight reasoning categories. The prompt retains the upstream two-shot examples and appends no hidden data. A file-output instruction is prepended symmetrically on both sides.

The eventual agent runner writes `<answers-dir>/<task-id>/answer.txt`. Score those answers using the same evaluation dependencies as Harbor, notably `kstar-planner==1.6.0`, `tarski[clingo]==0.9.1`, `pddl==0.4.2`, and `lark==1.1.9`:

```bash
python harbor_parity/score.py --inputs /tmp/acp-inputs/inputs.json \
  --answers-dir /path/to/answers --output /path/to/results.json
```

Missing answers score zero. Evaluator errors propagate and must be resolved before reporting a parity score. Runner infrastructure failures must be recorded separately from model failures. These scripts prepare and score inputs; they are not yet a complete model-run reproduction pipeline.
