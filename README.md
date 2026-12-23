# Cognitive Handoff · Mind Uploading and Continuity

> **No Anthropic AI** · [License](LICENSE) · [中文许可说明](zh/许可说明.md)

*From Cognitive Extension to Substrate Handoff*

Finite-state experiments and Lean 4 proofs on personal identity, gradual replacement and branching in mind uploading.

**Research manuscript · English v1.1 · 23 December 2026 · Not peer reviewed**

[English paper (PDF)](Cognitive-Handoff.pdf) · [English paper (Markdown)](Cognitive-Handoff.md) · [中文原稿](zh/从认知扩展到载体交接.pdf) · [可复制正文](zh/从认知扩展到载体交接.md) · [原创性与发表评估](zh/原创性与发表评估.md)

**从认知扩展到载体交接**　如果一台电脑已经和我的大脑连接在一次共同思考了许多年，当旧载体逐渐退出时，它还需要保留什么，才能继续这个过程？本仓库收录中英文手稿、Lean 4 证明与可复现实验。研究限于有限状态模型。

If a computer has been thinking with a person for years, what must it retain to continue the joint process when the old site retires?

This repository tests that question with finite-state examples. A participant can know today's output and still lack what it needs for tomorrow. An observer can see a perfect continuation while missing a second execution. Even if both branches' current states fit into one memory, the controller may still have to choose between incompatible actions.

The models let us reject particular handoff claims. They do not establish which physical changes preserve first-person experience.

## One result you can check in seconds

Two branches take a walk that ends when they reach either boundary at ±4 or after eight steps. The merged controller can observe the context. It must keep the original mixture's first-action probabilities in every context. Its distance from the two branch laws is the larger of the two expected total variation distances on **whole stopped paths**, with the same context distribution in each expectation.

| Controller | Worst-branch distance | Success |
|---|---:|---:|
| Average the action probabilities on every tick | 0.650565 | 36.83% |
| Pick one role for the whole walk | 0.466515 | 83.45% |
| Maximize success at the minimum distance | 0.466515 | 94.61% |
| Repeat the first direction | 0.566296 | 100.00% |

The third row is new to v1.1. At the same minimum distance and the same conditional first-action law, success can range from **72.30% to 94.61%**. Sections S1–S3 give a closed-form interval and a budget frontier for a finite symmetric class. The proof needs a reflection exchanging the branches and preserving success and the partition. S3 includes a two-outcome failure case without that symmetry.

Run this in the repository root with an ordinary Python 3 interpreter. It only needs the standard library and the included CSV.

```sh
python verify_witness.py
```

The verifier checks path legality, normalization, first-action constraints and both distances. It reconstructs the successful strategy online by dividing child-prefix mass by parent-prefix mass. There are no future uncontrolled observations in the walk. This construction places no bound on controller memory.

## Reproduce the study

Tested on Linux with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Lean 4.15.0. The two proof files import only Std. Use an environment with Lean available on PATH. The lean-toolchain file selects the release for elan users. Use a clean copy when keeping original logs, since the commands regenerate CSVs and logs. Keep Python assertions enabled.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
bash check.sh
```

A successful run ends with `All checks passed.` To check the unpooled formulation independently, run `bash check_full.sh` after the main check. This takes longer and writes under [full_context](full_context/). There is no network access in the experiments after installing the dependencies.

For the proof files alone, run

```sh
lean -DwarningAsError=true Continuity.lean
lean -DwarningAsError=true Frontier.lean
```

| Source and output | Scope |
|---|---|
| [Continuity.lean](Continuity.lean) · [axioms](logs/lean.txt) | 18 statements including factorization, finite execution, a hidden copy, cancellation, integer distance bounds and the path count |
| [Frontier.lean](Frontier.lean) · [axioms](logs/frontier_lean.txt) | Four local integer identities and bounds. The real-valued construction, symmetrization and global optimization remain paper proofs |
| [audit.py](audit.py) · [migration.csv](migration.csv) | 24 orders × 4 noise settings, rational error propagation on 16 states. Read order as text to retain leading zeros. All accuracies are fractions |
| [round25.py](round25.py) · [memory.csv](memory.csv) · [controls.py](controls.py) | Learning, memory, goal interventions, queue and lineage examples. At very small event information use the analytic value 0.75 raised to the tick number |
| [round26.py](round26.py) · [output](logs/round26.txt) | Logic controls, 144 joint states, three baseline policies, 202 stopped paths |
| [frontier.py](frontier.py) · [frontier.csv](frontier.csv) · [lp_checks.csv](lp_checks.csv) | Nine prefix lengths, six LP checks at each length. Some budgets coincide at boundary cases. Columns free, cheap and costly are G, T and U in S2 |
| [prefix1_witness.csv](prefix1_witness.csv) · [verify_witness.py](verify_witness.py) | Each row is a joint context and path mass under P, Q and the maximizing S. Context = 4 × gA + gB. After the letter t, 1 denotes right and 0 left |
| [stress.py](stress.py) · [stress.csv](stress.csv) | 48 seeded symmetric finite instances, each checked with four LPs using positive parts. Two additional solves check the asymmetric counterexample |

The two 12-state systems yield 64 joint contexts of positive probability at decision time. Only the two preferences affect the reference walk. Pooling equal preference pairs gives 16 contexts. Averaging a candidate within each group preserves success and cannot increase either TV distance by convexity. A pooled policy can be copied to the original contexts, which proves equality of optima. The [unpooled LP results](full_context/lp_checks.csv) verify this reduction numerically. The observed objective discrepancies were below 2e-12 on both walk encodings. Solver tolerances and the permitted check residuals are in the scripts.

## Version and credit

The [Chinese v1.0 manuscript](zh/从认知扩展到载体交接.md) records the original discussion and earlier implementation. English v1.1 adapts its eleven substantive sections, expands the prior-work review, adds S1–S3 and supplies the new checks. The numerical scripts here retain the paper's experiments, omit unrelated exploratory material and expose the rare-event control as a parameter. The supplied PDFs are reading copies. The scripts reproduce results, not document typography.

The project question and concept came from **hg**. The dialogue included Gemini and ChatGPT. Gemini contributed the river analogy and experimental proposals. ChatGPT assisted with drafting, derivation, code and formal checks. No third-party repository code is bundled. See the repository license below.

The handoff criterion has an equivalent statement in [mathlib](https://leanprover-community.github.io/mathlib4_docs/Mathlib/Logic/Function/Basic.html#Function.factorsThrough_iff). [Sotala and Valpola](https://research.ics.aalto.fi/publications/bibdb2012/public_pdfs/CoalescingMinds.pdf) discuss exocortical takeover. [Blumberg's preprint record](https://pub.svgn.io/papers/paper-99/) describes an upload benchmark with Lean proofs. Only its public summary and DOI record were available for comparison. See Sections 12–13 for the complete references and the [Chinese audit](zh/原创性与发表评估.md) for the files compared on GitHub. No priority claim is made.


## Reuse

This is a source-available project with a custom license. It does not qualify as OSI open source. The [license](LICENSE) permits eligible recipients to use, modify and share covered material, including commercially, subject to attribution, preservation of the exclusion and the other conditions. It grants no rights to Anthropic, its covered affiliates or successors, or those acting for them in that capacity. Independent rights under applicable law or separate agreements remain unaffected.
