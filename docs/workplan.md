# Work plan 1: Attractor options in TD-MPC2

Status: **draft for review, no code written yet**
Decisions are logged in [dev/DECISIONS.md](dev/DECISIONS.md) (D-numbers) and assumptions in [dev/ASSUMPTIONS.md](dev/ASSUMPTIONS.md) (A-numbers). Build status is tracked in [dev/ROADMAP.md](dev/ROADMAP.md), where Block N below is milestone MN.

## 1. The question

Does giving a planning agent a persistent, attractor-based internal state let it form, hold and abandon goals better than simpler ways of doing the same thing?

TD-MPC2 learns a latent world model and plans a short way ahead with it, but it replans at every step and has no explicit representation of what it is trying to do. We add an option state `c`:

    c[t+1] = f(c[t], z[t])

`z` is the TD-MPC2 latent state. `c` remembers which attractor basin the agent is in, and `z` reshapes the landscape.

| Attractor property | Behaviour it should produce |
|---|---|
| Choosing a basin | Forming an intention |
| Hysteresis | Persisting through small disturbances |
| The current basin disappearing (bifurcation) | Abandoning the goal |

The policy and value function are conditioned on the option, `π(a | z, c)` and `Q(z, a, c)`. The dynamics stay `d(z, a)`, because an intention shouldn't change the physics.

## 2. The experiment

### Task

A 2D maze with a start stem, a choice point and two arms leading to goals of equal value. The agent moves continuously and its movement is noisy. Barriers also appear at random in some training episodes, so the agents have experienced them before the test.

### Agents

| | Agent | Option state | What the comparison isolates |
|---|---|---|---|
| A | Plain TD-MPC2 | none | Baseline |
| B | Memoryless | `c = g(z)` | Extra network without memory |
| C | Fixed-k | categorical, held for k steps | Commitment on a timer |
| D | GRU | ordinary recurrent state | Memory without built-in attractors |
| E | Attractor | Hopfield-style, `c = f(c, z)` | Commitment from attractor dynamics |

Agent D is an addition to our discussion. Without it, a win for E could simply mean that any memory helps.

### Probe tests (learning switched off)

1. **Free choice:** no disturbance.
2. **Push:** a brief shove towards the other arm. The chosen goal is still reachable, so the agent should hold.
3. **Block:** a barrier closes the chosen arm partway through. The agent should let go and switch.
4. **Brief block:** the barrier lifts after a few steps. This shows where each agent sits between holding and letting go.

Blocks are visible to the agent in the main test. In a secondary version the barrier is seen only from nearby, which also requires the agent to remember it.

### Predictions, written before any results

| Agent | Push | Block |
|---|---|---|
| A, B | Dithers or switches near the choice point | Switches, possibly with dithering |
| C | Holds | Persists too long, until the timer runs out |
| D | Uncertain | Uncertain |
| E | Holds | Lets go soon after the block |

### Measures

- **Main:** switches after a push, and steps taken to abandon a blocked goal. Both are needed, since an agent can do well on one by always holding or always switching.
- **Exploratory, from the mouse work:** does the time already spent on a goal make the agent slower to abandon it, at the same distance from the goal? Block times are randomised to avoid a known confound (Ott et al., section 6).
- **Supporting:** return, time to commit, path variability, and how well the option predicts the goal reached.

### What would count against the idea

The attractor must beat **both** the best fixed-k agent and the GRU on the hold/let-go trade-off, without a loss in return. If it doesn't, its dynamics aren't earning their complexity, and we report that.

## 3. Main risks

1. **Plain TD-MPC2 may already look committed.** One step to the left breaks the symmetry, so the agent's position acts as memory. TD-MPC2 also starts each plan from its previous one. The push test targets the first issue; for the second we run agent A with this warm start on and off.
2. **Return may not separate the agents.** When everything is visible, the best policy needs no memory. Any advantage should appear in behaviour under disturbance or in learning speed, so the main measures are behavioural.
3. **The planner may ignore `c`.** We test this directly: force each option and check that the destination changes (Block 5).
4. **Options may collapse** into one, or switch at every step. We monitor option use and duration throughout training.

## 4. Build blocks

For each block I explain the approach, build it, show you the result, and commit once you approve. **Gate** means we stop and decide whether to continue. Each block below is a milestone in [dev/ROADMAP.md](dev/ROADMAP.md), split there into small build blocks that follow the loop in [dev/README.md](dev/README.md).

### Block 0: Project setup
- Create `attractor_options/` with its own README, source, tests and configs, plus a conda environment.
- Add the setup and test commands to `CLAUDE.md`.
- **Done when:** one command installs the project and one runs the tests.

### Block 1: Maze
- Build the maze with noise, pushes, barriers and adjustable goal values, plus trajectory plots.
- Write three scripted agents: always hold, always switch, and an ideal one.
- **Done when:** the probe measures rank the scripted agents correctly. This checks the measures before any learning is involved.

### Block 2: Plain TD-MPC2 (agent A)
- Write a small PyTorch version for low-dimensional observations, following the official code. It should run on CPU or GPU, chosen by a config setting, since the server's GPU is shared and not always free.
- Check it on a standard control task, then on the maze.
- Time a full training run.
- **Done when:** it solves both tasks reliably across 3 seeds.
- **Gate:** is the maze solved, does agent A show any dithering to improve on, and can the server handle about 50 runs? If the runs are too slow, we make the agent or the training budget smaller. If the maze is the problem, we change it.

### Block 3: Attractor module on its own
- Build `f` as a leaky Hopfield update and plot its landscape. No RL yet.
- **Done when:** with two options it matches theory. There is one stable state for β < 2 and two for β > 2. At β = 4, switching happens at an input bias of about ±1.07, with the direction depending on history.
- This block doesn't depend on Block 2, so the two can be done in either order.

### Block 4: Connect options to TD-MPC2 (agents B to E)
- One shared interface, so the agents differ only in how `c` is updated.
- Store `c` in the replay buffer, and roll it forward inside the planner.
- **Done when:** all five agents train on the maze, and with the option input zeroed each one reproduces agent A.

### Block 5: Make the options meaningful
- Add a DADS-style reward: outcomes should be predictable within an option and different between options. All agents with options (B to E) receive it.
- Increase β gradually during training.
- **Done when:** forcing different options sends the agent to different goals.
- **Gate:** if options collapse or the planner ignores them, we fix that before running the experiment.

### Block 6: Run the experiment
- Freeze the predictions, measures and settings in a commit first.
- Train 5 agents with 10 seeds each, then run the probes. Each seed counts as one individual, as in an animal study.
- **Done when:** one script regenerates every figure from saved results.

### Block 7: Interpret and write up
- Compare the results with the predictions, the manuscripts and the animal literature.
- Choose the next project.

## 5. Links to the manuscripts

| Project element | Manuscript | Connection |
|---|---|---|
| A versus E | *The animal in AI*, Hierarchical models | Asks whether hierarchy is needed or whether "it can all be in chaining". This is a direct, small-scale test. |
| World model and planner | *The animal in AI*, Part 2 | A worked example for the planning and world-model chapters, which are still outlines. |
| Options as places to go | *The animal in AI*, Tier 5 | Tier 5 is a "multi-dimensional representation of behavioural options (goals?) in space". |
| Goals as reference signals (later) | *The animal in AI*, Perceptual control | `c` could become the desired perception that behaviour works to reach. |
| Basins and tipping points | *RL eco-evo-devo*, Plasticity in development | Waddington's valleys have the same mathematics. This is only an analogy: here the valleys shape decisions within a lifetime, not development. |

This project does **not** meet the manuscript's definition of an eco-evo-devo environment. It has no evolution or development, and the reward is hand-coded.

**Tomasello's agency tiers:** TD-MPC2 simulates actions but has no intention to protect or abandon. The attractor is meant to supply that missing part of the executive tier.

## 6. Related work

A short search found no paper combining attractor-based options with TD-MPC2. It was not a full review, so we can't claim novelty yet.

- [TD-MPC2](https://arxiv.org/abs/2310.16828) ([code](https://github.com/nicklashansen/tdmpc2)): the base algorithm.
- [DADS](https://arxiv.org/abs/1907.01657): predictable, diverse skills with planning over them. The source of the Block 5 objective.
- [IQL-TD-MPC](https://arxiv.org/abs/2306.00867): a TD-MPC hierarchy with continuous "intent" embeddings. The closest match found.
- [SPlaTES](https://rlj.cs.umass.edu/2025/papers/RLJ_RLC_2025_136.pdf): planning over skills, with TD-MPC2 learning the skills.
- [Ring attractors in RL](https://arxiv.org/abs/2410.03119): attractors used for action selection, not for options.

### Reference animal: the mouse

Based on search summaries and abstracts. Read the full papers before fixing the Block 6 predictions.

| Study | Finding | Use here |
|---|---|---|
| [Sweis et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6377599) | Mice, rats and humans become reluctant to quit as time invested grows, but only after an initial commitment | Closest match to holding a goal. Suggests the time-since-commitment measure in section 2 |
| [Ott et al. 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8836799) | A reward-maximising agent with no sunk-cost mechanism can show the same pattern, because long waits are mostly trials it already valued highly | Our blocks must come at random times set by us, not depend on the agent's behaviour |
| [Shamash et al. 2021](https://www.nature.com/articles/s41593-021-00893-7) | Mice learn to run straight to an obstacle's edge, and keep doing so after the obstacle is removed | Closest match for barriers and sub-goals. That persistence is a memory across trials, whereas `c` acts within one, so it is a better model for a follow-up maze |
| [Redish 2016](https://www.nature.com/articles/nrn.2015.30) | Rodents pause and reorient at choice points while deliberating, less so once behaviour is automated. The evidence found was mainly from rats | Comparison for dithering at the choice point |

No mouse version of the classic Tolman and Honzik blocked-path maze turned up in a short search.

## 7. Out of scope for now

- `c` as an explicit goal the agent works towards (perceptual control).
- A reflective tier that deepens or flattens basins according to confidence.
- Image observations, evolving `f`, and multiple agents.
