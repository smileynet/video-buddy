# mise for video-buddy dependency management (alongside uv)

Research date: 2026-12-04. Question: how can mise help this project manage dependencies, alongside or instead of uv, on Windows 11 with an RTX 5070?

**Bottom line.** mise can usefully pin and supply the *toolchain around* the Python project (uv itself, ffmpeg, yt-dlp, possibly Tesseract), load `.env.local` privately, and give named tasks. Pinning uv is now the strongest reason to adopt it (see the 2026-12-05 update). mise cannot select CUDA torch builds: that is entirely uv's job (`[[tool.uv.index]]` + `[tool.uv.sources]` in `pyproject.toml`, recorded in `uv.lock`). mise should not manage Python packages and should not replace `uv.lock`.

## Update 2026-12-05

Two facts changed after the research date. Findings below are kept as researched; sections that no longer apply to the app are marked.

- **The app no longer depends on torch.** Commit 85e382a (ticket 62, ADR 0012) replaced EasyOCR with CPU RapidOCR (`rapidocr` + `onnxruntime` in core dependencies) and removed the `gpu-ocr` extra and the ticket-67 cuDNN override. Whisper GPU detection moved from torch to CTranslate2. Observed in `uv.lock` at d0d5785: no `torch`, `torchvision`, `easyocr` or `nvidia-cudnn-cu13` entries. Current extras: `ocr-cpu`, `diarization` (sherpa-onnx), `dev`. Option A was applied on 2026-12-04 (later as Windows-only cu130 with torch 2.12) and then dropped when rebasing onto 85e382a. Section 5 and Option A now apply only to separate GPU worker projects, such as the pyannote worker in ticket 65 (AGENTS.md: engines with conflicting torch pins get their own uv worker project).
- **`uv.lock` now needs a recent uv.** The lock is at `revision = 5`. Observed 2026-12-05: relocking with uv 0.11.21 (the PATH fallback, see Local observations) rewrote it to `revision = 3`; `mise exec uv@0.13.10 -- uv lock` kept revision 5. An agent that runs a plain `uv lock` today can therefore produce a noisy, downgraded lockfile diff. This makes pinning uv (F1.7, G1, Option B) a concrete fix, not a tidy-up.

## Method and source versions

- mise docs: mise.jdx.dev, fetched 2026-12-04; they describe current mise, which matches the local **mise 2026.12.2 (2026-12-03)** (observed locally). mise registry: `jdx/mise` `registry/*.toml` at commit `eb4f5c8bd` (2026-12-04), read raw via `gh api`.
- uv docs: docs.astral.sh, page footers dated 2026-12-03/04; `docs/guides/integration/pytorch.md` raw from `astral-sh/uv` main (last commit 2026-12-03). **Version mismatch:** these docs describe uv as of December 2026, while the uv on this machine's PATH is **0.11.21 (2026-06-11)** (observed locally). Where a behaviour matters, it was checked against the local binary's `--help`.
- PyTorch wheels: `https://download.pytorch.org/whl/cu128/torch/` index listing, fetched 2026-12-04.
- Snippets from the registry, the uv PyTorch guide and the uv indexes guide are verbatim from raw source files. Snippets from mise doc pages were extracted through a web-fetch tool that returns quoted passages; they are quoted as returned and should be re-checked by `research-audit` before being relied on as exact wording.

## Local observations (observed locally, 2026-12-04)

- `mise --version` → `2026.12.2 windows-x64 (2026-12-03)`.
- `uv` resolves to `C:\Users\uosmi\AppData\Local\mise\shims\uv`, but mise has **no active uv for this repo**: `mise which uv` → `uv is a mise bin however it is not currently active`. mise has uv 0.11.12, 0.12.2 and 0.13.10 installed under `AppData\Local\mise\installs\uv`, none activated by any config. The shim therefore falls through to the next `uv` on PATH (`AppData\Local\hermes\bin\uv`, 0.11.21). So the "uv via mise" today is mise's system fallback, not a mise-pinned uv. Another `uv` 0.11.12 sits at `~\.local\bin\uv`.
- `mise doctor` reports: "mise shims are shadowed by executables earlier in PATH" and lists unused shims.
- User global config `~\.config\mise\config.toml` (14 lines): `[env]` with two keys (one looks like an HF token name, one another provider key; values not read into this note), `[tools]` (ink, node, `npm:@elevenlabs/cli`, pnpm, rust), `[settings]` with `windows_default_inline_shell_args` and `windows_shim_mode = "file"`. No python, uv, ffmpeg or yt-dlp tools are pinned there. This is the "user mise TOML configuration" credential fallback AGENTS.md refers to.
- `mise settings get python.uv_venv_auto` → `false`.
- Repo: no `mise.toml`, `.tool-versions` or `.python-version`; `.venv\Scripts\python.exe` is CPython **3.13.14**.
- `uv.lock`: `name = "torch"`, `version = "2.8.0"`, `source = { registry = "https://pypi.org/simple" }`; zero occurrences of `download.pytorch.org`. This is why the installed torch is `2.8.0+cpu`.
- `mise registry`: `ffmpeg → conda:ffmpeg`, `yt-dlp → github:yt-dlp/yt-dlp`, `uv → aqua:astral-sh/uv pipx:uv`, `python → core:python`, `sops → aqua:getsops/sops`, `age → aqua:FiloSottile/age`, `pipx → aqua:pypa/pipx`. `mise registry tesseract` → error (no entry).
- `uv pip install --help` (0.11.21) lists `--torch-backend ... [env: UV_TORCH_BACKEND=] [possible values: auto, cpu, cu130, cu129, cu128, ...`. `uv sync --help` and `uv lock --help` contain no `torch-backend` (count 0).
- `download.pytorch.org/whl/cu128/torch/` lists `torch-2.8.0+cu128-cp310…cp313-win_amd64.whl`, covering the venv's Python 3.13.
- conda-forge API (`api.anaconda.org/package/conda-forge/<pkg>`): `tesseract` has 35 `win-64` files, newest 5.5.5; `ffmpeg` has `win-64` builds up to 9.1.0.
- yt-dlp latest GitHub release `2026.11.23` ships `yt-dlp.exe`, `yt-dlp_x86.exe`, `yt-dlp_arm64.exe` and `yt-dlp_win*.zip`.

## Findings

### 1. Python toolchain: mise python vs uv-managed python

**F1.1 (high).** mise can auto-activate (and optionally create) the uv project's `.venv`, but only once `uv.lock` exists and the directory is trusted. `python.uv_venv_auto` values: "`false`: off", "`source`: activate an existing virtualenv", "`create|source`: create the virtualenv with uv when it is missing, then activate it"; "Without a `uv.lock` the setting does nothing, so run `uv lock` or `uv sync` first." and "mise activates a virtualenv inside the project only when the directory that contains `uv.lock` is trusted". Source: https://mise.jdx.dev/lang/python.html (current, mise 2026.12.x). This repo already has `uv.lock`, so `"source"` would work.

**F1.2 (high), deprecation.** `uv_venv_auto = true` is deprecated: "`true` warns since mise 2026.7.0 and is removed in mise 2027.7.0. Use `"create|source"` or `"source"` instead." The settings reference adds that `true` "also exports `UV_PYTHON` set to the Python version". Sources: https://mise.jdx.dev/lang/python.html, https://mise.jdx.dev/configuration/settings.html. Older blog posts/snippets using `uv_venv_auto = true` are stale for 2026.12.2.

**F1.3 (high).** `_.python.venv` is the alternative, non-uv-project mechanism: `_.python.venv = { path = ".venv", create = true }`; "mise creates the environment with uv when uv is installed"; "A virtualenv created by uv has no `pip` (uv provides `uv pip` instead)." Source: https://mise.jdx.dev/lang/python.html. For a uv project the cookbook prefers `python.uv_venv_auto` and warns: "Use `"source"` instead if only uv should create `.venv`." Source: https://mise.jdx.dev/mise-cookbook/python.html.

**F1.4 (high), the conflict.** If both mise and uv install Pythons, uv may ignore mise's: "uv can still choose a Python it downloaded itself over the one mise installed." and "To make `uv sync` and `uv run` use mise's interpreter, set `UV_PYTHON` to its path". Source: https://mise.jdx.dev/lang/python.html. uv's own rule: "By default, the `python-preference` is set to `managed` which prefers managed Python installations over system Python installations." and an existing `.venv` "will take precedence over any Python executables on the `PATH`." Source: https://docs.astral.sh/uv/concepts/python-versions/ (dated 2026-10-14). Consequence: adding `python` to mise tools gives this project a second interpreter source with no benefit unless `UV_PYTHON` or `python-preference` is also set.

**F1.5 (medium).** `mise sync python --uv` "makes the Python versions installed by mise and by uv available to both" but "does not change `.python-version`, select the project's version, or sync packages." Source: https://mise.jdx.dev/mise-cookbook/python.html.

**F1.6 (high), Windows.** mise's Python on Windows is python-build-standalone with shims patched in: "mise installs the same precompiled python-build-standalone builds on Windows"; "The archives ship only `python.exe`, so mise adds a `python3.exe` alias next to it."; "mise adds `pip.cmd` and `pip3.cmd` wrappers that run `python -m pip`"; with shims, "run `mise reshim` after `pip install`." Source: https://mise.jdx.dev/lang/python.html. uv's managed Pythons are also python-build-standalone (not separately verified here), so mise's python adds little on this machine.

**F1.7 (high), uv as a mise tool.** Registry entry `registry/uv.toml`: `backends = ["aqua:astral-sh/uv", "pipx:uv"]`, `detect = ["uv.lock"]`. Source: https://github.com/jdx/mise/blob/main/registry/uv.toml (commit eb4f5c8bd, 2026-12-04). Pinning `uv` in a project `mise.toml` is the one Python-side thing mise clearly adds: today the repo's uv version is whatever happens to be first on PATH (observed: 0.11.21 via shim fallback, 0.11.12 elsewhere, 0.13.10 installed but inactive).

**F1.8 (medium), experimental auto-sync.** "To have mise run `uv sync` when `pyproject.toml` or `uv.lock` changes, use the experimental `mise deps`" with "keep `python.uv_venv_auto` at `"source"`, set `experimental = true` under `[settings]`". Source: https://mise.jdx.dev/mise-cookbook/python.html. Not recommended here: this project chooses extras per machine (`ocr-cpu`, `diarization`, `dev`; `gpu-ocr` at research time), and an automatic plain `uv sync` would remove extras.

### 2. System binaries on Windows

| Binary | mise registry entry | Windows supply | Confidence |
|---|---|---|---|
| ffmpeg | `backends = ["conda:ffmpeg", "asdf:mise-plugins/mise-ffmpeg"]` | conda backend supports Windows x64; asdf never on Windows | high |
| yt-dlp | `full = "github:yt-dlp/yt-dlp"`, `rename_exe = "yt-dlp"` | release ships `yt-dlp.exe` (observed); github backend | medium (asset selection on Windows not run) |
| Tesseract | **no registry entry** | `conda:tesseract` (non-registry, conda-forge has win-64 5.5.5) is a plausible route, untested | low |
| uv | `aqua:astral-sh/uv`, `pipx:uv` | aqua | high |

**F2.1 (high), ffmpeg.** `registry/ffmpeg.toml`: `backends = ["conda:ffmpeg", "asdf:mise-plugins/mise-ffmpeg"]`, `bins = ["ffmpeg", "ffplay", "ffprobe"]`. Source: https://github.com/jdx/mise/blob/main/registry/ffmpeg.toml. The conda backend page lists Windows x64 (`win-64`) and says "On Windows every command goes through a launcher." and "Each package is installed into its own conda prefix with its dependencies." Source: https://mise.jdx.dev/dev-tools/backends/conda.html. The asdf fallback is irrelevant on Windows: "mise never uses the asdf backend on Windows, whatever this setting says." Source: https://mise.jdx.dev/dev-tools/backends/.

**F2.2 (medium), yt-dlp.** `registry/yt-dlp.toml`: `full = "github:yt-dlp/yt-dlp"`, `[backends.options] rename_exe = "yt-dlp"`. Source: https://github.com/jdx/mise/blob/main/registry/yt-dlp.toml. The release ships Windows executables (observed). Project-specific caveat: `yt-dlp` is also a pip dependency of video-buddy, so a mise-pinned binary would be a *third* copy. AGENTS.md says 403s "usually mean yt-dlp needs updating"; a pinned mise version would make that update deliberate (`mise up yt-dlp`), but the Python package inside `.venv` is what the code imports, and that is updated by `uv lock --upgrade-package yt-dlp`, not mise. Check which one the code actually uses before adding it.

**F2.3 (low), Tesseract.** There is no `registry/tesseract.toml` in jdx/mise (GitHub API 404; `mise registry tesseract` errors, observed). conda-forge publishes `tesseract` for `win-64` (observed via api.anaconda.org), so `"conda:tesseract"` is a candidate, but the conda backend warns "mise solves against that one channel, so the package and all of its dependencies must come from it" and "Only the requested package's commands reach your `PATH`". Whether that conda package includes `eng.traineddata` and how pytesseract finds it was not verified. The existing `C:\Program Files\Tesseract-OCR` install remains the known-working route.

**F2.4 (medium), pipx/pypi backend.** The backends page lists `pypi` "(also `pipx:`)" and says it needs "uv or pipx, and Python". Source: https://mise.jdx.dev/dev-tools/backends/. It can install Python CLIs (e.g. `pipx:yt-dlp`) in isolated environments, but that again duplicates the in-venv package.

**F2.5 (medium), remote workers.** The same `mise.toml` could provision ffmpeg/uv on SSH GPU workers (Linux conda/aqua backends). Native requirements stay host-side: "Native requirements such as a compatible libc or GPU driver still come from the host." Source: https://mise.jdx.dev/dev-tools/backends/conda.html. Worker provisioning is outside this note's verification.

### 3. Environment and secrets

**F3.1 (high).** `_.file` loads dotenv files relative to the config root and silently skips a missing one: "A path that matches no file is skipped without an error, so `_.file` can point at an optional, untracked `.env`." Source: https://mise.jdx.dev/environments/. So `_.file = ".env.local"` in a committed `mise.toml` would reproduce the current lookup without failing on machines that lack the file. Linked worktrees would not find the primary checkout's `.env.local` this way (path is relative to the worktree's config root); AGENTS.md's worktree fallback would still be needed.

**F3.2 (high), redaction is output-only.** `redact = true` on `_.file`/`_.source`: "Mark every loaded value as sensitive". On the secrets page: "Redaction replaces sensitive values with `[redacted]` in output that mise captures." and "It does not encrypt anything, and the programs mise starts still receive the real values." Not redacted: tasks with `raw = true` or `interactive = true`, and "the output of `mise exec`"; and `mise env` prints real values. Sources: https://mise.jdx.dev/environments/, https://mise.jdx.dev/environments/secrets/.

**Implication for AGENTS.md's rule** ("Keep values out of command arguments, output, tracked files and reports"): mise preserves "out of command arguments" (values arrive as env vars) and "out of tracked files" (if `.env.local` stays git-ignored). It does *not* guarantee "out of output": `mise env`, `mise exec`, raw/interactive tasks and anything the child process prints are unredacted. Agents must never run `mise env` / `mise env --json` in this repo once secrets load through it.

**F3.3 (high), sops/age.** Committed encrypted secrets are supported: "An encrypted `.env.json`, `.env.yaml` or `.env.toml`" via SOPS, or "Encrypted values in `mise.toml`" via age; "mise decrypts them whenever it loads the config; your shell, tasks, and `mise env` then see plaintext." "age values (experimental)"; "age values are redacted by default"; SOPS values need `redact = true`. The page recommends "fnox (experimental, recommended)", requiring "fnox 1.39.0 or newer". Source: https://mise.jdx.dev/environments/secrets/. The page says nothing about Windows. For a single-user local repo with a git-ignored `.env.local`, encryption adds key management without a clear gain.

**F3.4 (high), shims do not export `[env]`.** "Shims cover the tools themselves. They do not set [env] variables in your shell." and "Reading an [env] variable in your shell works only under mise activate". Source: https://mise.jdx.dev/dev-tools/shims.html. With this machine's shim-only setup, `[env]` values would reach a tool started *through a shim* (e.g. `uv`) or `mise run`/`mise exec`, but not `python` or other non-shimmed commands in the shell.

**F3.5 (medium), safe mode.** "In safe mode (`MISE_SAFE=1`), mise ignores `[env]` and env directives from project config"; `MISE_NO_ENV=1` skips env directives everywhere. Source: https://mise.jdx.dev/environments/. Useful as an escape hatch when an agent must run without secrets.

### 4. Tasks

**F4.1 (high), Windows shell default is `cmd /c`.** `windows_default_inline_shell_args`: "Shell and arguments that run inline scripts on Windows, such as a task's `run`, hooks and `postinstall`." Default "cmd /c". TOML tasks: "The default on Windows is `cmd /c`. Set `shell` to run a task's commands with another shell", plus "`run_windows` replaces `run` on Windows". Sources: https://mise.jdx.dev/configuration/settings.html, https://mise.jdx.dev/tasks/toml-tasks.html. The user's global config overrides this setting (observed: the key is present), so tasks would run under a different shell on this machine than on a default install; a project task that must be portable should set `shell` explicitly or keep `run` to a single `uv run ...` command that is identical in cmd, pwsh and bash.

**F4.2 (high), file tasks on Windows.** "Windows has no execute bit. A file there is a task if its extension is listed in `windows_executable_extensions`, such as `.cmd` or `.ps1`, or if it starts with a shebang." Default extensions `["exe", "bat", "cmd", "com", "ps1", "vbs"]`. "mise runs a `#!/usr/bin/env pwsh` task from a temporary `.ps1` copy". `windows_powershell_no_profile` default `true`. Sources: https://mise.jdx.dev/tasks/file-tasks.html, https://mise.jdx.dev/configuration/settings.html.

**F4.3 (high), env in tasks and redaction.** "Project-wide environment variables from `[env]` reach every task." and tasks run "from the config root by default". Source: https://mise.jdx.dev/tasks/toml-tasks.html. Task output is redacted (F3.2), which makes `mise run` a slightly safer wrapper for credentialed CLI calls than raw `uv run`, though the child still sees real values.

**F4.4 (medium), fit.** Tasks complement rather than replace the CLI contract: AGENTS.md mandates `uv run video-buddy --json ...`; a task like `mise run ingest -- <url>` would only wrap it. The clearer wins are `test`, `lint`, `precommit`, and a `sync` task that encodes the right extras (now `uv sync --extra dev --extra diarization`; `--extra gpu-ocr` at research time). `sources`/`outputs` skipping ("mise skips the task while its outputs are up to date") is of little use for these.

### 5. CUDA torch (RTX 5070, cu128): uv's job, not mise's

> **Superseded for the app (2026-12-05).** The app lock no longer contains torch (see Update). These findings still hold for any uv worker project that needs CUDA torch on Windows. Applying them on 2026-12-04 to 2026-12-05 confirmed F5.2: an explicit cu130 index with `sys_platform == 'win32'` sources gave torch 2.12.1+cu130 with CUDA available on the RTX 5070. It also showed that `torch` must be a direct dependency (Couldn't verify #1).

**F5.1 (high), root cause.** "PyTorch would be installed from PyPI, which hosts CPU-only wheels for Windows and macOS, and GPU-accelerated wheels on Linux". Source: `docs/guides/integration/pytorch.md`, https://docs.astral.sh/uv/guides/integration/pytorch/ (main, 2026-12-03). Matches the observed `uv.lock` (torch 2.8.0 from `pypi.org/simple`).

**F5.2 (high), lockfile-compatible fix.** An explicit index plus sources:
```toml
[[tool.uv.index]]
name = "pytorch-cu128"
url = "https://download.pytorch.org/whl/cu128"
explicit = true
```
"An index can be marked as `explicit = true` to prevent packages from being installed from that index unless explicitly pinned to it." Source: https://docs.astral.sh/uv/concepts/indexes/ (2026-12-04). The guide gates by platform: "we gate on `sys_platform` to instruct uv to use the PyTorch index on Linux and Windows", e.g. `{ index = "pytorch-cu128", marker = "sys_platform == 'linux' or sys_platform == 'win32'" }`. These examples are for "uv's project interface (`uv lock`, `uv sync`, `uv run`, etc.)", so the choice is recorded in `uv.lock`. Feature floor: "Some of the features outlined in this guide require uv version 0.5.3 or later." Local 0.11.21 is well above. cu128 Windows wheels for torch 2.8.0 exist for cp310 to cp313 (observed), matching `requires-python >=3.10` and the 3.13 venv, and consistent with `local-tts-runtime-eligibility.md` (torch 2.8.0 cu128 for the RTX 5070; not repeated here).

**F5.3 (high), cpu vs CUDA variants as extras.** The guide's pattern: two extras plus `[tool.uv] conflicts = [[{ extra = "cpu" }, { extra = "cu130" }]]` and sources keyed by `extra =`, selected "(e.g., `uv sync --extra cpu` vs. `uv sync --extra cu130`)". Source: uv PyTorch guide. Note the current guide's examples use torch 2.11 / cu130; cu128 is a listed backend and the pattern is identical.

**F5.4 (high), `--torch-backend` is `uv pip` only.** "uv supports automatic selection of the appropriate PyTorch index via the `--torch-backend=auto` command-line argument (or the `UV_TORCH_BACKEND=auto` environment variable)"; "When enabled, uv will query for the installed CUDA driver, AMD GPU versions, and Intel GPU presence, then use the most-compatible PyTorch index"; "At present, `--torch-backend` is only available in the `uv pip` interface." Source: uv PyTorch guide. Confirmed locally: present in `uv pip install --help` (0.11.21, with `cu128` among values), absent from `uv sync --help` and `uv lock --help`. So setting `UV_TORCH_BACKEND` in mise `[env]` would **not** affect `uv sync`; and a `uv pip install` into the project venv would be undone by the next `uv sync`, which reinstalls the locked CPU torch.

**F5.5 (high), mise's only role.** mise could at most set env vars or pin uv. Nothing in mise's Python or backend docs offers PyTorch index selection, and the conda backend explicitly leaves GPU drivers to the host (F2.5).

### 6. Lockfiles

**F6.1 (high).** "`mise.lock` records the exact versions that the requests in `mise.toml` resolved to", with "A URL per platform and a checksum where the release provides one or mise can compute it" for aqua/github, URL+checksum+dependencies for conda, and URL+checksum for core tools. "`mise.lock` covers tools, not your application's dependencies," so `uv.lock` remains required. Enable with `[settings] lockfile = true`; `mise lock --platform linux-x64,...` adds platforms; `mise install --locked` installs exactly what is recorded. Source: https://mise.jdx.dev/dev-tools/mise-lock.html. The settings reference: unset means "read and update lockfiles that exist, but create none". Source: https://mise.jdx.dev/configuration/settings.html.

**F6.2 (medium).** For `pipx:`/`pypi:` tools mise writes a sidecar `uv.lock` under `.mise/locks/` "when uv 0.12.10 or newer is installed". Source: https://mise.jdx.dev/dev-tools/mise-lock.html. **Version flag:** the uv on PATH here is 0.11.21, below that floor; the mise-installed 0.13.10 would satisfy it only if active.

### 7. Windows gotchas and failure modes

- **G1 (high), silent shim fallback.** "Otherwise it runs the next executable with the same name on `PATH`." / "the shim can silently run an unrelated system binary." `not_found_system_fallback` defaults to `true`. Source: https://mise.jdx.dev/dev-tools/shims.html, settings reference. This is exactly what happens to `uv` here today (observed). Setting it to `false` would make the current setup error until uv is pinned.
- **G2 (high), shim mode.** `windows_shim_mode` default `exe` ("works in every shell, with package managers and with `where.exe`"); `file` "write a `.cmd` batch file, plus an extensionless script for Git Bash and Cygwin". Source: settings reference. This machine uses `file` (observed), so `uv` resolves to `uv.cmd` in cmd/pwsh and a bash script in Git Bash: a batch wrapper adds argument-quoting and Ctrl-C behaviour differences relative to a real `.exe` (general cmd behaviour, not verified against mise docs).
- **G3 (high), shim cost.** "Shims resolve the environment each time a command runs, so a loop that calls a shim pays that cost on every call." Fix: "Run it as `mise exec -- bash benchmark.sh` to resolve the environment once." Source: https://mise.jdx.dev/dev-tools/shims.html. Relevant to digest batches that shell out to `yt-dlp`/`ffmpeg` per video if those become mise shims.
- **G4 (high), GUI/editor processes.** "On Windows, editors and other GUI programs do not read $PROFILE." Source: shims page. Activation via `mise activate pwsh` in `$PROFILE` won't reach VS Code tasks or agent harness processes; those see only shims and the user `Path`.
- **G5 (high), `.venv` auto-activation surprise.** "In a shell with mise activated, `python` resolves to `.venv/bin/python` at the next prompt." Source: cookbook. Combined with F1.4, a mise-pinned `python` plus uv-created `.venv` gives two interpreters with different packages; `python -m video_buddy` would silently use whichever activation won.
- **G6 (medium), extras drift.** `uv_venv_auto = "create|source"` creates a bare `.venv` if missing; experimental `mise deps` runs `uv sync` on change; both can produce an environment without the extras a machine needs (`ocr-cpu`, `diarization`, `dev`). Prefer `"source"`.
- **G8 (high, observed 2026-12-05), lockfile revision downgrade.** An older uv rewrites a newer lockfile's `revision` (5 → 3 with 0.11.21) on `uv lock`. With the shim falling back to whatever uv is on PATH (G1), the lock format depends on which machine or harness ran the command.
- **G7 (medium), trust.** Project `mise.toml` must be trusted (`mise trust`) before `[env]`/venv activation apply (F1.1); untrusted configs fail closed, which can look like "credentials missing".

## Couldn't verify

- **Whether `[tool.uv.sources]` index pinning applies to a *transitive* `torch`** (here pulled by `easyocr`, not a direct dependency). Tried: uv indexes, dependencies and PyTorch guides (page text and raw markdown grep for "transitive"/"direct"); a web search. All uv examples list `torch` in the project's own dependencies; no page states the transitive rule. Safe route: add `torch` (and `torchvision`, which easyocr also needs) explicitly to the `gpu-ocr` extra, then confirm with `uv lock` that `uv.lock` shows `source = { registry = "https://download.pytorch.org/whl/cu128" }` for torch. *(2026-12-05: the safe route was taken and worked; the transitive rule itself remains untested. Moot for the app now that torch is gone.)*
- **`conda:tesseract` on Windows actually working with pytesseract** (bundled tessdata, launcher-wrapped binary path discovery). Only package availability was observed.
- **yt-dlp github backend picks `yt-dlp.exe` on Windows** (no install run, by instruction).
- **`redactions` top-level setting exact text**: only the secrets page's description ("a top-level `redactions` array with `*` wildcards") was obtained; the settings reference section was not reached.
- **uv-managed Python on Windows being python-build-standalone**: asserted from general knowledge, not quoted.
- **Whether `uv` 0.11.21 vs current docs differ for `tool.uv.conflicts`/`explicit` indexes**: docs are main-branch (Dec 2026); the features predate 0.11 per the "0.5.3 or later" note, but per-feature version history was not checked.

## Prior art for this project (options to accept or reject)

### What only uv can do
- Select CUDA torch for `uv sync`/`uv.lock` (F5.2–F5.4); now relevant to GPU worker projects only.
- Lock Python dependencies (`uv.lock`), choose extras, create `.venv`.
- Update the in-venv `yt-dlp` package.

### What mise can do
- Pin uv, ffmpeg, yt-dlp binary (and maybe Tesseract) per project, with `mise.lock` checksums.
- Load `.env.local` privately into tasks and shimmed tools, with task-output redaction.
- Named tasks for test/lint/sync.
- Activate the existing `.venv` (`python.uv_venv_auto = "source"`).

### Option A: uv-only torch fix (superseded for the app)

*Status 2026-12-05:* applied, then dropped when the app moved to CPU RapidOCR (see Update). Keep as the starting point for a GPU worker project that needs CUDA torch on Windows. Linux PyPI torch already ships CUDA builds, so gate the index on `sys_platform == 'win32'` only, and use the current CUDA index (cu130 for torch 2.12 at the time of the update).

Tradeoffs: fixes GPU OCR on Windows/Linux and records it in `uv.lock`; adds a second index; macOS falls back to PyPI CPU torch via the marker; pins torch to what cu128 publishes. Sketch (to verify, F5.2 and Couldn't verify #1):

```toml
[project.optional-dependencies]
gpu-ocr = ["easyocr>=1.7", "torch==2.8.0", "torchvision==0.23.0"]

[[tool.uv.index]]
name = "pytorch-cu128"
url = "https://download.pytorch.org/whl/cu128"
explicit = true

[tool.uv.sources]
torch = [{ index = "pytorch-cu128", marker = "sys_platform == 'linux' or sys_platform == 'win32'" }]
torchvision = [{ index = "pytorch-cu128", marker = "sys_platform == 'linux' or sys_platform == 'win32'" }]
```

Variant A2: separate `cpu` and `cu128` extras with `[tool.uv] conflicts` (F5.3), if CPU-only machines or workers must avoid the ~GB CUDA wheels. More extras to remember; `uv sync --extra gpu-ocr --extra cu128`.

Not recommended: `UV_TORCH_BACKEND`/`--torch-backend` for the project venv (pip-interface only; next `uv sync` reverts it).

### Option B: minimal project `mise.toml`

Tradeoffs: pins uv (ends the shim-fallback ambiguity, G1, and the lockfile revision downgrade, G8) and gives tasks plus private env loading; costs a new config file, `mise trust` per checkout, and agents must avoid `mise env`/`mise exec` output with secrets. Does not pin Python (uv keeps ownership, F1.4).

```toml
[tools]
uv = "0.13"            # or the version the team standardises on
# ffmpeg = "8"         # conda backend; only if replacing the winget install
# yt-dlp = "latest"    # github backend; duplicates the pip package (F2.2)

[env]
_.file = { path = ".env.local", redact = true }

[settings]
python.uv_venv_auto = "source"   # activate the uv venv; never create it with no extras
lockfile = true                  # mise.lock for tool checksums; uv.lock stays authoritative

[tasks.test]
run = "uv run pytest"
[tasks.lint]
run = "uv run ruff check ."
[tasks.precommit]
# pre-commit is in the `dev` extra
run = "uv run pre-commit run --files"
[tasks.sync]
run = "uv sync --extra dev --extra diarization"
```

Single-command `run` lines keep behaviour identical across `cmd /c` (default), the user's overridden global shell, and pwsh (F4.1). If adopted, AGENTS.md's credential section would need a line forbidding `mise env` and noting that redaction is output-only (F3.2).

### Option C: keep the status quo, document only

Tradeoffs: zero new tooling; keeps winget ffmpeg/yt-dlp and the system Tesseract; uv version stays whatever is first on PATH. Cheapest; leaves G1 (silent uv fallback) and G8 (lockfile revision downgrade) in place.

### Option D: mise for remote workers only

Use a worker-side `mise.toml` (+ `mise.lock` with `mise lock --platform linux-x64`) to provision uv/ffmpeg identically on SSH GPU hosts. Tradeoffs: reproducible worker toolchains; not verified against the current `backends deploy` flow; GPU drivers/CUDA remain host-provided (F2.5).
