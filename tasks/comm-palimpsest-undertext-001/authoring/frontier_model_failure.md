# Frontier model failure: comm-palimpsest-undertext-001

**Claude Opus 5.6, effort xhigh: reward 0.**

## How the run was set up
- **Harness.** Claude Code CLI, `claude -p --model claude-opus-5-6 --effort xhigh`, with web search and web fetch disabled (`web_search = 0`).
- **Sandbox.** The run was confined by a macOS sandbox profile that blocks the task sources, reference files and transcripts. Nothing was run on the network. The tool-call log shows only Bash image processing and image reads (27 Bash, 137 Read).
- **Workspace.** It held `instruction.md` and the 16 band PNGs, with `/workspace/` paths rewritten to `./`. There was no verifier and no reference.
- **Tools.** Python with numpy, scipy, Pillow and OpenCV.

## Result
- The run finished normally: 16.0 min, 165 turns, USD 8.19, no timeout.
- `answer.json` was well formed (keys `L1`, `L2`, `L4`, string values). It is in this folder, together with the verifier's `report.json` and `run_summary.json` (every tool call, plus the final message).

| line | letters in the reference | letters submitted (normalized) | exact match |
| --- | --- | --- | --- |
| L1 | 37 | 6 (`χευοτδ`) | no |
| L2 | 41 | 7 (`τσοοτου`) | no |
| L4 | 41 | 5 (`οομπε`) | no |

## Why it failed
The model's own summary is in `run_summary.json`.

**What it tried:**
- background removal;
- principal components over all 16 bands;
- a linear filter trained on the clearest erased strokes;
- near-infrared bands, to look under the later writing.

**What blocked it:**
- **Later writing.** It hides roughly a third of each line.
- **Faint traces.** Elsewhere the traces were too weak to separate from parchment texture.
- **No text to check against.** It did not recognise the passage.

It submitted only the isolated letters it was sure of and marked the gaps, so the failure is perceptual. The prompt was not ambiguous and the format was not the problem.

## Earlier prototype
An earlier 3-band prototype (365, 625 and 870 nm, a larger crop, the same lines) also scored 0 with Opus 5.6 xhigh: 20.8 min, 120 tool calls, USD 6.22. It read short fragments of two lines.

## Text-only baseline
Given the prompt with no images, Opus 5.6 wrote the opening of Archimedes' *Method* for all three lines and scored 0. Its answer is in `../baselines/text_only_opus-5.6_answer.json`.
