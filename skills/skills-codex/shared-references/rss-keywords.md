# RSS Controlled Keyword Vocabulary

**Source:** RSS 2027 submission form (OpenReview) Keywords field, supplied by the user on 2026-12-05 and checked the same day against the form definition. It is a **closed list**: the form offers these 24 subject areas and asks for "2 or 3 keywords in decreasing order of importance". Re-check the form before each submission — the list has changed between RSS editions.

**When to use:** whenever the target venue is RSS. ICRA / IROS use [`icra-keywords.md`](icra-keywords.md); RA-L uses [`ral-keywords.md`](ral-keywords.md); CoRL, NeurIPS, ICLR and CVPR are free-form.

**RSS keyword rules:**

1. **Select only from this list, and copy the strings verbatim** (`Grasping & Manipulation`, with the ampersand; `Robot Learning: Imitation Learning`, with the colon). A free-form term is never correct here.
2. **No LaTeX block.** Keywords live in the OpenReview form only. The RSS template has no keyword block, so never add `\keywords{}` or `\begin{IEEEkeywords}` to an RSS paper.
3. **No priority tiers and no character limit** — those belong to ICRA. RSS has no session-title role for a first keyword either.
4. **The first area drives reviewer assignment**, so it must name what the paper is *judged* on, not merely where its data came from. A paper routed on its application domain will be read by reviewers who cannot assess its methodological claim.
5. **Select 2 or 3 areas, in decreasing order of importance**, as the form asks.
6. **Too many areas dilutes routing** and invites reviewers from fields the paper does not serve. Select the areas a reviewer would plausibly self-identify with when asked to review this paper, and stop there.

---

## Full Vocabulary (24 areas, alphabetical)

### A–H

- Assembly, Logistics and Manufacturing
- Assistive, Entertainment and Service Robots
- Autonomous Vehicle Navigation & Mobile Robots
- Bioinspired Robots
- Control & Dynamics
- Cognitive Modeling & Knowledge Representation for Robots
- Field Robotics
- Formal Methods for Robotics
- Grasping & Manipulation
- Human-Robot Interaction
- Humanoid & Walking Robots

### M–R

- Mechanisms & Design
- Medical Robotics
- Multi-Robot & Networked Systems
- Robot Learning: Foundation Models
- Robot Learning: Reinforcement Learning
- Robot Learning: Imitation Learning
- Robot Learning: Model Learning
- Robot Learning: Datasets and Benchmarks
- Robot Modeling & Simulation
- Robot Perception, Sensing & Vision
- Robot Planning
- Robot State Estimation, Localization & Mapping

### S

- Soft Robots

---

## Selection Heuristics for Common Robotics Papers

Read the archetypes as strong priors, then adapt to what the paper actually claims. The first area listed is the one to make primary.

**Kinematics, dynamics or control-theoretic method (IK, trajectory generation, controller synthesis)**
→ `Control & Dynamics`, then the application area if the method is evaluated on one (`Grasping & Manipulation` for arms, `Autonomous Vehicle Navigation & Mobile Robots` for ground vehicles). Add `Formal Methods for Robotics` only if the paper proves or certifies a guarantee.

**Rigorous guarantees, verification, reachability, safety analysis**
→ `Formal Methods for Robotics` primary, plus `Control & Dynamics` (or the domain area) so that reviewers who know the underlying dynamical problem also read it. This pair is the usual home for certified-optimization and proof-carrying results.

**Policy learning from demonstrations (BC, diffusion policy, VLA)**
→ `Robot Learning: Imitation Learning`, plus `Grasping & Manipulation` (or the deployment domain). Use `Robot Learning: Foundation Models` only if a pretrained large model is the subject.

**Reinforcement learning for control, sim-to-real RL**
→ `Robot Learning: Reinforcement Learning`, plus `Robot Modeling & Simulation` if simulation fidelity is part of the contribution, else the deployment domain.

**System identification, calibration, kinematic or dynamic modeling**
→ `Robot Modeling & Simulation`, plus `Control & Dynamics` if the model is used for control.

**New dataset or evaluation suite**
→ `Robot Learning: Datasets and Benchmarks`, plus the domain area. RSS reviewers have been told to reduce the weight of benchmark-only work, so pair it with the substantive claim or consider whether the benchmark is really the contribution.

**Perception for a downstream task**
→ `Robot Perception, Sensing & Vision`, plus the task area. Do not add it if perception is only an input the method assumes.

## Anti-Patterns

- **Application area chosen for audience, not for content.** `Grasping & Manipulation` is wrong merely because a robot arm appears; if the arm is only a testbed for a kinematics method, `Control & Dynamics` is the honest primary area.
- **`Robot Learning: Datasets and Benchmarks` because a public dataset was used.** Using LeRobot / Open-X data does not make a dataset paper. This area routes to reviewers who will ask for benchmark methodology the paper does not have.
- **`Robot Learning: Imitation Learning` because the data is teleoperation.** Teleoperation logs are data; a paper that certifies IK solutions is not an imitation-learning paper unless it trains or evaluates a policy.
- **`Robot Planning` for anything that produces a configuration.** IK is kinematics, not planning; `Robot Planning` means search over action sequences.
- **Listing every area that touches the paper.** The form takes 2 or 3; spend them on the areas the paper is judged on.
- **A second area that duplicates the first.** `Robot Perception, Sensing & Vision` next to `Robot State Estimation, Localization & Mapping` is redundant unless the paper does both.
