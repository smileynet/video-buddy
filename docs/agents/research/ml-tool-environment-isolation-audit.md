# Audit: ML tool environment isolation

Audited file: [ml-tool-environment-isolation.md](ml-tool-environment-isolation.md). Audited 2026-12-02 by an independent agent that did not write the findings. Every source was fetched again: uv docs at git tag `0.13.10` through `gh api`, pixi docs from `main`, PyPI JSON, the anaconda.org API, the Docker Hub API, the mise live site and repo files. The uv experiments were run again with uv 0.13.10 in a separate scratch directory with an isolated `UV_CACHE_DIR`. No uv command ran inside the repo.

## Score

**Trust: 37 of 42 audited claims supported (88%). Weak: 4. Unsupported: 1. Pass.**

Summary: the citations, line numbers and experiments reproduce almost exactly. The one failure is a comparison-table cell that the recommendation leans on: "bumps are not independent" under one lock plus `conflicts`. The repo's own ticket 57 measurement contradicts it.

## Per-claim verdicts

| # | Claim | Source (rating) | Verdict | Note |
|---|---|---|---|---|
| 1 | Installed uv 0.13.10; GitHub release 2026-11-24T21:15:44Z | binary + `gh api releases` (primary) | supported | Both match |
| 2 | Live uv docs already reference `uv_build>=0.13.12` | docs.astral.sh build-backend (primary) | supported | `uv_build>=0.13.12,<0.1…` present |
| 3 | pixi latest v0.85.0, 2026-11-25 | `gh api` (primary) | supported | |
| 4 | mise 2026.8.4 installed, 2026.12.0 available | `mise --version` (observed) | supported | |
| 5 | Only `easyocr` and `torchvision` depend on torch in `uv.lock`; faster-whisper depends on huggingface-hub but not torch | `uv.lock` parsed (primary) | supported | Deps are av, ctranslate2, huggingface-hub, onnxruntime, tokenizers, tqdm |
| 6 | `uv.lock` last changed in 5db5603, 2026-05-17 | `git log` (primary) | supported | |
| 7 | `uv.lock` has no whisperx; `pyproject.toml` declares `whisperx>=3.8.4`; lock pins torch 2.12.0 with `nvidia-cudnn-cu13` | repo files (primary) | supported | |
| 8 | `.venv` has torch 2.8.0 (needs cu12 runtime 12.8.90), huggingface_hub 1.15.0 and yt_dlp 2026.3.17 | dist-info (observed) | supported | |
| 9 | whisperx 3.8.6 (2026-05-25) pins `huggingface-hub<1.0.0`, `torch~=2.8.0`, `transformers>=4.48.0`, Python `<3.14,>=3.10` | PyPI JSON (primary) | supported | |
| 10 | whisperx `main` is 3.8.7rc1 with `huggingface-hub>=0.28.1` and still `torch~=2.8.0` | raw pyproject (primary) | supported | |
| 11 | transformers 4.57.6 requires `huggingface-hub<1.0,>=0.34.0` | PyPI JSON (primary) | supported | |
| 12 | EasyOCR 1.7.2 (2024-09-24) needs `torch` and `torchvision>=0.5`, unbounded; PyPI torch 2.15.0 (2026-10-28, py>=3.11) | PyPI + requirements.txt (primary) | supported | |
| 13 | yt-dlp is imported as a library at the cited lines; PyPI yt-dlp 2026.11.23, py>=3.11; project `>=3.10` | source + PyPI (primary) | supported | youtube.py also calls it at line 168 |
| 14 | Worker defaults `.venv/bin/python3` and `.venvs/crisperwhisper/bin/python3`; registry skips non-`ssh` entries | `compute/ssh.py`, `registry.py` (primary) | supported | |
| 15 | RTX 3070, driver 580.178.04, 8192 MiB; NVIDIA Container Toolkit 1.20.2; docker and podman present; no pixi or conda | local commands (observed) | supported | |
| 16 | uv cache is 16G; `.venv` is 7.4G (torch 1.7G + nvidia 4.1G) | `du` (observed) | supported | Measure `.venv` on its own: `du` over both paths counts the hardlinks once |
| 17 | A workspace shares one lockfile (l.11–12) | uv docs @0.13.10 (primary) | supported | |
| 18 | "not suited" for conflicting members (l.177–178); `--package` caveat (l.199–200); single `requires-python` (l.202) | uv docs (primary) | supported | |
| 19 | Conflicts can be declared across members (l.688–689, example at l.716) | uv `resolution.md` (primary) | supported | |
| 20 | Toy workspace: fails without conflicts; with them, locks with an experimental warning; `sync --all-packages` errors; `--package` swaps the shared venv | reproduced (observed) | supported | Same messages and the same uninstall/install swap |
| 21 | Package conflicts not mentioned in the 0.13.x CHANGELOG | CHANGELOG @0.13.10 (primary) | supported | grep finds nothing |
| 22 | `--project` works from any cwd and gives the worker its own lock and `.venv` | reproduced (observed) | supported | |
| 23 | `UV_PROJECT_ENVIRONMENT` warning (config.md l.186–188) | uv docs (primary) | supported | |
| 24 | `uv run` checks that the lock is current before each run | uv `guides/projects.md` (primary) | supported | Checked at tag; text matches the live site |
| 25 | PEP 723 lock to `s.py.lock` (`revision = 5`); the env sits in `environments-v2` and is reused | uv docs l.277–294 + reproduced (primary/observed) | supported | Same hash path on two runs |
| 26 | `--torch-backend` is in `pip install` (preview) and not in `sync`; quotes at pytorch.md l.40, 127, 503–511 | CLI help + docs (primary) | supported | |
| 27 | Driver 580 runs both cu12.8 and cu13 | none | **weak** | Inference with no citation (see findings) |
| 28 | Tool env quotes (tools.md l.33–34, 39–40, 134, 277); no lock mechanism documented | uv docs (primary) | supported | grep for "lock" finds no lock mechanism |
| 29 | `uv tool install --exclude-newer` help text | CLI help (primary) | supported | |
| 30 | mise `pypi:` backend quotes, including the uv 0.12.10 lock feature and `uv sync --frozen`; `pipx.html` redirects | mise live site (primary, newer than installed) | supported | The redirect is a client-side meta refresh, not HTTP |
| 31 | Whether installed mise 2026.8.4 supports dependency-graph locking | live docs only | **weak** | Wrong version for the claim (already flagged by the author) |
| 32 | yt-dlp README quotes on cadence, the 90-day warning, dependencies and Python 3.11+ | README master (primary) | supported | |
| 33 | yt-dlp has no torch or HF dependencies | PyPI `requires_dist` (primary) | supported | |
| 34 | Ticket 57 quotes (off-lock venv, revision 3→5, stale since 943f0dd, `mise trust`, `UV_LOCKED`) | `.tickets/57` (primary, repo) | supported | |
| 35 | pixi multi-env, solve-group, lock-file and pytorch quotes with their line numbers | pixi docs main (primary) | supported | l.11 quote drops a Markdown link; the meaning is intact |
| 36 | Environments outside a solve group can hold different torch versions in one `pixi.lock` | inference | **weak** | Labelled medium and untested |
| 37 | "pixi's PyPI side *is* uv" | `environment.md` l.185 shows only that a `uv-cache` exists | **weak** | Overreaches the snippet |
| 38 | `[system-requirements]` deprecated | pixi docs (primary) | supported | |
| 39 | conda-forge: pytorch 2.15.0, easyocr 1.7.2, yt-dlp 2026.10.26; whisperx, faster-whisper, ctranslate2 and pyannote.audio not found | anaconda.org API (primary) | supported | ctranslate2 exists on the Anaconda `main`/defaults channel, not on conda-forge |
| 40 | Docker Hub sizes 3.06 / 12.9 / 3.69 GiB | Docker Hub API (primary) | supported | |
| 41 | Default link mode is clone on Linux; the tmpfs fallback is a hardlink (links=3, copy gives links=1); `libtorch_cuda.so` has links=2 and is hardlinked to `~/.cache/uv`; cache.md l.208–210 | CLI help, docs, reproduced (primary/observed) | supported | The `find -samefile` target is under `archive-v0` |
| 42 | Table: one lock + extras `conflicts` → "Bump one tool alone: No: every bump re-resolves all forks"; also the reason for rejecting that option ("bumps are not independent") | none; contradicts ticket 57 | **unsupported** | See findings |

## Findings for the producer

1. **Unsupported: "bumps are not independent" under extras + `conflicts` (comparison table and "Rejected alternatives").** Ticket 57 records a measurement under exactly this setup: `uv lock --upgrade-package yt-dlp` changed "only yt-dlp (2026.3.17 → 2026.11.23)" across the exported sets. A single forked lock can still bump one package with `--upgrade-package`. The real costs are different: the forks share one `requires-python`, any edit to the root dependencies re-resolves every fork, and a shared venv cannot hold two forks at once. **Fix:** restate the cell as "Yes, with `--upgrade-package`. No for independent `requires-python` or independent stacks", and give the rejection reason as the single venv and shared resolution rather than bump independence. Alternatively, cite an experiment in which a bump in one fork moved packages in another.
2. **Weak: "Driver 580 runs both" (cu12.8 and cu13).** No source is given. **Fix:** cite NVIDIA's CUDA Toolkit/driver compatibility table (CUDA 13.x needs driver ≥580), or label the claim as inference.
3. **Weak: "pixi's PyPI side *is* uv".** The cited text says only that the pixi cache contains a `uv-cache` folder. **Fix:** cite pixi docs or source that say PyPI resolution and installation use uv crates, or soften to "pixi keeps a uv cache for its PyPI packages".
4. **Weak: pixi per-environment torch divergence** (labelled medium, untested). **Fix:** run a `pixi lock` dry run with two features and no shared solve group, or keep the label and leave it out of the verdict.
5. **Weak: mise lock feature in 2026.8.4.** Only the live docs (2026.12-era) were checked. **Fix:** read the docs or changelog at tag `v2026.8.4`, or say "requires a mise newer than the installed one" until that is checked.
6. **Note, not scored:** the ctranslate2 "could not be found" result applies to conda-forge only. Anaconda's defaults channel ships `ctranslate2`/`libctranslate2`. The conclusion still holds, because whisperx and faster-whisper are absent everywhere.

## Currency

All primary sources are dated within ten days of 2026-12-02, and the uv docs are pinned to the installed binary's tag. The only version gaps are the ones the author disclosed (live mise docs, live uv site).
