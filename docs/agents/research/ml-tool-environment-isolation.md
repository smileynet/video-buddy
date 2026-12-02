# ML tool environment isolation

Checked **2 December 2026**. Question: how can each ML tool (whisperx, EasyOCR, CrisperWhisper, and possibly yt-dlp) run with its own current, correct dependencies, instead of sharing one universal `uv.lock`? Options compared: uv workspaces, separate uv projects, local worker venvs, PEP 723 scripts, `uv tool`, pixi/conda, mise and containers.

Read alongside [ticket 57](../../../.tickets/57-bump-yt-dlp.md) (stale lock, `conflicts` proposal) and [ADR 0010](../../adr/0010-whisper-core-gpu-ocr-optional.md). Nothing in the repo was changed except this file. All experiments ran under the session scratchpad with an isolated `UV_CACHE_DIR`. No uv command ran inside the repo.

**Source versions.** Installed uv is **0.13.10** (`uv --version` → `uv 0.13.10 (x86_64-unknown-linux-musl)`; GitHub release published 2026-11-24T21:15:44Z). uv docs are quoted from the `docs/` tree at git tag `0.13.10` (`gh api repos/astral-sh/uv/contents/docs/...?ref=0.13.10`), unless marked as the live site. The live site (docs.astral.sh, footers dated 1 December 2026 / 14 October 2026) already refers to `uv_build>=0.13.12`, so it is **newer than the installed binary**. pixi docs come from `prefix-dev/pixi` `main` (latest release v0.85.0, published 2026-11-25). Installed mise is 2026.8.4 (2026-08-11), and mise warns that 2026.12.0 is available. Its docs are the live site, which is **newer than installed**.

## Repo facts the options must fit

**High, observed.** The base app is torch-free. In `uv.lock`, only `easyocr` and `torchvision` depend on `torch`. `faster-whisper` depends on `huggingface-hub` but not torch. Locked deps: `[{'name': 'av'}, {'name': 'ctranslate2'}, {'name': 'huggingface-hub'}, ... {'name': 'tokenizers'}, {'name': 'tqdm'}]` (parsed from `/home/sam/code/video-buddy/uv.lock`, last changed in commit 5db5603, 2026-05-17). So the HF-hub conflict reaches the base install too: whisperx's cap applies to faster-whisper's hub.

**High, observed.** `uv.lock` does not contain `whisperx` at all (no `name = "whisperx"` entry), but `pyproject.toml` declares `whisperx = ["whisperx>=3.8.4"]`. The lock pins `torch` `version = "2.12.0"` with `nvidia-cudnn-cu13`. The live `.venv` has `torch-2.8.0.dist-info`, whose METADATA has `Requires-Dist: nvidia-cuda-runtime-cu12==12.8.90`. It also has `huggingface_hub-1.15.0.dist-info` and `yt_dlp-2026.3.17.dist-info`. The venv is off-lock, as ticket 57 says: "The local `.venv` is already off-lock: it has torch 2.8 / triton 3.4, where the lock pins torch 2.12 cu13."

**High, PyPI JSON API, fetched 2026-12-02.** The latest whisperx release on PyPI is 3.8.6 (uploaded 2026-05-25). It pins `'huggingface-hub<1.0.0', 'torch~=2.8.0', 'torchaudio~=2.8.0', 'torchvision~=0.23.0'` and `'transformers>=4.48.0'`, with `requires_python` `<3.14,>=3.10`.
**Version mismatch:** whisperx `main` `pyproject.toml` (version `"3.8.7rc1"`) lists `huggingface-hub>=0.28.1` and drops the `<1.0.0` cap, but still pins `torch~=2.8.0` ([raw pyproject](https://raw.githubusercontent.com/m-bain/whisperX/main/pyproject.toml), fetched 2026-12-02). So the HF cap may lift in the next release, but torch 2.8 stays.
The brief's "transformers 4.57" is a resolver outcome, not a whisperx pin. transformers 4.57.6 itself requires `'huggingface-hub<1.0,>=0.34.0'` (PyPI JSON), so an un-capped whisperx would still drag hub below 1.0 if the resolver picks transformers 4.x.

**High, PyPI JSON / requirements.txt.** EasyOCR 1.7.2 (uploaded 2024-09-24) requires `'torch', 'torchvision>=0.5'` with no upper bound ([requirements.txt](https://raw.githubusercontent.com/JaidedAI/EasyOCR/master/requirements.txt): `torch` / `torchvision>=0.5`). It therefore floats to the newest torch: PyPI torch is 2.15.0 (2026-10-28, `requires_python >=3.11`).

**High, observed.** yt-dlp is used as a **library**, not a CLI. `import yt_dlp` / `yt_dlp.YoutubeDL(ydl_opts)` appears in `src/video_buddy/fetch/youtube.py:15,138`, `src/video_buddy/transcribe/pipeline.py:33,44` and `src/video_buddy/frames/capture.py:38,52`. The latest PyPI yt-dlp is 2026.11.23 with `requires_python >=3.11`. The project has `requires-python = ">=3.10"`.

**High, observed.** The existing worker contract is `<python> <worker.py> <input> --output <json>`, or a directory of frames that the worker reads before writing `results.json` back. Interpreters are found by path. `SshBackendConfig.remote_python` defaults to `f"{self.worker_root}/.venv/bin/python3"`, and `remote_crisperwhisper_python` to `f"{self.worker_root}/.venvs/crisperwhisper/bin/python3"` (`src/video_buddy/compute/ssh.py`). `build_registry` skips every entry where `entry.get("type") != "ssh"` (`src/video_buddy/compute/registry.py`). Both defaults are POSIX `bin/` paths: a Windows remote must override `python` (inference: Windows venvs use `Scripts\python.exe`).

**High, observed.** Machine: `NVIDIA GeForce RTX 3070, 580.178.04, 8192 MiB` (`nvidia-smi`). `NVIDIA Container Toolkit CLI version 1.20.2`, `docker` and `podman` are installed. pixi, conda, mamba and micromamba are not on PATH. Disk: `/` is ext4 with 1.4 TB free. The uv cache at `/home/sam/.cache/uv` is 16G, and the repo `.venv` is 7.4G (torch 1.7G + nvidia 4.1G).

## 1. uv workspaces vs separate uv projects

**High.** A workspace has one lock. "the workspace shares a single lockfile, ensuring that the workspace operates with a consistent set of dependencies." (uv docs `concepts/projects/workspaces.md` @0.13.10, l.11–12)

**High.** uv's own docs advise against workspaces for this case. "Workspaces are _not_ suited for cases in which members have conflicting requirements, or desire a separate virtual environment for each member. In this case, path dependencies are often preferable." (same file, l.177–178). The trade-off: "with the downside that `uv run --package` is no longer available; instead, commands must be run from the relevant package directory" (l.199–200). Also: "uv's workspaces enforce a single `requires-python` for the entire workspace" (l.202).

**High.** Conflicts *can* be declared across members. "Similarly, conflicts can be declared across workspace members." (`concepts/resolution.md` @0.13.10, l.688–689) The docs example uses `{ package = "member1", extra = "extra1" }` (l.716).

**High, observed experiment (uv 0.13.10).** I built a toy workspace with member `a` (`packaging==23.2`) and member `b` (`packaging==24.1`):
- Without conflicts, `uv lock` printed `error: No solution found when resolving dependencies` / `Because a depends on packaging==23.2 and b depends on packaging==24.1, we can conclude that a and b are incompatible.`
- With `conflicts = [[{ package = "a" }, { package = "b" }]]`, the lock resolved. It printed `warning: Declaring conflicts for packages (\`package = ...\`) is experimental and may change without warning. Pass \`--preview-features package-conflicts\` to disable this warning.` The lock then held both `packaging` 23.2 and 24.1.
- `uv sync --all-packages` failed: `error: Package \`a\` and package \`b\` are incompatible with the declared conflicts: {a, b}`.
- `uv sync --package a` and then `uv run --package b ...` share the **one** workspace `.venv`. The second command printed `Uninstalled 1 package ... Installed 2 packages` and swapped 23.2 for 24.1. Alternating engines therefore thrashes a shared environment; for torch stacks that means gigabytes of relinking on each switch. The only way around it is a per-member `UV_PROJECT_ENVIRONMENT`, and the docs warn against sharing that across projects (see section 2).

**Docs vs binary mismatch (flag).** The 0.13.10 docs present member-level conflicts without a preview marker. The 0.13.10 binary labels whole-package (`package = ...` without `extra`) conflicts experimental. I did not find this in the 0.13.x CHANGELOG (`grep` for "package-conflicts" found nothing).

**High, observed experiment.** Separate projects each get their own lock and `.venv`, and `--project` works from any cwd. From `/tmp`, `uv run --project <scratch>/proj/workers/ocr python <...>/worker.py` printed `{"packaging": "24.1", "exe": ".../proj/workers/ocr/.venv/bin/python"}`. The worker directory then contained `pyproject.toml uv.lock worker.py` (plus `.venv`). The "must run from the package directory" caveat above is therefore softened by `--project`.

**Verdict, inference (high).** Workspaces solve "several packages, one consistent set". This repo needs "several *inconsistent* sets", so separate uv projects per worker (each with `[tool.uv] package = false`, its own `uv.lock` and its own `.venv`) are the fit. A workspace with experimental package-conflicts plus one shared venv is worse on every axis that matters here.

## 2. Local isolated worker venvs, `--project`, PEP 723 scripts

**High, uv docs.** The project venv location can be redirected, but not shared. "If an absolute path is provided and the setting is used across multiple projects, the environment will be overwritten by invocations in each project. This setting is only recommended for use for a single project in CI or Docker images." (`concepts/projects/config.md` @0.13.10, l.186–188)

**High, uv docs.** `uv run` keeps envs in sync with the lock: "Prior to every `uv run` invocation, uv will verify that the lockfile is up-to-date with the `pyproject.toml`" (live `guides/projects`, dated 1 Dec 2026). Ticket 57 records the gotcha this causes: "`uv run` without `--frozen` under uv 0.13.10 also re-resolves the whole lock (revision 3 → 5)". Worker invocations should therefore pass `--frozen` or `--locked`.

**High, uv docs + observed.** PEP 723 scripts can be locked. "scripts must be explicitly locked using `uv lock`" and "Running `uv lock --script` will create a `.lock` file adjacent to the script (e.g., `example.py.lock`)" (`guides/scripts.md` @0.13.10, l.277–283). Reproducibility: "uv supports an `exclude-newer` field in the `tool.uv` section" (l.294).
Observed: `uv add --script s.py "packaging==23.2"` then `uv lock --script s.py` produced `s.py.lock` (`version = 1` / `revision = 5`). `uv run --locked --script s.py` ran from `.../cache/environments-v2/s-8d6181f00266996b/bin/python`, the **same path on two consecutive runs**. The script env lives in the uv **cache**, so it is reused, but it is cache-resident.

**Medium, inference.** Single-file PEP 723 workers fit light tools. For torch-heavy engines, a project directory (pyproject + uv.lock + `.venv`) is safer, because its venv is not cache-resident. Compare the tool-env warning in section 3: cache-held envs are "treated as disposable".

**High, uv CLI help 0.13.10.** CUDA variant selection within one project is per-index, not automatic for `uv sync`. `uv help pip install` documents `--torch-backend` ("The `auto` mode will attempt to detect the appropriate PyTorch index based on the currently installed CUDA drivers." / "This option is in preview and may change in any future release."), but `uv help sync` has no `--torch-backend` (grep empty). The docs agree: "uv supports automatic selection of the appropriate PyTorch index via the `--torch-backend=auto` command-line argument (or the `UV_TORCH_BACKEND=auto` environment variable)" with the example `uv pip install torch --torch-backend=auto` (`guides/integration/pytorch.md` @0.13.10, l.503–511). For locked projects, use explicit indexes: "We recommend the use of `explicit = true` to ensure that the index is _only_ used for `torch`" (l.127). The PyPI default is "GPU-accelerated wheels on Linux (targeting CUDA 13.0, as of PyTorch 2.11.0)" (l.40).
Inference: an EasyOCR worker on torch ≥2.11 from plain PyPI gets cu13. A whisperx worker on torch 2.8 gets cu12.8 (observed in the `.venv` METADATA above). Driver 580 runs both.

## 3. `uv tool` / mise for yt-dlp

**High, uv docs.** Tool envs are isolated: "tools are always run isolated from the project" (`concepts/tools.md` @0.13.10, l.277). `uvx` envs are cache-held: "a virtual environment is stored in the uv cache directory and is treated as disposable, i.e., if you run `uv cache clean` the environment will be deleted" (l.33–34). `uv tool install` envs persist: "The environment will not be removed unless the tool is uninstalled." (l.39–40) Upgrades keep the install-time constraints: "Tool upgrades will respect the version constraints provided when installing the tool." (l.134)

**Medium.** No lockfile is documented for `uv tool install`. Reproducibility then rests on the version pin plus `--exclude-newer`, which `uv help tool install` lists ("Limit candidate packages to those that were uploaded prior to the given date."). See "Couldn't verify".

**High, mise docs (live; newer than installed 2026.8.4).** The mise PyPI backend "installs Python command-line applications from PyPI or a Git repository, each into its own virtual environment" and "It installs with uv, or with pipx when uv is not available." It also states "`pipx:` is another name for this backend". Config: `"pypi:black" = "latest"`. Locking: "With uv 0.12.10 or newer, `mise lock` records each tool's full dependency graph" and "mise installs it with `uv sync --frozen`." ([mise PyPI backend](https://mise.jdx.dev/dev-tools/backends/pypi.html); the old `pipx.html` redirects there.) **Version mismatch:** I did not check whether mise 2026.8.4 has the dependency-graph lock feature.

**High, yt-dlp README (master, fetched 2026-12-02).** On cadence: "`stable` is the default channel, which offers releases published on a (mostly) monthly schedule." The README also warns once a release is old: "When running a yt-dlp version that is older than 90 days, you will see a warning message". Runtime requirements: "`ffmpeg`, `ffprobe`, `yt-dlp-ejs` and a supported JavaScript runtime/engine are highly recommended", and "Python versions 3.11+ (CPython and PyPy) are supported." ([README](https://raw.githubusercontent.com/yt-dlp/yt-dlp/master/README.md))

**High, inference from observed imports.** A uv tool or mise tool env for yt-dlp only helps **CLI** use: the app does `import yt_dlp` in three modules, and a tool env is not importable from the app venv. yt-dlp has no torch/HF deps (PyPI `requires_dist` filter empty). So it never conflicts with the ML stacks. Its real problem was the stale lock, not a conflict (ticket 57: "`uv.lock` has been stale since 943f0dd. The `whisperx` extra was never locked"). Once whisperx leaves the app lock, `uv lock --upgrade-package yt-dlp` bumps it alone. That is the cheapest fix. Making yt-dlp a tool would also mean rewriting three call sites to use the subprocess/JSON CLI (`-J`).

**Medium, inference.** One real cost of keeping yt-dlp in the app lock: yt-dlp ≥2026.11.23 needs Python ≥3.11, and the project still declares `>=3.10` (ticket 57's follow-up: "raise `requires-python` to >=3.11").

## 4. pixi / conda / micromamba

**High, pixi docs (main).** Multiple environments come from features: "**Multiple system requirements within one workspace**, e.g. a `cuda` environment and a `cpu` environment." (`docs/workspace/multi_environment.md` l.9). A design goal states: "**Single environment Activation**: The design should allow only one environment to be active at any given time" (l.21). Solve groups force agreement only when asked: "These dependencies will then be the same version in all environments that have the same solve group." (`docs/reference/pixi_manifest.md` l.1462)

**High, pixi docs.** There is one lock file for all environments and platforms. "During the creation of the lock file, Pixi resolves the packages - for all environments and platforms listed in the manifest." (`docs/workspace/lock_file.md` l.23). `--frozen` / `--locked` mirror uv (l.56–57).

**Medium, inference.** Environments outside a shared solve-group can hold different versions of the same package (whisperx torch 2.8 vs EasyOCR torch 2.15) in one `pixi.lock`. This is implied by the solve-group text; I did not test it (pixi is not installed).

**High, pixi docs.** On CUDA via conda-forge: "CUDA builds of PyTorch depend on the `__cuda` virtual package" and "you can depend on the `cuda-version` package, which constrains the version of the `__cuda` virtual package" (`docs/python/pytorch.md` l.11, 42–43). `[system-requirements]` is deprecated ("Declare these constraints directly on `[workspace].platforms` instead"; `docs/workspace/system_requirements.md`). Mixing is a known failure mode: "our resolving is a two step process, first resolve the Conda packages and then the PyPI packages. Thus this can not succeed if we require a Conda package to depend on a PyPI package." (`pytorch.md` l.106–107). Cache: "This cache folder is shared between all Pixi workspaces and globally installed tools." and "`uv-cache`: Contains the `uv` cache." (`docs/workspace/environment.md` l.168, 185). pixi's PyPI side *is* uv.

**High, anaconda.org API (2026-12-02).** conda-forge coverage is uneven:
- `pytorch` 2.15.0 (modified 2026-12-01)
- `easyocr` 1.7.2
- `yt-dlp` 2026.10.26 (behind PyPI's 2026.11.23)
- `whisperx`, `faster-whisper`, `ctranslate2` and `pyannote.audio` all return `could not be found`

So the whisperx stack would be PyPI-in-pixi anyway, which the pixi docs say means torch must come from PyPI too.

**Verdict, inference (medium).** pixi gives the right shape (named envs, one lock, tasks), but it adds a second package manager and a conda solver for no gain here. Every ML engine in this repo is PyPI-native, and the CrisperWhisper remotes already use uv venvs. conda, mamba and micromamba bring the same conda-forge trade-off without pixi's lock/task layer. Reconsider only if an engine needs conda-only native deps.

## 5. mise (complement)

**High, mise docs.** mise covers the user's tool pins (e.g. a `uv` version), CLI tools via `pypi:` (uv-backed, own venv per tool) and lock recording (see section 3). Ticket 57 already records two gotchas: a project `mise.toml` "would need `mise trust` in every new worktree", and `UV_LOCKED` in mise env "an empty value fails to parse, it collides with UV_FROZEN, and it blocks `uv add`".

**Inference.** mise fits pinning `uv` itself (so worker locks are written by a known uv), `pypi:yt-dlp` for manual CLI use, and tasks such as `sync-workers`. It does not replace per-engine uv projects, because the app must call those engines with a JSON contract.

## 6. Containers (brief)

**High, observed (Docker Hub API, 2026-12-02).** Compressed image sizes:
- `pytorch/pytorch:2.15.0-cuda13.2-cudnn9-runtime`: 3.06 GiB
- `2.15.0-cuda13.2-cudnn9-devel`: 12.9 GiB
- `2.14.1-cuda12.6-cudnn9-runtime`: 3.69 GiB

The NVIDIA Container Toolkit 1.20.2 is already installed. **Inference (medium):** one image per engine duplicates CUDA userland per image, needs GPU passthrough set up for both docker and podman, and doubles the work on the Windows remotes. It also gains nothing over uv venvs on an 8 GB single-GPU desktop. It is reasonable only as a later packaging for remote boxes.

## Disk cost: does uv dedupe across venvs?

**High, uv CLI help 0.13.10.** `--link-mode` "Defaults to `clone` (also known as Copy-on-Write) on macOS and Linux, and `hardlink` on Windows." Cache docs: "For best performance, locate the cache directory on the same file system as the Python environment uv is operating on. Otherwise, uv cannot link files from the cache into the environment and must fall back to slower copy operations." (`concepts/cache.md` @0.13.10 l.208–210)

**High, observed experiment (tmpfs scratch, isolated cache).** I installed `six==1.16.0` into two venvs with the default link mode. Both venvs' `six.py` and the cache archive copy showed `inode=8899255 links=3`. uv's debug log said `Failed to reflink ... Not supported (os error 95), falling back`, and the shared inode shows the fallback was a hardlink. With `--link-mode copy`: `inode=8899346 links=1`.

**High, observed on the real ext4 disk.** In the repo `.venv`, `torch/lib/libtorch_cuda.so` shows `links=2 size=1015364433`, so it is hardlinked to `~/.cache/uv`.

**Inference (high).** N worker venvs on the **same** torch wheel cost about one copy. **Different** torch/CUDA builds (whisperx's 2.8 cu12 and EasyOCR's newer cu13) are different files, and each costs its full size (about 5.8 GB for torch + nvidia in the current venv). Deleting the cache does not free hardlinked bytes still used by venvs. A cache on another filesystem silently turns every install into a copy.

## Couldn't verify

- **Lockfile for `uv tool install`.** I grepped `concepts/tools.md` @0.13.10 for "lock" and found no lock mechanism. I did not test whether `uv tool install --with-requirements <locked file>` gives full pinning.
- **Whether `uv cache prune` (as opposed to `clean`) deletes PEP 723 script envs in `environments-v2`.** Not tested; the docs only state that `uv cache clean` deletes `uvx` envs.
- **pixi: two envs with different torch versions in one `pixi.lock`, and pixi/rattler hardlinking.** pixi is not installed. `environment.md` has no "hardlink" passage, and a GitHub code search for "hardlink" in pixi docs returned nothing.
- **mise 2026.8.4 support for `mise lock` dependency graphs.** The docs quoted are the live site; I did not check the installed version's docs.
- **The experimental status of member-level `conflicts` in current uv (>0.13.10).** The live docs carry no preview marker; I only observed the 0.13.10 binary.
- **whisperx on torch ≥2.9 / HF ≥1.0 at runtime.** Its main branch relaxed the hub pin but not torch. No install was attempted (the brief forbids torch installs).

## Comparison

| Approach | Conflicting stacks | CUDA/torch variant | Disk | Lock reproducibility | Bump one tool alone | Remote/Windows parity | Main gotchas |
|---|---|---|---|---|---|---|---|
| One lock + `[tool.uv] conflicts` on extras (ticket 57 option) | Yes, but extras become mutually exclusive in **one** `.venv` | Per-extra index markers | 1 venv, re-synced per extra | One `uv.lock` | Narrow bumps possible (`--upgrade-package`; ticket 57 measured yt-dlp-only); corrected after audit | Separate SSH venvs still hand-built | `--all-extras` errors; switching extras thrashes the venv |
| uv workspace + member conflicts | Yes, via experimental `package` conflicts (0.13.10) | Per-member indexes | One shared `.venv`, swapped on each `--package` run (observed) | One lock | No: one lock | Same as above | Experimental warning; single `requires-python`; docs say "not suited" |
| **Separate uv project per worker** (`--project`, `--frozen`) | Yes, fully independent | Per-project explicit index or PyPI default | 1 venv per engine; same wheel hardlinked from cache | One `uv.lock` per worker | Yes: `uv lock --project workers/x --upgrade-package y` | Same command over SSH; uv runs on Windows | Must pass `--frozen`; one more lock to maintain per engine |
| PEP 723 script + `.py.lock` | Yes | Index in inline `[tool.uv]` | Env in cache `environments-v2` | `script.py.lock` + `exclude-newer` | Yes | Copy two files over scp | Cache-resident env; awkward for multi-file workers |
| `uv tool` / mise `pypi:` | Yes (own venv) | n/a (CLI tools) | 1 venv per tool | mise lock (recent mise); uv tool: pin only | Yes | Needs the tool installed per host | Not importable from the app; yt-dlp is used as a library |
| pixi multi-env | Yes (no shared solve-group) | conda-forge `cuda-version` / `__cuda`, or PyPI via uv | Shared rattler + uv caches | One `pixi.lock` for all envs | Partly (`pixi update <pkg>`) | Second toolchain on every host | whisperx/faster-whisper/ctranslate2 not on conda-forge; conda→PyPI dependencies fail |
| Containers | Yes | Base image tag | ~3 GiB compressed per runtime image | Image digest | Yes | Docker on Windows remotes | GPU passthrough; overkill for 8 GB desktop |

## Prior art for the owner to accept or reject

This sketch is not implemented. The pattern extends what CrisperWhisper already does remotely to local runs. Isolation lives at the **process + uv project** boundary, and the app talks to engines only through the existing JSON worker contract.

**Layout (suggested):**
- **App lock (root `uv.lock`): CLI, faster-whisper, yt-dlp (library), scenedetect, trafilatura, pymupdf4llm, pytesseract.** This lock is torch-free and on HF hub 1.x. Remove the `whisperx` and `gpu-ocr` extras so no ML stack forks the root lock. Bump yt-dlp with `uv lock --upgrade-package yt-dlp` and raise `requires-python` to `>=3.11`.
- `workers/easyocr/` holds `pyproject.toml` (`package = false`, `easyocr`, torch from PyPI → cu13), `uv.lock` and `worker.py` (today's `ocr_worker.py`).
- `workers/whisperx/` holds a pyproject and lock with `whisperx==3.8.6` (torch 2.8 cu12.8, hub <1), plus a worker emitting the v2 transcript schema that `crisperwhisper_worker.py` already emits.
- `workers/crisperwhisper/` holds the same pieces. This replaces the hand-built remote `.venvs/crisperwhisper`.
- Optionally `workers/faster-whisper/` for remote use, keeping `transcribe_worker.py`'s contract.

**How the CLI calls an engine:**
- Add a `local` worker backend beside `SshBackend`, configured as `[[compute]] type = "local"` with `capabilities = ["easyocr", "whisperx"]` and a `priority`, per AGENTS.md "Compute backends".
- The local backend runs `uv run --frozen --project <repo>/workers/<engine> python <repo>/workers/<engine>/worker.py <input> --output <tmp.json>` and parses the JSON.
- The SSH backend deploys the worker **directory** (pyproject + uv.lock + worker.py), runs `uv sync --frozen --project <worker_root>/<engine>` once, then runs the same `uv run --frozen --project ...` command. Remote interpreter paths stop being config (`python`, `crisperwhisper_python`), and Linux and Windows remotes behave the same.
- Probes become `uv run --frozen --project <dir> python -c "import <mod>"`.
- Keep batching (one call per frame directory or audio file), so model load and `uv run`'s lock check are paid once per batch. As a side benefit, VRAM is freed when the worker process exits, which suits the 8 GB card.
- Optional mise tasks: `workers:sync` (`uv sync --frozen --project` for each worker dir) and `workers:lock`.

**Reject-worthy costs:**
- Two full torch stacks on disk (about 6 GB each, cu12 and cu13).
- One more lock per engine to keep fresh.
- A process boundary and JSON (de)serialization in place of in-process calls.
- The in-process fallback paths in `transcribe/pipeline.py` and `frames/ocr.py` need deciding: keep them for the base engines, or route everything through workers.

**Rejected alternatives, with reasons:**
- A workspace: one venv and experimental conflicts.
- Extras with `conflicts`: still one venv and one shared resolution, so the conflicting engines can't be installed together and switching extras reinstalls torch. A single-package bump can stay narrow (ticket 57 measured `uv lock --upgrade-package yt-dlp` changing only yt-dlp under `conflicts`), so independent bumps are not the problem. (Corrected after audit.)
- pixi: a second toolchain, and the engines are not on conda-forge.
- Containers: cost on an 8 GB desktop and on the Windows remotes.
- yt-dlp as a uv tool: it is a library dependency, and it conflicts with nothing once the lock is fixed.
