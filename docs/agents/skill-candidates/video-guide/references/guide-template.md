# {{Plain sentence-case noun title naming the topic and scope}}

<!-- Use this Markdown outline to draft content before authoring the strict-CSP HTML guide from docs/templates/video-guide-depot.html. Remove unused sections and comments before publishing. -->

Source: [{{creator and video}}]({{video_url}}). Reviewed {{readable_date}}. Scope: {{who/what this applies to and key limits}}.

{{Short resource-first lede stating the decision or concept, essential constraints (paid tier, hardware, license), and whether steps are demonstrated, researched, or adapted.}}

## At a glance

- **Core mechanism / idea:** {{one crisp sentence}}
- **Primary evidence status:** {{Demonstrated on screen / Verified via repo / Creator claim unverified / Local spike tested}}
- **Key exception / where it breaks:** {{one concrete changed condition}}
- **Recommended next step:** {{one bounded action or spike}}

## Claims and verified evidence

| Claim (source timestamp) | Evidence status | Primary source / frame / test | Challenge or caveat |
| --- | --- | --- | --- |
| {{claim}} (`{{mm:ss}}`) | {{Verified / Claim / Demo / Spike}} | {{frame path, repo URL, or docs URL + date}} | {{sponsor, cost, missing baseline, or failure mode}} |

## Referenced projects, repos, and prior art

| Resource | Kind | Link | What was verified | Limits / license |
| --- | --- | --- | --- | --- |
| {{name}} | {{repo / paper / docs / project / prior art}} | {{url}} | {{README, code, benchmark, or summary checked}} | {{license, cost, hardware}} |

## Common issues and fixes

- **{{Shown symptom}}:** **Fix:** {{single plain fix}}.
- **{{Changed condition where advice breaks}}:** **Fix:** {{alternative to use there}}.

## Adopt, adapt, generalize, skip

- **Adopt:** {{what transfers directly and why}}
- **Adapt:** {{what to modify for our environment/constraints}}
- **Generalize:** {{broader reusable principle beyond this creator's tool stack}}
- **Skip:** {{what to leave behind and why (cost, hype, weak evidence, lock-in)}}

## Route comparison (when a choice matters)

| Route | Fit | Setup / upkeep | Total cost / license | Choose when |
| --- | --- | --- | --- | --- |
| {{recommended or local route}} | {{fit}} | {{effort}} | {{cost and code vs. weight license}} | {{condition}} |

## Candidate spikes and research topics

### Spikes (falsifiable experiments)

- **{{Spike title}}**
  - **Hypothesis / transferable idea:** {{what we think holds}}
  - **Smallest test:** {{minimal command/fixture/prototype}}
  - **Pass / fail criterion:** {{measurable adopt vs. reject threshold}}
  - **Environment / timebox:** {{hardware/OS/timebox}}

### Research topics

- **{{Topic}}:** {{open question, competing prior art, or missing primary source to investigate next}}

## Verification checklist

- [ ] {{concrete repeatable check 1}}
- [ ] {{concrete repeatable check 2}}

## Copyable prompt (optional)

```text
{{Concise prompt preserving scope limits and failure conditions}}
```

<details>
<summary>Sources, timestamps, and execution details</summary>

- **Source note:** `{{vb-workspace/notes/...}}`
- **Frames inspected:** {{list of inspected frames}}
- **Executed locally:** {{exact environment/inputs/results, or "Not executed locally"}}
- **Artifact checks:** {{validate_guides.py --strict-depot result}}
- **UI / browser inspection:** {{`node tools/review_guides_pw.mjs --round <N> --only <slug>__guide` — `1440×900` & `375×812` PNG inspection + browser/date, or "Not inspected in browser"}}

</details>
