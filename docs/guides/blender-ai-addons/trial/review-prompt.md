# Prompt: review the UV trial findings for another project

Paste the block below into an agent session in any repository on monolith. Every path is absolute.

---

Review a finished Blender UV-unwrap study and bring into this project whatever applies to it. The study lives in another repository on this machine. Treat it as read-only.

**Step 1: read, in this order.**
1. `/home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/findings-prompt.md`: the findings, rules, limits and commands on one page. Start here.
2. `/home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/README.md`: which method to use when, strengths and weaknesses, combinations, measures and caveats.
3. `/home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/results.md`: every result table. Use it to check any number you cite.
4. `/home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/research-judging.md`: how the unwraps were judged, with cited sources.
5. `/home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/next-spikes.md`: what the follow-up experiments set out to test and what they found.
6. Read only if relevant:
   - The guide: `/home/sam/code/video-buddy/docs/guides/blender-ai-addons/guide.html` (stage 2 and "Optional: the UV unwrap trial").
   - The visual comparison page: `/home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/compare.html`.
   - Reusable code, all in `/home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/`:
     - `uv_metrics.py`: the measures.
     - `analyse.py`: the judging rules.
     - `uv_trial.py`: the unwrap methods, the UV-change check and the re-pack.
     - `uvgami_driver.py`, `au_runner.py`, `univ_runner.py`: headless and xvfb drivers.

**Step 2: map the study onto this project.** Read this project's AGENTS.md, README and plan or tickets. Then find where it creates, imports, unwraps, bakes, packs or exports meshes or textures, or evaluates generated 3D assets. Say which findings apply and which don't, with a reason for each. If none apply, say so and stop.

**Step 3: propose before changing anything.** For each relevant finding, propose one of these:
- a change to the code or pipeline, such as the method per asset type, a re-pack with gaps of at least 4 px before baking, a check that UV operators really changed the UVs, or one Blender profile per UVgami job;
- a measurement or acceptance check to adopt, such as the validity rules or seams-versus-distortion fronts;
- a doc or decision record;
- a ticket for later work.

For each proposal, give the evidence it rests on, as a file and section. Ask me before making changes outside docs or tickets.

**Ground rules:**
- Don't modify, move or commit anything under `/home/sam/code/video-buddy/`. Copy what you need into this project, keep a link to its source, and keep the GPL notices on copied code.
- Never copy or redistribute these:
  - `/home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/purchased/` (a paid add-on);
  - the Auto Unwrap add-on files inside `trial/out/blender5_profile*/`;
  - the tutorial video's frames or content.
- UVgami's engine licence forbids running it from a script, server or pipeline for commercial purposes. Flag any proposal that would do that.
- Respect the study's limits:
  - It used three stand-in models and 14 decimated test meshes, on Blender 5.2.5 under Linux.
  - Not tested: UVgami's PartUV engine, Auto Unwrap's other engines on the test meshes, and real production assets.
  - No number judges whether a seam is hidden.

  Before adopting a method, prove it on a few of this project's own assets with the study's harness or its measures.
- Commit only when I ask. Run this project's own checks on anything you change.

Report back with:
- which findings apply, and why;
- the proposals, ranked;
- anything in the study that looks wrong or doesn't fit this project.
