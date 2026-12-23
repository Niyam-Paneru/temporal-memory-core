# Dispatch Replay

On January 10 a dispatcher sent a truck to Bay B. On January 12 a correction assigned it to Bay D, effective January 10. Was the dispatcher wrong?

Open **Dispatch-Replay.html** offline. Compare D41 with D42. The January 31 log reverses four of eight verdicts. Every search receipt still verifies.

## Reproduce it

Start in `examples/dispatch-replay` with Node 22 or later. Run `npm ci --ignore-scripts`, then `npm run verify` and `npm test`. After installation everything runs locally. Tests rebuild three V5 images, mount them over MCP, export fresh receipts, and verify and cite all nine saved searches with Knolo CLI 6.2.11. They also check the viewer and 186 historical lookups.

| Log | SHA-256 and state root | CLI verify and cite |
|---|---|---|
| Jan 5 | [pin](evidence/2026-01-05/pin.json) | [output](evidence/2026-01-05/checks.json) |
| Jan 10 | [pin](evidence/2026-01-10/pin.json) | [output](evidence/2026-01-10/checks.json) |
| Jan 31 | [pin](evidence/pin.json) | [output](evidence/checks.json) |

## Catch a real receipt from the wrong day

Run `npm run score -- predictions.json`. All eight answers pass. Now run `npm run score -- wrong-day.json`. Only D41 fails, with exit code 1. Its bay and source are correct, but the receipt came from January 31. Compare the Rivermark IDs in the last two rows above.

## Try a different agent

1. Run `node exercise.mjs 5 jan05` and `node exercise.mjs 10 jan10`. Each folder contains four questions and only the evidence available that day.
2. From this trusted checkout, run `node exercise.mjs check 5 jan05` and `node exercise.mjs check 10 jan10`. This remounts each exported image and compares the questions and excerpts with a fresh replay. Try changing a bay in the exported task. The receipts still verify but the exercise check fails.
3. Give each folder to a fresh session. Ask it to answer task.json. Combine both arrays and run `npm run score -- answers.json`.

A passing answer needs the right action, every supporting notice and the correct day's search ID. Receipts bind searches to images. The dispatch rule determines the verdict. All records are fictional.

[Knolo #294, Lane 3](https://github.com/HiveForensics-AI/knolo-core/issues/294) · [Apache-2.0](LICENSE) · Built with OpenAI Codex.
