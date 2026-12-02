# How to judge automatic UV unwraps: research notes

Researched 1 December 2026. Purpose: check whether the trial's measures and conclusions in [README.md](README.md) hold up against how papers and engine documentation judge UV maps.

**Status (later on 1 December 2026):** the recommendations in section 6 were adopted, apart from PartUV's full 24-model set: a 14-model subset of the same public collection was used instead. Specifically:
- singular-value measures as the main distortion numbers, with PartUV-style clipping and collapsed triangles counted at the clip;
- folds counted per island;
- raster coverage and overlap;
- island gaps in pixels and one shared re-pack with gaps of at least 4 px;
- seams per √area;
- fronts at fixed distortion bounds;
- five timing repeats;
- failures recorded as results.

An adversarial critic then reviewed the measures and conclusions twice, and its findings were fixed and re-run. The current rules are at the top of [analyse.py](analyse.py), and every table is in [results.md](results.md). The rest of this note describes the earlier measures it reviewed.

Scope of the code review: `measure()` as it appears in the README's results (islands, seam %, "badly scaled", angle error, grid skew, flipped faces, coverage, time). While this note was written, `measure()` moved into [uv_metrics.py](uv_metrics.py), which adds singular-value measures, raster overlap, island gaps, texel-density spread and seam visibility. The README tables do not yet report those. Section 6 covers both.

How to read this note:
- **Verified** means I read the quoted text in the primary source.
- **Inferred** means it is my reasoning from verified facts or from our code. It is labelled.
- Claims I could not check are in "Couldn't verify" at the end.

## 1. Distortion measures

### What the literature measures

- **Every per-triangle measure comes from the two singular values of the map's Jacobian.** Sander et al. 2001 decompose each triangle's map into "a translation, a rotation and a non-uniform scale along two orthogonal axes". The two scale factors are the singular values. A unit circle becomes an ellipse with those axes. (Verified, [Sheffer, Praun and Rose 2006, §2](https://www.cs.ubc.ca/~sheffa/papers/param_survey06.pdf).)
- **Isometry (no distortion) is only possible on developable surfaces.** "only developable surfaces (such as cylindrical or conical sheets) admit planar isometric parameterizations." (Verified, [Sheffer et al. 2006](https://www.cs.ubc.ca/~sheffa/papers/param_survey06.pdf).) So a head always trades seams against distortion. A draped cloth is close to developable, which is why one island works there.
- **Conformal maps keep angles but let scale vary.** Conformal maps preserve angles "but allowing the scale factor of the transformation to vary across the map". Authalic (area-preserving) maps "are not very useful by themselves, as they allow extreme angular and linear distortion". (Verified, [Sheffer et al. 2006](https://www.cs.ubc.ca/~sheffa/papers/param_survey06.pdf).) So angle error alone and area error alone each miss half the picture.
- **Sander's L2 and L∞ stretch.** Per triangle, with Γ ≥ γ the singular values of the texture-to-surface map: L2(T) = √((Γ² + γ²)/2), "the root-mean-square stretch over all directions", and L∞(T) = Γ, "the greatest stretch". Over the mesh, L2 is an area-weighted root mean square and L∞ is the maximum. Flipped or degenerate triangles count as infinite. (Verified, [Sander et al. 2001, §3](https://hhoppe.com/tmpm.pdf).)
- **Why stretch rather than MIPS.** Sander et al. say MIPS "disregards absolute stretch scale over the surface, with the result that small domain areas can map to large regions on the surface". (Verified, [Sander et al. 2001, §2](https://hhoppe.com/tmpm.pdf).)
- **Stretch is one-sided.** "stretch penalizes undersampling the mesh, but not oversampling it." (Verified, [Sheffer et al. 2006](https://www.cs.ubc.ca/~sheffa/papers/param_survey06.pdf).) A region with too many texels scores well on L2. That wastes texture space but does not blur.
- **Symmetric Dirichlet is the energy used by OptCuts.** OptCuts measures distortion with "the symmetric Dirichlet energy [Smith and Schaefer 2015] normalized by surface area". Per triangle it is σ₁² + σ₂² + σ₁⁻² + σ₂⁻², weighted by 3D area and divided by total area. (Verified, [Li et al. 2018, §3.2, eq. 5](https://www.cs.ubc.ca/labs/imager/tr/2018/OptCuts/doc/OptCuts.pdf).) Its minimum is 4, at an isometry (inferred from the formula). It punishes both shrinking and growing, so it is two-sided. The OptCuts default bound is 4.1 (Verified, Fig. 1 caption: "a distortion bound of 4.1 is enforced").
- **SLIM supports several energies.** The SLIM paper targets "flip-preventing energies" ([Rabinovich et al. 2017](https://igl.ethz.ch/projects/slim/)). Blender's copy of SLIM supports ARAP, SYMMETRIC_DIRICHLET, LOG_ARAP, CONFORMAL, EXP_CONFORMAL and EXP_SYMMETRIC_DIRICHLET, each weighted by triangle area, for example `energy += areas(i) * (pow(log(s1), 2) + pow(log(s2), 2));`. (Verified, [Blender `intern/slim/intern/slim.cpp`](https://projects.blender.org/blender/blender/raw/branch/main/intern/slim/intern/slim.cpp).) Which energy Blender's Minimum Stretch passes is not confirmed (see "Couldn't verify").
- **Boundary First Flattening reports two separate measures.** "We measure angle distortion via quasi-conformal error Q, which is the ratio of singular values of the mapping in each face [Sander et al. 2001]; Q = 1 is ideal, and Qavg denotes the area weighted average over the surface. Area distortion is measured via the log scale factor u, which is shifted to have zero mean." (Verified, [Sawhney and Crane 2017, §7.4](https://arxiv.org/abs/1704.06873).)
- **PartUV uses a per-chart area measure and a cosine angle measure.** Per-triangle stretch is the 2D-to-3D area ratio "normalized by the chart's mean ratio". Values are clipped: "All triangle-level distortion values are clipped to a maximum of 10." Area distortion per shape is the worst chart's average of max(r, 1/r). Angular distortion is "one minus the average cosine" between tangent and bitangent. (Verified, [Wang et al. 2025, PartUV, experiments](https://arxiv.org/html/2511.16659v1).)

### Aggregation and global scale

- **Normalise global scale first.** Sander et al. "normalize stretch values by scaling the texture domain so that its area equals the surface area in 3D. Thus, 1.0 is a lower bound for either norm". (Verified, [Sander et al. 2001, §3](https://hhoppe.com/tmpm.pdf).) Our code does the same: `r = (au / totuv) / (a3 / tot3)`.
- **Two normalisations, two questions.** Global normalisation (Sander) answers "is texel density even across the whole model?". Per-chart normalisation (PartUV) answers "is each island undistorted, whatever its scale?". (Inferred from the two definitions above.) Our "badly scaled" uses global normalisation only, so it mixes both.
- **Report a mean and a tail.** Sander reports an area-weighted RMS and a maximum. PartUV reports a worst-chart value and an "overall" all-triangle average, clipping each triangle at 10. BFF reports an area-weighted mean plus "maximum distortion" and the error distribution (Fig. 16). (Verified, sources above.) A raw maximum is fragile: one sliver triangle sets it. Clipping (PartUV) or a high percentile is the usual fix (inferred).

### Is our "badly scaled" measure sound?

What it is: share of 3D area where the face's area ratio r, after global normalisation, has |log₂ r| > 0.5. It is close in spirit to BFF's zero-mean log scale factor, but thresholded.

Sound parts:
- Area-weighted, globally normalised, symmetric in log space (shrink and grow count alike). These match Sander's and BFF's conventions.

Blind spots:
1. **It ignores anisotropy.** A face stretched 2× one way and squashed ½× the other has r = 1 and scores perfect. Only the angle error catches it. Singular values catch both (inferred from the definitions above).
2. **The README's wording is off by a square root.** r is an *area* ratio. |log₂ r| > 0.5 means area density off by more than √2 (41%), which is *linear* texel density off by more than 2^¼ (about 19%). Texel density is usually linear: xatlas's `texelsPerUnit` means "a 1x1 quad with texelsPerUnit of 32 will take up approximately 32x32 texels" (Verified, [xatlas.h](https://raw.githubusercontent.com/jpcy/xatlas/master/source/xatlas/xatlas.h)). The README says "texel density is off by more than √2". That should say "area density" or "linear density off by about 19%".
3. **It mixes island scale with stretch.** One island scaled too large makes every other island "badly scaled", even if each is perfect. Example: Mio3 seam rule + Minimum Stretch on the crate scores 100% badly scaled with only 0.6° angle error. That pattern fits inconsistent island scale (or overlap), not stretch (inferred).
4. **The threshold is a cliff.** A face at 1.41 counts fully, one at 1.40 counts nothing. Our mean |log₂ r| is reported but not shown in the README.
5. **Quads are measured as polygons.** Non-planar quads have no single area ratio; triangle-based Jacobians avoid this (inferred).

### Is our angle error sound?

What it is: area-weighted mean of |3D corner angle − UV corner angle| over polygon corners.

- This is the Sheffer and de Sturler style measure: they "directly measure the difference between the corresponding angles in the mesh and domain triangles" (Verified, [Sheffer et al. 2006](https://www.cs.ubc.ca/~sheffa/papers/param_survey06.pdf)). It is a recognised conformality measure.
- Blind spot: on non-planar quads, the four 3D corner angles need not sum to 360°, but UV angles must. So even a perfect map has a small error floor on the head and cloth (inferred). Measuring on triangles removes this.
- Blind spot: it is a mean in degrees, so it under-weights a few badly sheared faces. Report a high percentile too (inferred).
- Unity's lightmap generator uses the same pair of ideas as caps: "Angle Error … The maximum possible deviation of UV angles from the angles in the source geometry" (default 8%) and "Area Error" (default 15%). (Verified, [Unity 2020.1 manual](https://docs.unity3d.com/2020.1/Documentation/Manual/LightingGiUvs-GeneratingLightmappingUVs.html).)

### Grid skew

- It measures UV quad corners against 90°, not against the 3D corner angle (read from the code). On the head, the 3D quads are not rectangles, so every method sits at 10–14°. On the head this column carries almost no signal (inferred from the results table). It is only meaningful where the 3D quads are near-rectangular, or as UV-versus-3D corner difference.

## 2. How the papers behind our tools evaluate

| Work | Mesh set | Distortion measure | Seam measure | Protocol notes |
| --- | --- | --- | --- | --- |
| OptCuts ([Li et al. 2018](https://www.cs.ubc.ca/labs/imager/tr/2018/OptCuts/doc/OptCuts.pdf)) | 71 surfaces, 80–10K vertices, plus Lucy at 2.5K–48K | Symmetric Dirichlet, area-normalised; fixed bound 4.2 / 4.1 / 4.05 | E_s = total seam length / √(surface area) | Compares seam length *at the same achieved distortion*; 5 models vs Unwrella, ZBrush, Maya |
| AutoCuts ([Poranne et al. 2017](https://igl.ethz.ch/projects/autocuts/)) | Not checked | A seam-aware "state-of-the-art geometric distortion measure" | Not checked | Interactive; see "Couldn't verify" |
| SLIM ([Rabinovich et al. 2017](https://igl.ethz.ch/projects/slim/)) | Not checked | Flip-preventing energies (symmetric Dirichlet among them) | Not applicable (fixed cuts) | Scales "to meshes with millions of faces" (project page summary) |
| BFF ([Sawhney and Crane 2017](https://arxiv.org/abs/1704.06873)) | "a large collection of standard meshes (each dot is a single mesh)" | Quasi-conformal error σ₁/σ₂ (area-weighted mean, max, distribution); zero-mean log scale | Not applicable | Single-threaded timing on a named CPU |
| PartUV ([Wang et al. 2025](https://arxiv.org/html/2511.16659v1)) | Common Shapes (24), PartObjaverseTiny (200), ABC (first 100), Trellis (114 AI meshes) | Per-chart normalised area ratio, clipped at 10; 1 − mean tangent/bitangent cosine | Summed chart-boundary length, UVs normalised to a unit grid; dataset median | Chart count mean and median; success rate; timeout rule |
| xatlas ([README](https://github.com/jpcy/xatlas)) | No published evaluation | None reported | `maxBoundaryLength` is a chart-growing limit, not a reported score | Reports `utilization` per atlas |

Key details, verified:

- **OptCuts fixes distortion, then compares seams.** "for the same achieved distortion bound, we consistently improve seam-length over prior automated methods". Its seam measure "is normalized by square root of mesh area and so provides a consistent and comparable measure across examples and methods". Table 1 reports average, minimum and maximum E_s and time across 71 meshes for three bounds, with and without bijectivity. ([Li et al. 2018, §1, §7](https://www.cs.ubc.ca/labs/imager/tr/2018/OptCuts/doc/OptCuts.pdf).)
- **OptCuts names seam placement as out of scope.** "While artists often also seek seam locations that will help hide cuts and/or preserve symmetries we focus here on seam length as a general-purpose quality measure." (Same source.)
- **OptCuts' commercial comparison sets OptCuts' bound to each tool's achieved distortion** ("when its distortion bound is set to the commercial results' map distortion", Table 3 caption). This is a matched-distortion comparison, not a "who scores lowest" table.
- **PartUV averages per shape, then across the dataset.** "For both metrics, we first compute per-shape values and then average them across the dataset." One threshold for all runs: "A distortion threshold of 1.25 is used in all experiments." Baselines include Blender Smart UV Project, xatlas, Open3D, Nuvo and OptCuts. OptCuts "produces outputs for only 9 out of 24 shapes in the Common Shapes dataset". ([PartUV v1/v2](https://arxiv.org/html/2511.16659v2).)
- **PartUV's own numbers show the chart-count / distortion trade.** On Common Shapes, Blender gave a median of 332.5 charts with area distortion 1.172; PartUV gave 16.5 charts with 1.283. (Table 1, [PartUV v2](https://arxiv.org/html/2511.16659v2); values read by the fetch tool from a table with garbled headers, so treat column mapping as medium confidence.) More cuts buy lower distortion, as in our trial.
- **SeamGen (2026) judges seams against artist layouts.** It "learns the distribution of per-edge seam labels from a large corpus of existing seam layouts" and claims layouts that "better align with artist-authored preferences". The abstract does not name its metrics. ([arXiv 2607.12379](https://arxiv.org/abs/2607.12379).)

What this means for us (inferred):
- No paper ranks methods on raw distortion alone. Each holds one axis fixed (distortion bound, or threshold τ) and compares the other, or plots both.
- Our "UVgami Less Stretch is the best head" and "Smart UV 80° + Minimum Stretch has the least badly scaled area" are two points on one trade-off curve (5 islands, 2.6% seams, 0.9% vs 68 islands, 10.8% seams, 0.0%). Neither dominates.

## 3. Seam quality and visibility

- **Seamster: seams through low-visibility, high-curvature regions.** It renders the mesh "orthographically from viewpoints uniformly sampled across the entire sphere" and counts how often each face appears, giving visibility from 0 ("interior or heavily occluded") to about 50% ("prominent faces"). Edge cost is visibility times length: "W(e) = V(e)‖e‖". The view sphere can be restricted: "when modeling animated creatures which walk on the ground the view from below the animal is usually not very likely". (Verified, [Sheffer and Hart 2002, §4–6](https://www.cs.ubc.ca/~sheffa/papers/VIS02.pdf).)
- **Curvature drives where cuts must go.** Seamster "first finds regions of high Gaussian curvature on the surface and then uses a minimal spanning tree of the mesh edges to connect those". (Verified, [Sheffer et al. 2006](https://www.cs.ubc.ca/~sheffa/papers/param_survey06.pdf).)
- **Symmetry and hidden placement are artist goals that OptCuts leaves aside** (quote in §2).
- **Engines judge seams by lighting artefacts.** Unreal warns that a lightmap resolution below the generated minimum "will cause seams and potential light leaks once lighting is built". (Verified, [Unreal lightmapping guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/understanding-lightmapping-in-unreal-engine).)
- **Learned methods now compare to artist seams** (SeamGen, §2). No standard published seam-visibility number exists that I could verify.

Our position: the README says "no number says whether a seam is hidden". The new `seam_visibility()` in [uv_metrics.py](uv_metrics.py) is an ambient-occlusion-style "openness" score: 26 ray directions from each edge midpoint, seam length weighted by the share that escape. That is close to Seamster's idea, with three differences (inferred from reading the code):
- It samples only directions in the edge's normal hemisphere, so it measures local occlusion (creases, sockets), not whether the edge faces the camera.
- All directions count equally. Seamster allows restricting views; we have `vertex_importance()` for the head's front but do not use it here.
- Curvature and symmetry are not scored.

## 4. Packing

- **Packing efficiency.** Box Cutter defines it as "the ratio between the areas of the packed atlas and its bounding box" and trades it against boundary length: "with boundary length increase capped at 50% we improve packing efficiency by 68% on average". (Verified, [Limper et al. 2018](https://www.cs.ubc.ca/labs/imager/tr/2018/BoxCutter/).) So more seams can buy denser packing: one more trade-off.
- **xatlas reports texel utilisation, not area.** `utilization`: "Normalized atlas texel utilization array. E.g. a value of 0.8 means 20% empty space." Padding is in pixels: `padding`: "Number of pixels to pad charts with." `bilinear`: "Leave space around charts for texels that would be sampled by bilinear filtering." `blockAlign`: "Align charts to 4x4 blocks." (Verified, [xatlas.h](https://raw.githubusercontent.com/jpcy/xatlas/master/source/xatlas/xatlas.h).)
- **Overlap.** Unreal: "All UVs must have their own space in the UV when being used for a Lightmap", while "Texture UVs do not have to adhere to this". (Verified, [Unreal](https://dev.epicgames.com/documentation/en-us/unreal-engine/understanding-lightmapping-in-unreal-engine).) The survey separates a "global overlap" (two parts of the map on top of each other) from a "local overlap" (a flipped triangle). (Verified, [Sheffer et al. 2006, Fig. 2](https://www.cs.ubc.ca/~sheffa/papers/param_survey06.pdf).) A flipped-face count only sees the second kind.
- **Padding in texels.**
  - Unreal: "A minimum of four texels is usually required to avoid all bleeding artifacts", tied to DXT's 4×4 blocks. "The edges of the lightmap UV do not need additional padding". "The Min Lightmap Resolution should be the lowest resolution you ever intend to set for this Static Mesh to ensure that enough padding is maintained". (Verified, [Unreal](https://dev.epicgames.com/documentation/en-us/unreal-engine/understanding-lightmapping-in-unreal-engine).)
  - Unity: "the padding between charts need to be at least two full texels"; Pack Margin is "in pixels, assuming the Mesh takes up the entire 1024x1024 lightmap", default 4. (Verified, [Unity 2020.1](https://docs.unity3d.com/2020.1/Documentation/Manual/LightingGiUvs-GeneratingLightmappingUVs.html).)
  - Substance Painter: "Padding is very important for mipmaps as it avoids incorrect colors to bleed inside the UVs". (Verified, [Adobe Substance 3D Painter docs](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/technical-support/workflow-issues/export-issues/texture-dilation-or-padding).)
  - Mip levels: each level halves resolution, so a gap of g texels at level 0 is g/2ᵏ at level k (inferred, arithmetic). A gutter can only protect down to the mip level the asset will use.
- **Texel density consistency.** Unreal: "It's important to have an even density across your scene to get consistent lighting when using baked lighting." (Verified, [Unreal](https://dev.epicgames.com/documentation/en-us/unreal-engine/understanding-lightmapping-in-unreal-engine).)

Our position:
- README "Space used" sums UV triangle areas. Overlap counts twice, and area outside 0–1 counts too (read from code). It is not packing efficiency in either published sense.
- Margins differ between tools: built-ins used 0.01, UVgami its default 0.001, Auto Unwrap its own default (README "Results"). As-delivered coverage is therefore not a like-for-like packer comparison (inferred).
- The built-in 0.01 margin is not a pixel size. The script uses `margin_method="SCALED"`, which Blender's manual calls "a more or less arbitrary measure with no direct relation to the sizes of the UV islands or the texture". Only *Fraction* maps to pixels: "set the *Margin* to 1/1024, each UV island will have a margin of 1 pixel around it (and islands will be no closer than 2 pixels to each other)". (Verified, [Blender manual source, `uv.rst`](https://projects.blender.org/blender/blender-manual/raw/branch/main/manual/modeling/meshes/editing/uv.rst).) The shared re-pack uses Fraction 0.005: about 5 px per island side, 10 px between islands, at 1024² (inferred from that rule).
- `raster_measures()` in [uv_metrics.py](uv_metrics.py) now rasterises at 1024² and reports true coverage, overlap share, triangles outside 0–1 and the minimum island gap in pixels. `density_and_hull()` reports a texel-density coefficient of variation across islands. These match the engine guidance above.

## 5. Experimental rigour

- **Mesh count.** OptCuts used 71 meshes plus a resolution series. PartUV used 24, 200, 100 and 114 meshes in four categories. BFF plots "a large collection of standard meshes (each dot is a single mesh)". (Verified, sources in §2.) Even the smallest published set (24) is eight times ours. PartUV's Common Shapes set is "a GitHub repository of 24 widely used models in graphics", so it is a reusable public baseline (verified, [PartUV](https://arxiv.org/html/2511.16659v1)).
- **Report distributions, not one value.** OptCuts reports average, minimum and maximum per setting; PartUV reports mean and median chart counts and a success rate. (Verified.)
- **Report failures.** PartUV counts outputs produced and defines a timeout: "its runtime surpasses 30 seconds plus three times the longest runtime among other methods". (Verified, [PartUV](https://arxiv.org/html/2511.16659v1).)
- **Timing.** BFF states the hardware and threading: "Single-threaded performance was measured on a 3.3GHz Intel Core i7". (Verified, [BFF §7.4](https://arxiv.org/abs/1704.06873).) Python's own guidance on repeats: "the lowest value gives a lower bound for how fast your machine can run the given code snippet; higher values … are typically not caused by variability in Python's speed, but by other processes interfering". (Verified, [Python `timeit`](https://docs.python.org/3/library/timeit.html).) On a shared, loaded machine, take the minimum of several runs and show the spread.
- **Multi-metric ranking.** Published comparisons hold one quantity fixed and compare another (OptCuts: seam length at a set distortion; PartUV: chart count at τ = 1.25; Box Cutter: packing at capped boundary growth). (Verified, §2 and §4.) The equivalent for a table of many setups is a Pareto front: keep only setups that no other setup beats on every axis (inferred).
- **Avoid cherry-picking settings.** PartUV used one threshold everywhere ("used in all experiments"). OptCuts' commercial baselines used "default parameter settings" run by "two experienced artists". (Verified.) Our trial tuned some methods (UVgami priority, SLIM iterations, Smart UV angle) but not others. That is fine if the README says which results are tuned and on what.

## 6. Recommended changes, in priority order

### Conclusions that may be artefacts of the measures

1. **"Auto Unwrap's and xatlas's own packers beat Blender's re-pack."** The tools packed with different margins (0.001 for UVgami/xatlas, 0.01 for built-ins, unknown for Auto Unwrap). Smaller margins give higher coverage. Re-run packer comparisons at one pixel padding at a stated resolution. *High risk of artefact.*
2. **"xatlas has the densest crate packing (85%)" and other "Space used" claims.** Summed area, not raster coverage; overlap and out-of-square area inflate it. Rows with 0 flipped faces can still overlap globally. Use `raster_coverage_pct` and `overlap_pct_of_covered`. *High risk.*
3. **Large "badly scaled" numbers with low angle error** (Mio3 seam rule on the crate: 100% and 0.6°; border-only crate: 94% with 452 islands). These are more likely island-scale or overlap effects than stretch. Report per-island-normalised distortion beside the global one. *High risk.*
4. **"Importance weights had no effect."** Blender's code enables weights only when the factor is positive: `mt->use_weights = slim_options->weight_influence > 0.0f;` ([uv_parametrizer.cc](https://projects.blender.org/blender/blender/raw/branch/main/source/blender/geometry/intern/uv_parametrizer.cc), verified). So the factor −5 run is probably an unweighted control, not a negative weight (inferred: assumes the operator's `weight_factor` feeds `weight_influence`). Worse, the measure points the wrong way for this feature. Blender's manual says "Faces around high-weight vertices will take up more space in the UV map than ones around low-weight vertices" ([`uv.rst`](https://projects.blender.org/blender/blender-manual/raw/branch/main/manual/modeling/meshes/editing/uv.rst), verified). Weights that work *should* raise "badly scaled", because they deliberately break even density. Factor 5 did raise it (face front 80.9% → 87.4%). Judge weights by texel density on the weighted region relative to the rest, not by "badly scaled". *High risk.*
5. **"SLIM iterations don't matter with bad cuts."** Head and crate results are identical to the reported precision at 10, 30 and 100 iterations. Check that iterations reach SLIM (log the energy per run) before concluding. *Medium risk.*
6. **"Best head" and "best free head".** These are different trade-off points (5 islands vs 68). State them as a Pareto front, not a winner. *Framing, not data.*
7. **Times (51 s vs 30 s, etc.).** Single runs on a loaded machine, and Auto Unwrap was timed from its interface run. Ratios under about 2× are not reliable. *Medium risk.*
8. **Grid skew on the head.** Mostly measures the mesh's own non-square quads. Drop it for organic meshes or redefine it. *Low risk to conclusions, as none rely on it.*

### Changes to the measures

1. **Adopt singular-value measures as the main distortion numbers.** Report Sander L2, symmetric Dirichlet (as OptCuts, minimum 4, or ours divided by 4), and conformal σ₁/σ₂, all area-weighted, plus p95. `stretch_measures()` already does this; put it in the README tables. Note that L2 ignores oversampling, so keep a two-sided one beside it.
2. **Fix the degenerate-triangle blind spot in `stretch_measures()`.** It drops UV triangles with area below 1e-14 (`ok = (A3 > 1e-12) & (Auv > 1e-14)`). Sander treats those as infinite stretch. Count them and report them, or clip them (PartUV clips at 10), rather than dropping them.
3. **Split "badly scaled" into two measures.** Intra-island: per-island normalised |log₂ r| (as PartUV). Inter-island: texel-density spread (`texel_density_cv`). Fix the README wording (area ratio √2 = linear 19%).
4. **Replace "Space used" with raster coverage at the target resolution** and report overlap share separately. Keep `island_hull_fill_pct` as a packability score that does not depend on the packer.
5. **Pack everything with one packer at one padding in pixels** (for example 4 px at 1024², per Unreal and Unity) before comparing coverage. Report the smallest island gap in pixels at that resolution, and the mip level at which it falls below 1 px.
6. **Normalise seam length by √(surface area)** as OptCuts does, alongside the edge-length percentage. The current percentage depends on mesh density, so it cannot compare across meshes.
7. **Split flipped faces into folds and mirrored islands.** Count a triangle as folded only against its own island's majority sign. Mirrored islands (Virtual Mirror's 3,936) are a choice, not a defect.
8. **Use triangles for angle error**, or report the 3D quad non-planarity floor.
9. **Put seam visibility in the tables**, and add a view-weighted variant using `vertex_importance()` for the head, as Seamster's restricted view sphere does.

### Changes to the protocol

1. **More meshes.** Add the 24 Common Shapes models used by PartUV, plus a few real production assets per category. Report per-category medians, not one model per category.
2. **Repeat timings.** At least 5 runs, one job at a time, report the minimum and the spread. Time the same span for every tool (unwrap call to UVs written).
3. **Record failures and timeouts** as outcomes, with a rule like PartUV's.
4. **Fix the protocol before tuning.** For each tool, report its defaults first, then any tuned setting, labelled as tuned.
5. **Rank with Pareto fronts.** Plot seam length (normalised) against symmetric Dirichlet p95 per mesh, with packing as a third column. Name the front, not a winner. Where possible, compare seam length at matched distortion, as OptCuts does.
6. **Keep the checker renders.** They show seam placement that no number in this note fully captures.

## Couldn't verify

- **Which SLIM energy Blender's Minimum Stretch uses.** `slim.cpp` takes the energy as a parameter. The call site in `uv_parametrizer.cc` and `slim_matrix_transfer.cpp` did not show the choice in the fetched excerpts. Next step: grep Blender's source for `slim_energy` or `SYMMETRIC_DIRICHLET`.
- **AutoCuts' and SLIM's evaluation protocols.** Their PDFs (31 MB, 16.5 MB) exceeded the fetch limit. Only the project pages were read.
- **The SeamGen metrics.** Only the abstract was read.
- **Liu et al. 2019, "Atlas refinement with bounded packing efficiency".** Seen only in search snippets ([project page](https://ustc-gcl-f.github.io/projects/AAAtlas/index.html)); not used for any claim above.
- **The "Lifting Simplices" injectivity benchmark (Du et al. 2020).** Search results describe a large benchmark of 2D and 3D embedding problems ([Adobe Research page](https://research.adobe.com/publication/lifting-simplices-to-find-injectivity)). The PDF link had moved, so its size and source were not checked. It tests injectivity, not seam quality.
- **The mip-padding doubling rule.** Found only in forum posts citing the Polycount wiki, which refused connections. The arithmetic in §4 stands without it.
- **The rendered Blender manual** returned HTTP 403. The manual's source file (`uv.rst`, main branch) was read instead; it may be newer than Blender 5.2.5.

## Sources

| Source | Version or date | Type |
| --- | --- | --- |
| [Sander, Snyder, Gortler, Hoppe 2001, *Texture mapping progressive meshes*](https://hhoppe.com/tmpm.pdf) | SIGGRAPH 2001 | Paper |
| [Sheffer, Praun, Rose 2006, *Mesh parameterization methods and their applications*](https://www.cs.ubc.ca/~sheffa/papers/param_survey06.pdf) | 2006 survey | Paper |
| [Li, Kaufman, Kim, Solomon, Sheffer 2018, *OptCuts*](https://www.cs.ubc.ca/labs/imager/tr/2018/OptCuts/doc/OptCuts.pdf) ([project](https://www.cs.ubc.ca/labs/imager/tr/2018/OptCuts/)) | TOG 37(6), Nov 2018 | Paper |
| [Poranne et al. 2017, *Autocuts*](https://igl.ethz.ch/projects/autocuts/) | SIGGRAPH Asia 2017 | Project page |
| [Rabinovich et al. 2017, *SLIM*](https://igl.ethz.ch/projects/slim/) | TOG 2017 | Project page |
| [Sawhney, Crane, *Boundary First Flattening*](https://arxiv.org/abs/1704.06873) | TOG 37(1), Dec 2017 | Paper |
| [Wang et al., *PartUV*](https://arxiv.org/html/2511.16659v1) ([v2](https://arxiv.org/html/2511.16659v2)) | v1 Nov 2025, v2 Feb 2026 | Paper |
| [SeamGen](https://arxiv.org/abs/2607.12379) | arXiv, Jul 2026 | Abstract only |
| [Sheffer, Hart 2002, *Seamster*](https://www.cs.ubc.ca/~sheffa/papers/VIS02.pdf) | IEEE Vis 2002 | Paper |
| [Limper, Vining, Sheffer 2018, *Box Cutter*](https://www.cs.ubc.ca/labs/imager/tr/2018/BoxCutter/) | SIGGRAPH 2018 | Project page |
| [xatlas README](https://github.com/jpcy/xatlas), [xatlas.h](https://raw.githubusercontent.com/jpcy/xatlas/master/source/xatlas/xatlas.h) | master, last commit Jul 2022 | Source code |
| [Blender `slim.cpp`](https://projects.blender.org/blender/blender/raw/branch/main/intern/slim/intern/slim.cpp), [`uv_parametrizer.cc`](https://projects.blender.org/blender/blender/raw/branch/main/source/blender/geometry/intern/uv_parametrizer.cc) | main branch, read 1 Dec 2026 (trial used 5.2.5 LTS: possible version gap) | Source code |
| [Unreal Engine, *Understanding lightmapping*](https://dev.epicgames.com/documentation/en-us/unreal-engine/understanding-lightmapping-in-unreal-engine) | Current docs; page text cites UE4 | Engine docs |
| [Unity 2020.1, *Generating lightmap UVs*](https://docs.unity3d.com/2020.1/Documentation/Manual/LightingGiUvs-GeneratingLightmappingUVs.html) | 2020.1 (newer manual URL returned 404) | Engine docs |
| [Adobe Substance 3D Painter, *Texture dilation or padding*](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/technical-support/workflow-issues/export-issues/texture-dilation-or-padding) | Current docs | Vendor docs |
| [Python `timeit`](https://docs.python.org/3/library/timeit.html) | Python 3 docs | Official docs |
