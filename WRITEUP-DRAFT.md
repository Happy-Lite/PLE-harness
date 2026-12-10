# HappyLite PLE Entry — Writeup Draft (Stage 1)

## 1. Summary
Harness: **Pi coding agent** (headless) + **Claude Opus 5.5** (Google-sponsored, max reasoning).
Task interaction exclusively over the competition WebSocket protocol via `taskbridge.py` relay.

## 2. Architecture (Figure 1)
```
[task container: files, bash, MCP] <--WebSocket--> [evaluator]
                                                     ^
[serve.py: Pi agent + task-tools.ts] ----------------+
     |  (HTTP relay: read/write/exec/MCP)
     v
[taskbridge.Relay]
Model calls -> google-cloud/claude-opus-5-5 (Anthropic Messages API, cache_control prefix marks)
```
- One headless Pi session per task; Pi's loop handles model calls, tool execution, retries, compaction.
- `task-tools.ts` replaces Pi's built-in read/write/edit/bash with relay-backed versions operating on the task container.
- Claude prompt-prefix caching: `cache_control: ephemeral` on system prompt + newest message (cost control).
- Time tracking against `limits.agent_timeout_sec`; wrap-up before deadline.

## 3. Verification loops
- self-check: re-read deliverables before `done`; unit-check quantitative outputs against specs.
- plan-verify: estimate → compute → sanity-check units/magnitudes (engineering failure modes: unit errors, code-clause mismatches).

## 4. Score-vs-cost (Figure 2)
(dev-set runs: score vs tokens/dollars — to be filled from artifacts/ results)

## 5. Failure breakdown on 29 dev tasks (Figure 3)
(to be filled: categories = missed deliverable, wrong code clause, unit conversion, drawing clash, early quit)

## Rubric coverage checklist
- [x] Architecture diagram
- [ ] Score-vs-cost plot
- [ ] Failure breakdown figure
- [ ] Judge model documentation (dev judge: gemini-3.5-flash-lite via OpenAI-compatible endpoint; organizers re-score)
- [ ] GitHub repo URL + 40-char commit SHA at top

## Notes
- Local dev model used for artifacts generation: Gemini (documented per rules).
- `model_api` in the committed `submission.yaml` = `google-cloud/claude-opus-5-5` (Stage 2 evaluator injects keys).
