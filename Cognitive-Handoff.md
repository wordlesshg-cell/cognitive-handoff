# From Cognitive Extension to Substrate Handoff

**Finite-state tests of continuity, branching and policy conflict**

Research manuscript   /   English edition 1.1   /   23 December 2026

Research question and concept in this project   hg     ·     Dialogue   Gemini and ChatGPT  
Analysis, implementation, formalization and English drafting   ChatGPT

> If a computer has been thinking with me for years, what would it still need in order to carry on when the biological part falls silent?

### Abstract

A cognitive extension can participate in a recurrent process yet lack enough information to continue it alone. We separate three questions. Can the surviving representation distinguish states that demand different future responses? Does the actual implementation produce those responses throughout a handoff? Could a second execution remain invisible to the observer?

A two-bit counterexample and a four-cell construction illustrate the distinction. We enumerate 24 replacement schedules under four noise conditions. Equal numbers of cross-carrier reads can yield different error distributions. In a separate 12-state learning model, an event slot retains only 0.000100 bits about an initial event after 32 ticks, yet the event still shifts action probability by 34.33 percentage points.

Two diverging agents can store their current states together without loss. Their action policies still conflict. In an eight-step task, the minimum worst-branch distance between trajectory distributions is 0.466515. An added analysis shows that even when this distance and each context's first-action law are fixed, success can range from 72.30% to 94.61%.

### Scope and reading guide

Sections 1–11 adapt the Chinese manuscript. They synthesize twenty-six rounds of discussion and reproduce the two final numerical studies with added controls. Supplement S1–S3 derives the new range, gives its assumptions and tests it against linear programs. The original Lean file checks 18 statements and the supplement adds four local lemmas. The formal system contains no postulate equating a behavioral test with the continuation of first-person experience.

Keywords   extended cognition, state sufficiency, refinement, personal identity, total variation

## 1   The proposal and its precedents

The motivating proposal starts with a person who wants to gain capabilities. A machine joins the person's memory and reasoning processes. They adapt together. Years later, biological function declines. The reference system at handoff is now the enlarged, learned system. A test against the person's original capabilities would penalize some of the very growth that motivated the intervention.

### What the literature already establishes

Clark and Chalmers [1] ask when external resources count as part of cognition. Sotala and Valpola [2] go considerably further. They describe an exocortex integrating with a brain and eventually taking over functions as the brain ages. They also discuss merging minds. This is a direct conceptual precedent for the proposed route.

Chalmers [3] distinguishes destructive, gradual and nondestructive procedures. Wiley and Koene [4] challenge the special status often assigned to gradual replacement. Elapsed time, physical overlap and branching may be measurable. Treating any of them as decisive for personal survival requires a further premise. A bidirectional interface that improves robotic arm control through tactile feedback [5] provides evidence for that specific task.

Teng [9] discusses gradual, non-branching replacement. Blumberg's preprint record [10] describes a benchmark for uploads, perturbations and fission, with narrow Lean 4 checks. We reviewed the latter's public abstract and DOI record. Its full proof archive was unavailable for comparison. No priority claim is made for combining these methods.

### Mathematical and software context

Response classes draw on distinguishability and predictive state representations [6,11,12]. The step argument is a simple form of refinement [7]. Interventions must be specified when comparing descriptions at different scales [8]. The factorization in Section 2 already has an equivalent statement in mathlib [G1].

| Public code or record | What we examined |
|---|---|
| asbest/MindUpload [G2] | Activity and coherence penalties in its browser simulator |
| zhengbojin/COST [G3] | Assumptions of a Lean theorem on output stability |
| A5omics [G4] | Engineering requirements under different theories |
| CausalAbstraction [G5] | Resources for relating structural causal models |

These comparisons concern source text and documentation. We did not execute external repositories. The object of study here is the information and execution needed at a specified handoff.

## 2   Participation and independent continuation

### A two-bit experiment

An old site owns a bit x. An extension owns a bit m. Both influence subsequent computation. At each tick the system reads out a current action a, takes an input u and synchronously updates both bits. Here XOR returns one exactly when the two arguments differ.

```text
a = m            x' = x XOR m XOR u            m' = x
```

The extension alone always knows the present action. The next output will be x. In particular, the same surviving value m = 0 must stand for both (0,0) and (1,0), yet these require opposite answers on the next tick.

| State (x,m) | Surviving m | Two required outputs | Class |
|---|---|---|---|
| (0,0) | 0 | 0, 0 | A |
| (1,0) | 0 | 0, 1 | B |
| (0,1) | 1 | 1, 0 | C |
| (1,1) | 1 | 1, 1 | D |

### Proposition 1. A factorization test

Let X be the permitted handoff states. Write B(x) for everything available to the survivor and W(x) for the required future response. W may itself assign a trace to each allowed future test. Assume a nonempty response type and allow arbitrary set functions. Then the following assertions are equivalent.

```text
(i)    There is a D such that D(B(x)) = W(x) for every x.
(ii)   For all x and y, B(x) = B(y) implies W(x) = W(y).
```

Proof. A function must give the same answer on equal inputs. Conversely, for each attained value b choose one representative x with B(x) = b. Define D(b) = W(x). Condition (ii) makes the answer independent of the choice. Assign an arbitrary default elsewhere.

This is the familiar criterion for a map to factor through another map. The Lean library calls it Function.factorsThrough_iff. Here it gives a practical way to reject a handoff.

> Look for two cases that leave the new site with exactly the same resources but require different future responses. One such pair is sufficient to reject the proposed interface.

Lean   handoff_criterion, extension_missing, extension_injective. The existence of a decoder gives no guarantee about how fast it can be learned, built or executed.

## 3   How many distinctions must survive?

### Response classes

Place x and y in the same class exactly when W(x) = W(y). For a finite set of N classes, lossless preservation requires at least N distinguishable survivor values. Otherwise two classes collide, contradicting Proposition 1. With unrestricted encoding and lookup, a class index suffices. A fixed-width code thus needs ceil(log₂ N) bits in total. Existing information at the receiving end counts toward the budget.

In the two-bit example, only two classes are needed for the current output. The current and next outputs together require four. We enumerated all input strings and found four classes at horizons three and four as well. All four states are reachable in one step from m = 0 if x and u can each take either value.

### A misleadingly good deployment score

Suppose m is fair and the conditional probability that x differs from m equals d for each value of m. There are four deterministic maps from m to a prediction for x. Exhaustive evaluation gives the following best scores.

| Disagreement d | 0 | 0.01 | 0.10 | 0.50 |
|---|---|---|---|---|
| Current action | 100% | 100% | 100% | 100% |
| Best next action | 100% | 99% | 90% | 50% |

At d = 0, the states visited under ordinary operation admit a perfect decoder. A test that flips only x before handoff expands the support and exposes a collision. Even a 99% deployed score can hide a class of failures. A claim about sufficiency must therefore state which interventions are included.

### A lower bound for noisy responses

If W(x) is a response distribution, a survivor given the same b for two different states must produce the same distribution Q for both. The triangle inequality for total variation gives

```text
max{TV(W(x), Q), TV(W(y), Q)}  ≥  TV(W(x), W(y)) / 2.
```

When the required outputs are deterministic opposites, some state incurs at least 50% error even with randomized recovery. Matching separate test distributions may still fail to specify a single causal online implementation. For example, two tests sharing the same input prefix must agree on the distribution of earlier responses before their inputs diverge.

Source   controls.py. The finite class count is a paper argument. Lean checks the two-output injectivity requirement and the impossibility of using m alone on all four states.

## 4   An executable handoff

### Proposition 2. Stepwise agreement implies finite-trace agreement

Take the jointly developed system at handoff as the reference. M is its update, F_t the equipment update and D_t a time-dependent decoder. Suppose every valid state maps to a valid state on the next tick. For every valid x and allowed input u, require

```text
D_(t+1)(F_t(x,u)) = M(D_t(x),u).
```

Then decoding after any finite input string yields the same state as applying the reference updates from the initial decoded state. For the empty string the claim holds by definition. For a nonempty string apply stepwise agreement to the first input and the induction hypothesis to the valid state and remaining inputs. Each prefix is itself a finite string.

### Four cells, one active location per cell

Write the state in the order x_A, m_A, x_B, m_B. The letters A and B identify logical modules. Old and new sites describe the separate physical assignment. The two inputs may vary arbitrarily. All reads use prior register values. Results are written directly to their assigned next locations.

```text
x_A' = x_A XOR m_B XOR u_A          m_A' = x_A
x_B' = x_B XOR m_A XOR u_B          m_B' = x_B
```

The old site owns 4, 3, 2, 1 and then 0 slots. Ownership transfers in the order x_A, m_A, x_B, m_B.

Each cell has exactly one owner at encoded tick boundaries. The unused slot is absent. After tick four the old board has no occupied slots. The entire board pair equals the routed reference state. The implementation is deliberately specified by decoding, stepping and routing. This proof checks that construction. It does not certify asynchronous wiring, transient latches, real-time scheduling or a biological interface.

### A complete second execution can escape observation

Run two copies of M on the same inputs and decode only the first. For any initial state of the second, the observed trajectory still agrees on every finite input. If that second machine started as a clone, this observation would miss an actual fork. Determining how many independently executing descendants exist requires access beyond this projection.

Lean   transfer, copy_projection, read_route, sole_owner, retired, online, no_stale.

## 5   The timing of noisy reads matters

### Enumeration of 96 configurations

Number the previous four cells 0 through 3. Move one per tick. Each target computes at its post-move site, reading each parent's previous location. A read crossing sites flips independently with probability b, including a self-read during a move. Each destination also flips independently with probability e = 0.1. We exclude correlated faults and retries here.

For d crossing reads at one target, the parity of independent noise bits is wrong with probability q. Let Y be the bitwise difference from the noiseless trajectory with the same input, and M0 the zero-input ring. Common inputs cancel in the difference.

```text
q = [1 − (1 − 2e)(1 − 2b)^d] / 2           Y' = M0(Y) XOR N
```

Each bit of N uses its own q. Starting with Y = 0, we propagate rational probabilities on 16 error states for four ticks. We measure average bit accuracy, whole-vector accuracy and initial-to-final mutual information. The last quantity assumes uniform initial state and fixed inputs. M0 permutes the states, so the final state is uniform and the information equals 4 − H(Y) bits.

| b | Lowest mean | Highest mean | Mean 0123 | All 0123 | MI 0123 |
|---|---|---|---|---|---|
| 0% | 58.598% | 58.598% | 58.598% | 21.239% | 0.22284 |
| 10% | 52.553% | 54.986% | 54.039% | 14.260% | 0.08853 |
| 20% | 50.587% | 52.719% | 51.640% | 10.273% | 0.03645 |
| 50% | 50.000% | 50.000% | 50.000% | 6.250% | 0.00000 |

### Matching cost while varying the schedule

At b = 0.10, order 0123 uses 2, 1, 2, 1 crossing reads. Order 1230 uses 1, 2, 1, 2. Both spend six reads. The latter improves mean accuracy by 0.946 percentage points. Which errors later propagate or cancel depends on the paths and on time. Probabilistic gate reliability is an established subject [13]. This schedule comparison is specific to the stated circuit.

> The first row retains 10% local noise and scores against a noiseless trajectory. Removing both noise sources gives 100% accuracy, consistent with Section 4.

Source   audit.py and migration.csv. Probability propagation is rational. Logarithms and displayed decimals are numerical approximations.

## 6   An event can survive without affecting action

Let V be a uniformly randomized earlier event, X the complete relevant state and K the action kernel. Fix the task context. All effects of V on the action must pass through X, with no fresh access to V from the environment. Let p₀ and p₁ be the respective row distributions of X. Causal language requires random assignment or explicit intervention.

### Proposition 3. Cancellation at readout

```text
I(V; a) = 0    iff    p₀ K = p₁ K    iff    (p₁ − p₀) K = 0.
```

Proof. Both event values occur with positive probability. Zero information is equivalent to equality of the two conditional action laws. The laws are p₀K and p₁K by total probability. Subtract column by column. For more values, check every pair. If the environment later provides V again, that path must be included.

Consider a = c AND (r XOR s). With c = 1 and r = s = V, the state contains two copies and the action always returns zero. Toggling r makes every output one. The intervention changes behavior while leaving both histories indistinguishable. Clamping r to one instead yields 1 − V.

### Five diagnostics and an outcome

Add a recurrent pair x' = x XOR y XOR u, y' = x. E records uninterrupted ticks, R the full ordinary state and output rule, O a single connected recurrent block, H event retention and L a response to flipping r. U reports actual action information. The entries below are binary scores for this small model.

| Construction | E | R | O | H | L | U |
|---|---|---|---|---|---|---|
| Baseline, r = V, s = 0, c = 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Resume after a pause | 0 | 1 | 1 | 1 | 1 | 1 |
| Change the rule for y | 1 | 0 | 1 | 1 | 1 | 1 |
| Add an independent execution | 1 | 1 | 0 | 1 | 1 | 1 |
| Replace r by a fair coin | 1 | 1 | 1 | 0 | 1 | 0 |
| Seal the event with c = 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| Duplicate and cancel | 1 | 1 | 1 | 1 | 1 | 0 |

round26.py treats pauses and resets as boundary events. Counting a reset as an ordinary transition changes R. Lean's kernel_zero proves the integer-weight algebra. The information interpretation uses the argument above.

## 7   An event fades, a preference persists

### A 12-state learning model

An episode e takes values 0, 1 or blank. A preference g ranges from 0 to 3. Initially e = V is fair and g is independently uniform on {1,2}. If e is present, with probability 0.6 move g one step toward 3 for e = 1 and toward 0 otherwise. Then erase e with probability 0.25. Finally drift g by one step in either direction with probability 0.02 each. Clip after each move. Under the same prompt u the probability of following it is

```text
P(a = u | g) = 1 / (1 + exp(1.5 − g)).
```

| Tick | Episode (bits) | Preference (bits) |
|---|---|---|
| 0 | 1 | 0 |
| 1 | 0.75 | 0.36634829 |
| 4 | 0.31640625 | 0.6817138 |
| 8 | 0.10011292 | 0.64949965 |
| 16 | 0.010022596 | 0.55012914 |
| 32 | 0.00010045243 | 0.38368648 |
| 64 | 1.009069e-08 | 0.17897516 |
| 128 | 1.0182202e-16 | 0.038564962 |

Table. Mutual information in bits for the episode and the preference. Both use the same scale. The values reflect the specified kernel and carry no estimate of human forgetting rates.

At tick 32 the episode holds 0.75^32 ≈ 0.00010045 bits about V. The preference retains 0.383686 bits. The conditional probabilities of following the prompt differ by 34.33 percentage points, giving 0.086756 bits of action information. With learning disabled, preference information is zero. Increasing the total drift rate from 4% to 20% reduces it to 0.023023 bits. Related distinctions between recognition and preference predate this example [14,15].

### Paired interventions

At tick 4 either clear e, reset g independently to 1 or 2, or do both. Reward following the prompt if V = 1 and opposing it otherwise. Average over this tick and the next seven.

| Intervention | Preserve both | Clear e | Reset g | Reset both |
|---|---|---|---|---|
| Mean accuracy | 72.65% | 71.93% | 55.78% | 50.00% |

At tick 1, clearing e costs 8.56 points versus 7.41 for resetting g. At tick 4 these losses are 0.72 and 16.86 points. What to protect depends on both the time of the handoff and the task.

## 8   Does the action alter the loop?

The environment has four penalty levels coupled to six internal bits. Two 256-state blocks implement two externally selected goals g. Ordinary ticks require x_A XOR u for a fair input u. Ticks 12 and 18 query a long-term bit. Tick 20 requires the initial rare event R0 XOR u XOR g. Errors increase the risk of noise on subsequent actions. Rewards for correct responses are 1, 3 and 10, with the negatives for errors. The 24-tick return uses discount 0.95.

### Four routes to the actuator

Allocate (3,1,3,1,5,5) storage bits in the order x_A, m_A, x_B, m_B, L, R. Independent bit noise is 0.10, rising to 0.18 for one bit of the group being transferred. Each group is read by majority vote. Just before tick 20, the intervention resamples the four fast bits uniformly while retaining L, R and the environment. We score the actual actuator. The last column is the unperturbed return at g = 1.

| Route | g = 0 | g = 1 | g = 1, reset | Return |
|---|---|---|---|---|
| Disconnected display | 50.00% | 50.00% | 50.00% | 13.145 |
| Rigid override | 78.57% | 21.43% | 21.43% | 10.844 |
| Goal-sensitive direct read | 78.57% | 78.57% | 78.57% | 15.445 |
| Relay through m_B | 73.25% | 73.25% | 50.00% | 15.017 |

### What the controls separate

The detached display itself achieves 77.69% on its event check. It cannot improve the actuator. The direct read survives the fast-bit reset, responds to a goal intervention and changes the environment. A reset test alone fails to distinguish a detached display from a working direct reflex.

With three physical bits per logical cell, both direct and relay reads score 61.80%. At tick 19 the relay reads the current R, whereas the direct path reads R after one more update. One path passes through m_B noise and the other through R noise. Equal protection equates their effects. Under unequal protection the ratio of accuracy biases is 0.8/0.98288.

> The original run set R0 = 0. Reversing the stored bit and the target together reproduces the table for both allocations to within 10^(-12). Goal sensitivity here is built into a rule. The agent does not learn the task or choose its own goals.

Source   round25.py and controls.py. The readout routes are engineered controls. This experiment does not infer an agent's intentions.

## 9   Lineage requires a process record

Common inputs can make two isolated devices remember the same words. Common randomness can even synchronize them. A more informative audit writes a private randomized event at the old site, excludes replay through the environment and tests the new site for information. Separate, one-sided interventions test whether either side still affects the other's future distribution.

| Event | Operational question | Still unresolved |
|---|---|---|
| t_dup | Do two sets carry the ancestry? | Can both run? |
| t_pot | Could each run if isolated? | Have both run? |
| t_exec | Have autonomous updates split? | Have actions diverged? |
| t_act | Have actions diverged externally? | Does each have private history? |
| t_unique | Does each have new private events? | Must merging lose data? |
| t_loss(C,F) | Do capacity C and rules F force loss? | Has the past fork been undone? |

Some events can coincide or never occur. Their order depends on the implementation. An audit must count unauthorized activity too. A write quorum limits recognized commits while a second machine might still compute privately. Permission, recoverability, correction and physical execution pose separate questions.

In a scripted example the first five ticks introduce a backup, latent processing capacity, separate execution, opposite actions and independent events. Four ancestral bits plus two independent bits have six bits of entropy. A five-bit store loses at least one bit about this target. Six bits suffice. The past fork occurred in either case.

### An old value during transfer

The two channel states have error rates 0.01 and 0.50. The chance of moving from good to bad is 0.045 per tick, from bad to good 0.20. The queue holds four writes. Each tick admits a write with probability 0.10, with a 64-tick cap. Pending writes occupy 23.16% of measured transfer ticks. Of those pending ticks, 56.83% are bad, versus 18.37% at initialization.

| Write semantics | Old value | Cross if pending | Probe every tick |
|---|---|---|---|
| Independent fair value | 88.42% | 93.32% | 93.32% |
| Flip relative to original, 20% | 95.37% | 93.32% | 97.19% |
| Cumulative flips, 20% each | 94.24% | 93.32% | 96.61% |

Read accuracy only. At most two errors among twelve probes allow a remote read. Communication costs differ. Overflow probability is 0.1382%, timeout about 4.72 × 10^(-7). The timeline definitions above are independent of this queue model.

## 10   Lossless memory, conflicting choices

### Both branch states fit

Clone one sample of (e,g) after tick 4. Each branch then evolves independently. Before each update from ticks 5 to 12, write 1 into the first episode slot and 0 into the second. At tick 12 freeze preferences for the decision task. For state indices i and j, Z = 12i + j stores every ordered pair of the two 12-state systems in eight bits. This lossless encoding preserves current states. It cannot recover every experience the systems have already forgotten.

### Proposition 4. A single action slot

Let P and Q be two policies conditional on a common observed context z. The merged controller S may use z and randomize. Measure the larger of its two expected total variation distances, with the same context distribution in each expectation. TV is half the sum of absolute probability differences.

```text
min_S max{E TV(P,S), E TV(Q,S)} = E TV(P,Q) / 2.
```

Proof. Apply the triangle inequality at each context and take expectations. The larger distance is at least their average. The pointwise midpoint S = (P + Q)/2 attains equality. The argument also applies to distributions on complete stopped trajectories when a controller can draw a role once and remember it.

### Three policies on 202 stopped paths

The branch probabilities of stepping right average 0.80623 and 0.19377. Averaging them within each pair attains the minimum first-action risk 0.30623. Start at zero and move one step left or right. Reaching either boundary at ±4 within eight ticks wins. All three policies below use the same conditional first-action law.

| Policy | Subsequent choices | Worst trajectory TV | Success |
|---|---|---|---|
| Tick mixture | Redraw at the mean each tick | 0.650565 | 36.83% |
| Role lock | Select one branch once | 0.466515 | 83.45% |
| Direction lock | Repeat the first direction | 0.566296 | 100.00% |

Randomization at initialization and during play have different memory requirements [18]. A persistent role retains temporal dependence. This explains a 46.62-point gap between the first two rows. Direction lock benefits from a task that rewards either boundary. The next question is how much performance can vary even at the minimum distance. Supplement S1–S3 answers it.

round26.py enumerates the path distributions. Lean checks the finite integer distance argument and counts 202 stopped paths. A fair walk wins on 92 of 256 full action strings, giving 23/64.

## 11   A conditional answer about handoff

### A growing reference system

Someone might want to offload memory in order to think about more things at once. Comparing every future decision to that person's pre-extension behavior would count new skills as errors. A better reference for retirement is an otherwise matched joint system with the old part still present, exposed to the same opportunities to learn. Change whether the old site is withdrawn. Compare the ability to solve unfamiliar problems, retain private events and revise goals. This counterfactual needs an explicit model. We cannot observe both continuations of one real life.

The same distinction matters for emotion. A person might gain the ability to regulate a feeling. In another scenario the feeling can no longer arise spontaneously or affect decisions. After withdrawing regulation, can an event still change attention, memory, action and later goals? Even complete recovery of these observable effects leaves open whether the experience is the same. We assign no automatic benefit to making emotions adjustable.

### A candidate procedure with rejection tests

Let the extension take on new tasks whose outcomes affect subsequent behavior. Before withdrawing a component, search for two states that would leave identical surviving resources and require different futures. A collision calls for a richer representation or retention of the dependency. Exercise ordinary updates, rare prompts, private events and slow preferences. Track which components can actually execute independently.

| Evidence | What it supports | What remains open |
|---|---|---|
| Matched range and timescale | No flagged excursion | Same process law? |
| Same observed process law | Statistical agreement | Hidden branches or probes? |
| Tested interventions and lineage | A stated process standard | Same first-person subject? |

A sample that stays in a normal range need not follow the reference distribution. A variable fixed at 0.5 and a uniform draw on [0,1] share the same mean but have different variances. Conversely, a detectable statistical difference does not by itself settle personal identity.

### Conclusion

Extension makes participation testable. Handoff also requires preservation and use of the future distinctions that matter for a specified task. We can rule out particular implementations. We have no estimate of which real procedure would preserve experience. Counting a process that passes these tests as the same subject would require an explicit philosophical bridge.

> Similarity relates two states. Continuity concerns how one state becomes the next.

## S1   How much choice remains at minimum TV?

New analysis in the English edition   /   Finite joint distributions with fixed prefix masses

Section 10 finds one TV-optimal policy. Does the minimum distance determine a successful policy? This supplement asks for the entire attainable range of success, allowing an arbitrary history-dependent controller. Related TV optimization and interval-mass methods appear in [16,17]. The formulation below specializes those ideas to a reflection-symmetric pair and a prescribed prefix law.

### Set-up

An atom i is a pair (context, complete stopped path). P and Q now denote joint probability vectors with the same context marginal. Thus TV(P,S) equals the expected conditional TV whenever S preserves that marginal. W is the set of winning atoms and F its complement. Define

```text
M = (P + Q)/2        h_i = |P_i − Q_i|/2        r* = TV(P,Q)/2
R(S) = max{TV(P,S), TV(Q,S)}                J(S) = S(W).
```

Fix a partition into cells c. In our application each cell fixes the context and the first k actions, taking the entire path if it ended sooner. Require S(c) = M(c) for every cell. A motion from M therefore preserves the whole joint law of each observed prefix, including shorter prefixes.

Assume a permutation of atoms that is its own inverse. It exchanges P and Q, maps cells to cells, and sends successes to successes. In the walk this operation exchanges the branches, reflects both preferences about 1.5 and reverses every step. The symmetric starting distribution and opposite event injections give equal mass to paired contexts.

### Proposition S. The minimum-radius interval

Write w_c and f_c for the sums of h on winners and failures in cell c. Put G = sum_c min(w_c,f_c). Then

```text
{J(S) : R(S) ≤ r*, S(c) = M(c) for all c} = [J(M) − G, J(M) + G].
```

At minimum risk, the two TV distances must both equal r*. Equality in the sum of absolute-value triangle inequalities therefore holds at each coordinate. Every S_i lies between P_i and Q_i. A cell can gain no more winning mass than its upward allowance w_c or its removable failure mass within the band f_c. The same argument bounds a decrease.

To reach the upper endpoint, shift min(w_c,f_c) within each cell from failures to winners, in proportion to h on each side. Leave zero-budget cells alone. Reversing the shift attains the lower endpoint. Reflection makes the two distances equal, and coordinatewise band membership fixes their sum. Convex mixtures fill the interval.

## S2   Paying for additional success

### Exact upper frontier for this class of problems

Use the same symmetry and cell constraints. Each cell containing a winning atom can move at most b_c = M(c ∩ F) to success. Put b_c = 0 when there are no winning atoms. Define three nonnegative amounts for each cell.

```text
g_c = min(w_c, f_c)
t_c = min{b_c, max(w_c, f_c)} − g_c          u_c = b_c − g_c − t_c
```

Let G, T and U denote their respective sums. For an excess radius d ≥ 0, the maximum achievable success under R(S) ≤ r* + d is

```text
J_max(d) = J(M) + G + min(2d, T) + min((2d − T)₊ / 2, U).
```

The positive part of y is max(y, 0). The three increments correspond to transfers that leave both sides inside their coordinate bands, exceed one side's band, or exceed both.

### Derivation

Write O for the sum of distances of the S_i from their intervals [M_i − h_i, M_i + h_i]. On each atom the excess over the triangle inequality is twice this distance in absolute-value units. Thus

```text
TV(P,S) + TV(Q,S) = TV(P,Q) + O,             O ≤ 2d.
```

If the winning mass of cell c changes by x, the failure mass changes by −x. The two sides contribute at least max(0, |x| − w_c) + max(0, |x| − f_c) to O. Negative changes cannot raise the objective or release budget. For a positive change up to b_c, first fill winners up to their upper limits and remove mass from failures down to their lower limits. On either side that exhausts its interval allowance, continue beyond that band as needed. There is always a winning coordinate to receive mass, and the remaining failing mass covers the withdrawal.

This realizes the bound with marginal costs 0, 1 and 2 per unit of additional success. Fill the zero-cost transfers, then those costing one, then those costing two. Each cell's earlier segments precede its later segments. Average any resulting law with its reflected image. This preserves success and feasibility and equalizes branch distances, so the budget on their sum suffices. These two bounds give the formula.

Frontier.lean checks the integer-scaled interval identity and necessary cell bounds. The attainment, symmetry and allocation arguments on this page are mathematical proofs in prose.

## S3   A constructive check and a failure case

| k | Minimum | Maximum |
|---|---|---|
| 0 | 0.722546 | 0.946523 |
| 1 | 0.723004 | 0.946065 |
| 2 | 0.723289 | 0.945780 |
| 3 | 0.723792 | 0.945277 |
| 4 | 0.728838 | 0.940231 |
| 5 | 0.732621 | 0.936448 |
| 6 | 0.773920 | 0.895149 |
| 7 | 0.804455 | 0.864614 |
| 8 | 0.834534 | 0.834534 |

Table. Range of success at the minimum worst-branch TV. Each k fixes the joint law of the first k actions in every context to that of the role mixture. At k = 8 the whole trace law is fixed.

| Prefix k | Minimum | Maximum | Ceiling at any radius | Radius for ceiling |
|---|---|---|---|---|
| 0 | 72.25% | 94.65% | 100.00% | 0.493972 |
| 1 | 72.30% | 94.61% | 100.00% | 0.494083 |
| 4 | 72.88% | 94.02% | 100.00% | 0.506647 |
| 6 | 77.39% | 89.51% | 92.38% | 0.482749 |
| 8 | 83.45% | 83.45% | 83.45% | 0.466515 |

At k = 1 the gain over role lock is 11.153 percentage points at unchanged risk 0.466515. Direction lock attains 100% at risk 0.566296. The best law can attain that same success at 0.494083. At k = 6, some fixed prefixes cannot reach a boundary in time, even at unlimited distortion.

### Implementation and limits

For each context and observed prefix, divide each child's mass by its parent's. This implements the law online without seeing future random draws. The task has no exogenous disturbances after the choice of context. An arbitrary joint law may be impossible to implement in a reactive world with future observations. Complexity and controller memory are unconstrained here.

Without the symmetry hypothesis the claimed interval can overstate what is possible. For P = (0.8,0.2) and Q = (0.2,0.8), mark only the first atom as a win and use a single cell. At radius 0.3 the only feasible success is 0.5. The coordinate band alone would allow 0.2 to 0.8.

We checked 54 linear programs for the walk, then repeated them on all 64 positive-mass contexts before pooling equal preference pairs. The largest absolute objective error was below 2 × 10^(-12). We also tested 48 other symmetric finite examples. The repository includes an executable policy for k = 1.

## 12   References and related work

Titles are linked. Published work, preprints, and project records have different evidentiary status.

[1. Clark, A. and Chalmers, D. J. (1998). The Extended Mind. Analysis 58(1), 7–19.](https://www.consc.net/papers/extended.html)

[2. Sotala, K. and Valpola, H. (2012). Coalescing Minds: Brain Uploading-Related Group Mind Scenarios. International Journal of Machine Consciousness 4(1), 293–312. DOI 10.1142/S1793843012400173.](https://research.ics.aalto.fi/publications/bibdb2012/public_pdfs/CoalescingMinds.pdf)

[3. Chalmers, D. J. (2014). Uploading: A Philosophical Analysis. In Intelligence Unbound. DOI 10.1002/9781118736302.ch6.](https://www.consc.net/papers/uploading.pdf)

[4. Wiley, K. B. and Koene, R. A. (2016). The Fallacy of Favoring Gradual Replacement Mind Uploading Over Scan-and-Copy. Journal of Consciousness Studies 23(3–4), 212–235. arXiv:1504.06320.](https://arxiv.org/abs/1504.06320)

[5. Flesher, S. N. et al. (2021). A brain-computer interface that evokes tactile sensations improves robotic arm control. Science 372, 831–836. DOI 10.1126/science.abd0380.](https://pubmed.ncbi.nlm.nih.gov/34016775/)

[6. Shalizi, C. R. and Crutchfield, J. P. (2001). Computational Mechanics: Pattern and Prediction, Structure and Simplicity. Journal of Statistical Physics 104. arXiv:cond-mat/9907176.](https://arxiv.org/abs/cond-mat/9907176)

[7. Abadi, M. and Lamport, L. (1991). The Existence of Refinement Mappings. Theoretical Computer Science 82(2), 253–284.](https://www.sciencedirect.com/science/article/pii/030439759190224P)

[8. Rubenstein, P. K. et al. (2017). Causal Consistency of Structural Equation Models. UAI, PMLR R15, 151–160.](https://proceedings.mlr.press/r15/rubenstein-17a.html)

[9. Teng, D. From Carbon to Silicon: A Gradual Route to the Substrate Migration of Intelligent Agents. PhilArchive manuscript, FCTHAS.](https://philarchive.org/archive/FCTHAS)

[10. Blumberg, M. (2026). Mind Uploading and Consciousness Replication: A Typed Ladder for State Capture, Functional Equivalence, Causal Continuity, and Personal Identity. Preprint v1.0, 13 August. DOI 10.5281/zenodo.21925369. Public abstract and metadata reviewed.](https://pub.svgn.io/papers/paper-99/)

[11. Moore, E. F. (1956). Gedanken-Experiments on Sequential Machines. In Automata Studies, 129–153.](https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf)

[12. Littman, M. L., Sutton, R. S. and Singh, S. (2001). Predictive Representations of State. Advances in Neural Information Processing Systems 14.](https://proceedings.neurips.cc/paper_files/paper/2001/file/1e4d36177d71bbb3558e43af9577d70e-Paper.pdf)

## 13   Sources and verification boundaries

[13. Han, J. et al. Reliability evaluation of logic circuits using probabilistic gate models. Microelectronics Reliability. DOI 10.1016/j.microrel.2010.07.154.](https://doi.org/10.1016/j.microrel.2010.07.154)

[14. Johnson, M. K., Kim, J. K. and Risse, G. (1985). Do alcoholic Korsakoff’s syndrome patients acquire affective reactions? Journal of Experimental Psychology: Learning, Memory, and Cognition 11(1). PMID 3156951.](https://pubmed.ncbi.nlm.nih.gov/3156951/)

[15. Feinstein, J. S., Duff, M. C. and Tranel, D. (2010). Sustained experience of emotion after loss of memory in patients with amnesia. PNAS. DOI 10.1073/pnas.0914054107.](https://pubmed.ncbi.nlm.nih.gov/20385824/)

[16. Charalambous, C. D. et al. Extremum Problems with Total Variation Distance and their Applications. arXiv:1301.4763.](https://arxiv.org/abs/1301.4763)

[17. Destercke, S., Dubois, D. and Chojnacki, E. (2008). Unifying Practical Uncertainty Representations: I. Generalized P-Boxes. See the discussion of probability intervals. arXiv:0808.2747.](https://arxiv.org/abs/0808.2747)

[18. Main, J. C. A. and Randour, M. Different Strokes in Randomised Strategies: Revisiting Kuhn’s Theorem under Finite-Memory Assumptions. arXiv:2201.10825.](https://arxiv.org/abs/2201.10825)

### Software compared

[G1. leanprover-community/mathlib4. Function.FactorsThrough and Function.factorsThrough_iff.](https://leanprover-community.github.io/mathlib4_docs/Mathlib/Logic/Function/Basic.html#Function.factorsThrough_iff)

[G2. asbest/MindUpload. TransitionEngine in simulation/index.html.](https://github.com/asbest/MindUpload/blob/main/simulation/index.html)

[G3. zhengbojin/COST. Statement and hypotheses of stability_iff_ACK.](https://github.com/zhengbojin/COST/blob/main/COST/Stability.lean)

[G4. A5omics/consciousness-research. Thomas Ryan, What Must Be Preserved?](https://github.com/A5omics/consciousness-research)

[G5. FMZennaro/CausalAbstraction. Code and tutorials on causal abstraction.](https://github.com/FMZennaro/CausalAbstraction)

### Scope of the checks

The archive includes 18 Lean statements from the first edition and four additional integer inequalities or identities. Only Std is imported. The classical existence argument uses choice. Probability semantics, entropy, real-valued optimization, numerical experiments and any claims about physical brains are outside these proof files.

The original question came from hg. Gemini contributed analogies and experimental proposals, including the river analogy. ChatGPT developed the manuscript and executable checks. This working paper has not undergone peer review. It claims no priority for the general mathematical methods. Public materials were consulted on 23 December 2026.
