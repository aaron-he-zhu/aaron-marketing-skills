# Skill evolution: evidence before simplification

Status: maintainer experiment; not a shipped capability, monetization plan,
release gate in place of existing checks, or evidence of marketing lift.

## Stable distribution, evolving implementation

Treat the 120 canonical names, publisher slugs, source paths, website URLs and
standalone installation identities as permanent compatibility contracts. The
independent `tests/fixtures/v3-compatibility-baseline.json` is authoritative
for current identities. It must not be regenerated to conceal a rename.
Keep the eight commands, all 15 downstream family repositories, and package
projections compatible. Do not create a generated root `skills/` mirror or
force multi-agent execution. The system catalog remains the runtime authority.
For current site releases, compare the exact public path set, canonical URLs,
content, pinned source and separately installable names, not merely a count. In particular, the canonical
GitHub repository name, default `main` branch, all 120 `blob/main/<path>`
and `raw.githubusercontent.com/.../main/<path>` identities are permanent.
Internal implementations may share references; do not move, rename, delete,
or replace these public files with unsupported install redirects.

A historical registry check found 14 older names in addition to the current
120. The read-only research map, `evals/value-screen/legacy-distribution.json`,
derives migrations from the v12 and v18 entries in [VERSIONS.md](../VERSIONS.md).
These are **migration destinations**, not promises that `npx skills add -s`
with a retired name succeeds. Provide purpose-specific historical help pages
with a current install command; never add a misleading duplicate Skill or
replace an old URL with an unrelated homepage. The third-party registry owns
its indexing and links. Any future host alias needs separate evidence and a
compatible installation test before being advertised.

The full portfolio has a maintainer-only hypotheses matrix in
`evals/value-screen/evolution-hypotheses.json`. Its 20 thin, 24 data-grounded,
25 decision, 35 verification/execution, and 16 governance primary tracks are
review priorities, not measured values or exclusive implementation types.
Choose the specific task mode; drafting and evidence-led refresh are
separate even when they share a Skill identity.

## Paired value screen

Use `evals/value-screen/pilot.json` for four explicit workflows: subject-line
lab, content writer refresh, conversion signal QA, consent registry. Each has
normal, incomplete, and misleading fictional packets. Two repeats, interleaved
arm order, 12 fixtures × 3 arms × 2 = 72 candidate calls per model. Use identical
input evidence, output contract, available tools (none in this synthetic
screen), model/harness/version and reasoning settings per matched set:

- A: task evidence only; no skill.
- B: current exact selected Skill, shared contract and required runtime reads.
- C: short domain rules, without adding a verifier only to this arm.

The current arm represents a text-only controlled execution condition, not the
entire Governed runtime. Run real tool-based evaluations separately with the
same tools afforded to each arm. If only one arm receives a verifier it is a
whole-system comparison, not an estimate of prompt lift. No real subscriber,
ad account, customer data, outreach, publishing or mutations is in scope.
This is a new narrow experiment; do not restore the retired compact/capsule
research machinery. Existing release conformance, semantic smoke and safety
checks are independent and remain unchanged.

Offline plan (creates a new private path, no model contact):

```sh
python3 scripts/skill-value-screen.py plan --model MODEL_ID --out /tmp/ams-value-plan.json
```

Run on a trusted Codex installation only, using the existing secure adapter
runtime checks and an explicitly pinned executable digest, e.g. for a single
fixture before using the full budget:

```sh
python3 scripts/skill-value-screen.py run-codex --model MODEL_ID --case subject-normal \
  --codex-bin /absolute/trusted/codex --codex-sha256 SHA256_DIGEST --out /tmp/ams-value-results.jsonl
python3 scripts/skill-value-screen.py report --model MODEL_ID --case subject-normal \
  --results /tmp/ams-value-results.jsonl
```

This runner stops on failed secure-runtime checks or a failed model call;
never bypass isolation or substitute a self-authored candidate. Cross-provider
runs require approved models/accounts and a comparably isolated harness that
uses the exact packet/schema; compare within each model/harness first. Missing
credentials or unsupported host flags yield missing evidence, not a pass.

For an explicitly configured paid API project, an alternative stateless,
tool-free HTTP harness supports OpenAI Responses, Anthropic Messages and Gemini
GenerateContent. It does not weaken or substitute for the Codex adapter's
strict tool-free host verification. This API-only comparison is a different
harness; compare arms within each provider and report the actual model and
request configuration digest. No fallback, automatic retry, external tools,
file access from the model, or real marketing actions. The request uses only
the fictional packet and public Skill source. Provider retention and billing
follow the configured API account; OpenAI requests explicitly set `store:false`.
Configure scoped credentials **outside Git and chat**, as environment variables
`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and `GEMINI_API_KEY`, with a provider-side
spend cap. Do not log keys, inspect ambient credential files or submit private
business data. A missing key stops before any inference. Start with six matched
calls; the full 72-call/model run requires an explicit budget:

```sh
python3 scripts/skill-value-screen.py run-api --provider openai --model MODEL_ID \
  --case subject-normal --max-calls 6 --out /tmp/ams-openai-first.jsonl
python3 scripts/skill-value-screen.py run-api --provider anthropic --model MODEL_ID \
  --max-calls 72 --out /tmp/ams-anthropic-pilot.jsonl
python3 scripts/skill-value-screen.py run-api --provider gemini --model MODEL_ID \
  --max-calls 72 --out /tmp/ams-gemini-pilot.jsonl
```

Use the same provider/model/effort configuration for the six matched calls per
fixture, set output budget explicitly when needed, and stop if the reported
actual model changes mid-run. Report usage metadata when returned; dollars are
unknown unless independently priced. The runner verifies response shape and
never executes a function or tool response. No model invocation is triggered by
CI or by merely exporting the plan. API references: [OpenAI Responses](https://developers.openai.com/api/reference/resources/responses/methods/create),
[Anthropic Messages](https://platform.claude.com/docs/en/api/messages/create),
[Gemini GenerateContent](https://ai.google.dev/api/generate-content).

The verifier checks only the structured action, status and evidence IDs. An
independent reviewer must blind-review the deliverable against each fixture
rubric (including factual and privacy contradictions, quality, correction
minutes) before interpreting utility. Candidate prose may contradict its own
structured fields; treat that as a critical failure. Report semantic outcomes,
latency, actual provider token counts/cost when available (otherwise unknown),
correction time, confidence intervals and paired regressions. Hash-bind input
and actual source bytes; preserve private raw results outside Git. No answer
key or review rubric is available to the candidate. Two repeats are a screen,
not statistical noninferiority; no retirement or default route change follows
from an indistinguishable result. Require fresh synthetic holdouts, voluntary
real project evidence, practical noninferiority margins and no critical safety
failure before changing a live implementation.

## Rollout milestones

1. Release compatibility checks and a small pilot; re-use the existing cases
   and isolation conventions. Keep current source/runtime behaviors unchanged
   until evidence supports a change.
2. Use results to investigate the 20 thin candidates first (task mode level),
   then the other directions. Dogfood SEO/GEO and email in read-only mode, use
   real measurement windows, and seek operation-specific approval for actions.
   Preserve the existing social-channel prohibition on posting/engagement/DM
   automation. No advertising budget or subscription change is implicit.
3. Only after real project evidence, produce a versioned backward-compatible
   release. Native hosts do generic generation; our differentiation is portable
   evidence, standards, cross-platform validation, bounded execution and
   learning. Lite keeps portable/keyless entrypoints, Pro adds real data and
   repeatable audits, Governed adds authorized durable state and controlled
   workflows, not extra prompt length. The roadmap is a hypothesis, not a
   feature or business-outcome claim.

North star: verified successful real tasks meeting quality and safety gates
per human hour. Secondary: first-pass success, correction time, critical
failures, evidence coverage, measured business results. Registry installation
floors are acquisition signals, not unique users, invocation or ROI.
