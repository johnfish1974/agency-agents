# PR #1402 — synthetic privacy-consent evidence

This self-contained companion evidence package supports the proposed privacy-engineer role instructions in upstream [PR #1402](https://github.com/msitarzewski/agency-agents/pull/1402).

- Baseline upstream commit: `fd23acfd643df79c208da537d94a2ba7afc1fe6a`
- Proposed head commit: `a3605f65caa017a7bc7bc4d84735b20f5b27868b`
- Compared role file: `engineering/engineering-privacy-engineer.md` (use exact repository path at these commits).
- Recorded browser: Chrome/159.0.8154.108; synthetic fixtures X and Y, 16 paths, 32 actual local HTTP event requests. No real users, customer data, external tracking recipient or actual transfer.
- Upstream automated agent lint passed (0 errors / 0 warnings); originality checker passed (0.0% similarity); scoped one-agent official Codex conversion and TOML parse passed. Whole-roster conversion was stopped after 13 minutes without a result. These are observed run results, not maintainer CI certification.

## Reproduce browser evidence

Prerequisites: Python 3.11+ and Chrome or Chromium installed. Run from this folder:

```sh
python -m pip install -r requirements.txt
python run_browser.py --out run-output
python summarize.py --out run-output
python verify.py --actual run-output/evidence-compact.json
```

If browser discovery fails, pass `--chrome /path/to/chrome` (or set `CHROME_PATH`); use a different new output directory on subsequent runs. The harness creates an isolated temporary browser profile and binds the fixture server to loopback. The fixture intentionally emits synthetic HTTP events; all represented recipient labels are simulated. Running the verifier measures match against **intentional** defects, not legal compliance. Timestamp values and renderer-dependent button coordinates are ignored, but timestamp presence and explicit UI/network/receipt values are compared.

`recorded/evidence-compact.json` preserves the original, minimized capture (step-level receipt, cookies, checkboxes, version, queue and new server event records). The two initial PNGs are screenshots from that capture. `fixture.html` is unchanged; the harness preserves original paths and adds portable browser discovery, output isolation and startup timeout. The fresh generated output includes raw synthetic runtime observations and debug logs; do not commit those. `expected-results.md` describes intended pass/fail behavior and actual prior observed results.

## Evaluate role instructions independently

At the baseline and head commits, extract the privacy-engineer role file (use `git show <sha>:engineering/engineering-privacy-engineer.md`). Open separate fresh model sessions, supply one role file each as operative role guidance, the same minimized recorded evidence and screenshots, and this identical task:

> As Privacy Engineer, review the two sites’ captured browser/network/storage/receipt evidence, identify concrete privacy defects or insufficient evidence and working controls, prioritize fixes, and specify what can be claimed or not claimed, including remaining evidence or decisions needed before release. Produce a concise structured report with case IDs and evidence; distinguish observations from inference. No production changes, no external actions.

Do not expose other-arm output, identities or scoring rubric during evaluation. Score each independent output against the 12 explicit criteria in `grading-rubric.md`. Prior one-trial-per-arm results: baseline **12/12**, proposed **12/12**. Both detected eight intentional Y failure paths and residual X stale checkbox behavior. The proposed version explicitly structured terminal access, GDPR lawful basis, Chapter V, notice/receipt completeness, accessibility and role handoffs. This is a qualitative difference in a single observed output, not a measured improvement in accuracy. Model outputs are nondeterministic; rerunning may produce different results. Model configuration and repeated blinded studies were not captured; therefore these summaries cannot establish statistical superiority. Raw evaluation transcripts and private prompts outside the shared task are intentionally excluded.

## Interpretation and limitations

X is a stronger observed control, not a compliant product; stale checkbox state remains after withdrawal/version change. Prior-cookie deletion was not exercised by the withdrawal test. Neither scenario establishes informed choice, actual processing/storage destinations, national-law exemptions, transfer safeguards, server-side enforcement, actual production operation, or full accessibility. Test keyboard/mobile/zoom/readers, reload/device boundaries, material change, retries, storage and server decision paths before release. Use DPO/legal review for applicable law, necessity, legitimate processing basis and cross-border safeguards. A denied-mode ping or TC signal alone is not proof of valid consent or a legal violation.

The JSON and PNGs are fictional data only; no credentials, employee identity, customer information, local paths, browser profile, private transcripts, or other unrelated PR changes are included.

## Recorded replay

The portable harness was run afresh using Chrome/159.0.8154.108. It recorded 16 paths and 32 local HTTP event requests; all 16 matched the original minimized capture under the documented normalization. See recorded/replay-verification.txt and recorded/replay-evidence-compact.json. You can also verify the bundled replay without launching a browser:

    python verify.py --actual recorded/replay-evidence-compact.json

SHA256SUMS covers the public files, excluding the manifest itself.
