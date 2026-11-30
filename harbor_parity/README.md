# Harbor parity preparation

These scripts operate on the pinned original ACPBench repository and do not import the Harbor adapter. The original upstream evaluator is used unchanged. Exploratory model pilots have completed. The contributor-authorized formal configuration is documented below; maintainer approval has not been recorded.

Generate input records (Python dependencies: `jinja2==3.1.6`, `PyYAML==6.0.2`):

```bash
python harbor_parity/prepare.py --output-dir /tmp/acp-inputs --split parity
```

`full` covers all 1,040 generative test examples. `parity` covers 104 examples: the first of each ten-example domain block in each of eight reasoning categories. The prompt retains the upstream two-shot examples and appends no hidden data. The file-output instruction is appended after the final question symmetrically on both sides. A two-task, two-repeat Luna diagnostic saved files in 4/4 suffix trials versus 0/4 prefix trials; this is diagnostic evidence, not formal parity.

The eventual agent runner writes `<answers-dir>/<task-id>/answer.txt`. Score those answers using the same evaluation dependencies as Harbor, notably `kstar-planner==1.6.0`, `tarski[clingo]==0.9.1`, `pddl==0.4.2`, and `lark==1.1.9`:

```bash
python harbor_parity/score.py --inputs /tmp/acp-inputs/inputs.json \
  --answers-dir /path/to/answers --output /path/to/results.json
```

Missing answers score zero. Evaluator errors propagate and must be resolved before reporting a parity score. Runner infrastructure failures must be recorded separately from model failures. The Codex runner below is available for paired execution after configuration confirmation.

## Codex runner

`run_codex.py` executes one container per prepared prompt, without mounting the
source data or gold labels. It preserves raw output, Codex sessions, answer files,
and timeout/exit status. Use a fresh output directory per attempt. Review agent
errors and artifact-copy errors before scoring; a missing artifact caused by
infrastructure must not silently become a model failure.

Build the pinned CLI environment (no API calls):

```bash
docker build --build-arg CODEX_VERSION=0.118.0 -t planning-parity-codex:0.118.0-matched harbor_parity
```

Provide `OPENAI_API_KEY` through the
process environment and optionally `OPENAI_BASE_URL`. Run with the agreed model,
reasoning effort, and search setting explicitly; for example:

```bash
python harbor_parity/run_codex.py --inputs /path/to/inputs.json \
  --output-dir /path/to/new-run --image planning-parity-codex:0.118.0-matched \
  --codex-version 0.118.0 --model "$PARITY_MODEL" \
  --reasoning-effort "$PARITY_REASONING_EFFORT" --web-search "$PARITY_WEB_SEARCH" \
  --answer-file answer.txt --timeout 1800
```

The runner follows Harbor 0.27.0's Codex command flags and uses 1 CPU / 2048 MiB
per task. Before paid paired runs, verify the effective installed tools, Node
version, environment, and model settings match the Harbor side. The prepared
image uses Harbor's Node 22 / nvm installation approach; those download versions
are not immutable and must be recorded at experiment time. The exploratory pilots below exercise the real model connection; they do not
establish formal parity.

Offline container controls passed for a produced answer, a missing answer, and a timeout using a stub CLI (no model requests). The stub also checked prompt preservation and that the input records were not mounted. This validates orchestration only, not the real model connection.

For custom endpoints the runner explicitly uses a custom Responses provider with `supports_websockets = false`. Supply the same native provider configuration to Harbor with `--ak config=/path/to/config.toml`. The built-in OpenAI provider enables WebSockets and may route differently through third-party services. A first gpt-6-luna Blocksworld pilot failed with a provider channel error over WebSocket; the HTTP retry completed and passed VAL. Preserve both attempts; neither constitutes full parity.

## Exploratory pilot results

With Codex 0.118.0, gpt-6-luna, low reasoning effort, disabled web search, and
HTTP Responses transport, eight paired tasks (one per category) scored 3/8 on
each side. The passing tasks differed. Three tasks on each side lacked the
required answer file despite producing conversational output. Missing files
remain zero under the unchanged scorer.

A postselected diagnostic on two tasks that omitted files on both sides changed
only reasoning effort to medium. The original side scored 1/2 and Harbor scored
0/2; one and two answer files respectively were missing. This diagnostic does
not establish parity or reliable file-output compliance. Do not substitute
answers extracted from chat into the reported file-based scores.

## Matched formal experiment environment

The current experiment uses `planning-parity-codex:0.118.0-matched`, built from
this directory with `CODEX_VERSION=0.118.0`. System dependency installation now
includes the same recommended packages as Harbor's Codex installer. The recorded
package inventory contains 753 packages and matches the observed Harbor setup;
Codex is 0.118.0, Node is 22.23.5, and Python is 3.12.16.

Use this same image on both sides. For Harbor, an experiment-only copy of each
task adds `docker_image = "planning-parity-codex:0.118.0-matched"` under
`[environment]`. No other task content is changed. Harbor detects the pinned
Codex version and skips installation. Record the local image ID and package
inventory with the run artifacts; rebuilding later may resolve newer dependencies.

The contributor authorized the current formal settings: `gpt-6-luna`, low
reasoning effort, disabled web search, a 1,800-second task timeout, and three runs
per side. This is not a claim of maintainer approval. The provider model alias's
underlying dated snapshot is unverified. Earlier pilots used a different original
image dependency set and are not included in formal run arrays.
