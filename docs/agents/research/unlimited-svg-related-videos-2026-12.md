# Related videos for Unlimited-SVG

Research date: 2026-12-07

## Purpose

Select a small set of videos that can extend Sam Witteveen's introduction to Baidu Unlimited-SVG. The target reader wants to understand whether the model is useful and how to try it, so prioritize independent trials, practical setup, and a comparison to conventional vector tracing.

## Findings

### Background recommended by Witteveen

Witteveen closes the source by pointing viewers back to his DeepSeek-OCR episode. Its description calls optical compression “an experiment in using images to compress text representations better.” The chapter at 0:30 introduces the paper. This is the closest companion for understanding the encoder. Confidence is high for the topic and chapter, based on the creator’s description. [DeepSeek OCR – More than OCR, October 20, 2025](https://www.youtube.com/watch?v=YEZHU4LSUfU&t=30s)

### 1. Olivio Sarikas, “Goodbye Illustrator? FREE Local Vector AI - Baidu Unlimited SVG”

- **Confidence: High for topic and coverage, medium for quality/evaluation.** Search results include its title, creator, publication date (2026-12-04), full description, and chapter titles. The video installs the model in ComfyUI, discusses required model files and settings, compares generated results, and describes failure cases. This complements Witteveen's custom test harness with an end-user deployment workflow. The author's description also discloses a Potrace comparison, useful for discussing when deterministic tracing may fit better.
- **Supporting snippet:** “In this video I show you how to install the custom node, which model file you need, and the settings that actually matter”.
- [YouTube video](https://www.youtube.com/watch?v=io09xKsBDQc), search metadata captured 2026-12-07.

### 2. JanRTstudio, “Unlimited-SVG tested in ComfyUI: pros and cons”

- **Confidence: Medium.** A Reddit post links to the video and describes its test setup, observations, and chapter timestamps. It compares model output with VTracer for flat art, tests diagrams, floor plans, CAD scans, text, and portraits, and reports both usable cases and issues. As this evidence comes from the creator's own post and video description rather than an independently verified transcript, use it as one practitioner's trial rather than a benchmark.
- **Supporting snippet:** “If you have flowcharts, charts or CAD drawings stuck as pictures (screenshots, scans, old PDFs) and need to edit them, this is for you. If you trace logos for print, keep your tracer.” The post further describes a “Logo rescue test” and a “Live demo”.
- **Recommended for:** A practical follow-up on choosing between semantic redraw and conventional tracing, especially for diagrams and scanned technical material.
- [Video](https://www.youtube.com/watch?v=TTBzUlknlL0), [creator's post with workflow and test notes](https://www.reddit.com/r/StableDiffusion/comments/1yd6tph/unlimitedsvg_tested_in_comfyui_pros_and_cons/), dated 2026-12-05.

### 3. Fahd Mirza, “Unlimited SVG: Turn Any Image into Editable SVG Locally”

- **Confidence: Medium.** Available video description metadata identifies it as a local installation and test. A separate post by the creator summarizes tests and caveats. It adds a second local setup path and raises the distinction between editable vector structure and faithful reproduction. Its findings overlap with the source and the two ComfyUI videos, so it is an optional third viewpoint rather than required viewing.
- **Supporting snippet:** “This video installs & tests Unlimited-SVG, generating a complete SVG for a complex image.” The creator's description is dated 2026-12-02.
- [Video](https://www.youtube.com/watch?v=GfqDcl0Ky3M), [creator's test summary](https://www.teapawt.org/fahdmirza/status/2128221037125112192), video metadata captured 2026-12-07.

## Recommendation for the guide

Include the Olivio Sarikas video as the primary practical companion because it covers installation and settings. Include JanRTstudio as an optional comparison focused on when semantic SVG reconstruction is more useful than classic tracing, clearly labeling the results as a single creator's tests. Mention Fahd Mirza only in a short “another local trial” link if the guide has room. The video evidence is recent and anecdotal, so phrase result-quality claims as reported observations and invite the learner to test on their own source image.

## Transcript follow-up

The original shortlist above used descriptions and creator posts. Video Buddy subsequently processed the three videos linked in the guide. Their transcripts support the examples below.

- Witteveen compares 100 and 50 vision tokens for the same 1,000 text tokens. His accuracy figures refer to OCR. [Token-budget example, 2:20](https://www.youtube.com/watch?v=YEZHU4LSUfU&t=140s)
- JanRTstudio reports that a 100 mm hole spacing became 99.1 mm. The captured mounting-plate frame also shows a nominal 12 mm hole measured at 11.7 mm. [CAD comparison, 3:09](https://www.youtube.com/watch?v=TTBzUlknlL0&t=189s)

- Sarikas isolates the eyes as a named group in the local model output. His Potrace-based workflow renders a close-looking image quickly but introduces extra background shapes. [Compare the editable structures, 3:55](https://www.youtube.com/watch?v=io09xKsBDQc&t=235s)

## Limits of the original search

- The initial web search could not open YouTube watch pages directly. The additional Fahd Mirza suggestion still relies on metadata and the linked creator post.
- I found no independent controlled benchmark comparing Unlimited-SVG, VTracer/Potrace, and manual vector reconstruction on the same set of images. The gathered creator trials should not be presented as a general accuracy ranking.
