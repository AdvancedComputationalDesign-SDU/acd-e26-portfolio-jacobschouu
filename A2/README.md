# Assignment 2: Fractal Generation Documentation
![cover photo](images/a2_brief_image.png)
## Table of Contents

- [Pseudo-Code](#pseudo-code)
- [Technical Explanation](#technical-explanation)
- [Geometric Influences](#geometric-influences)
- [Parameters & Seeds](#parameters--seeds)
- [Appearance Mapping](#appearance-mapping)
- [Experiments](#experiments)
- [Challenges and Solutions](#challenges-and-solutions)
- [Development Record](#development-record)
- [AI Assistance Record](#ai-assistance-record)
- [References](#references)

---
## Pseudo-Code

### Algorithm Specification

#### Intention
#### A tree that grows by splitting each branch into two smaller branches with slight random variation in angle and length, while pulling toward a target point and cutting away branches that hit a circle

#### Inputs and representation
#### 2D coordinates `(x, y)`, headings in degrees (`90°` is straight up), a depth counter (`depth`) starting at `0` up to `max_depth`, Shapely lines (`LineString`) and circles (`Point` with `.buffer()`), plus a fixed `seed` so runs can be repeated

#### Validate parameters and initialize seeded run
#### Checks that the settings are valid (for example `max_depth` between `0` and `10`), creates a repeatable random generator with `seed`, and starts at `depth = 0`

#### Check stopping conditions
#### Stops and returns `[]` if `depth` goes past `max_depth` or the branch gets shorter than `min_length`

#### Apply `growth_rule()` (Influence A + jitter)
#### When the attractor is enabled, turns the heading slightly toward it (`0.21`), then adds small random jitter to angle and length (clamped to at least `0.5`)

#### Build candidate segment and check `accept_segment()` (Influence B)
#### Computes the next endpoint, builds a line (`LineString`), and drops it if it touches or crosses the obstacle circle

#### Recurse into two child branches
#### Saves the line with its `depth`, shrinks the next length by `length_scale`, and calls the function again for the left and right branches (`±branch_angle`) at `depth + 1`

| Function | Inputs | Expected return |
| --- | --- | --- |
| `generate_fractal` | Start point, angle, length, depth, settings, scene, and `rng` | A new list of segments with `depth` (or `[]` if stopped/rejected) |
| `growth_rule` | Start point, angle, length, depth, settings, scene, and `rng` | Updated angle and length after optional pull and jitter |
| `accept_segment` | Candidate line, depth, settings, and scene | `True` to keep the segment, `False` if it hits the obstacle |
| `build_design` (supplied) | Settings and scene | Validates inputs, creates `random.Random(seed)`, starts at `depth = 0` |
| `draw_result` (supplied) | Plot axes, segments, and scene | Draws the tree, circle, and attractor marker |

---

## Technical Explanation

#### Recursion in plain terms
#### The code starts at `(0.0, 0.0)` pointing straight up (`90°`) with trunk length `42` and up to `7` levels. Each time a branch is created, it passes its endpoint as the start point for two slightly shorter child branches (`length_scale = 0.90`, angle `±42°`), stopping when `depth` exceeds `max_depth` or the segment is too short.

---

## Geometric Influences

#### Influence A — Attractor pull (`growth_rule`)
#### Checks where `start_point` is relative to `Point(35.0, 260.0)` and turns the heading slightly (`0.21`) toward it *before* creating the line.

#### Influence B — Obstacle pruning (`accept_segment`)
#### Checks whether the candidate line intersects the circle at `(-10.0, 85.0)` (radius `22.0`). If it does, that line—and any branches that would grow from it—are discarded.

#### Combined effect
#### In `baseline`, both are off so the tree grows freely. In `combined`, both are on, leaning the upper branches toward `(35, 260)` while clearing the area around the circle.




## Parameters & Seeds

| Figure | Axiom/Init | Depth | Angle Δ | Length L | Scale s | Active influences | Seed | Notes |

![Baseline of attempt 1](images/Att_2_BaseLine.png)
(1) | Attempt 1 - No Influence
| `(0, 0), 90°` | 5 | `25°` | 30 | 0.78 | None | 12 | `angle_jitter=1.5`, `length_jitter=0.1`, `min_length=1` |

![Baseline of final attempt](images/baseline.png)
(2) | Attempt 2 - No Influence
| `(0, 0), 90°` | 7 | `42°` | 42 | 0.90 | None | 67 | `angle_jitter=3.14`, `length_jitter=0.5`, `min_length=1` |

![Combined of final attempt](images/combined.png)
(3) | Attempt 2 - Yes Influence | `(0, 0), 90°` | 7 | `42°` | 42 | 0.90 | A (`0.21`) and B (`r=22.0`) | 67 | Attractor `(35, 260)`, obstacle `(-10, 85)` |

## Parameters Main Takeaway

#### **obstacles** - it's clear to see how big an impact both influences have. The obstacle, if places close to the first or second branch, will terminate halft the tree. And the attractor invites this spiraling effect.

#### **max depth** - is first of all very affected by the other parameters, but increasing the depth greatly enhance the caos of the final output.

#### **length, angle and length scale** - These are main parameters for determining how wide or compact the entire expression becomes. 

#### **jitters** - Has a great impact on the entire symmetry of the entire tree. Low jitter keeps relative sysymmetrymetri bot horizontal, vertical but also curved symmetry (like along the "spine")

```python
RUN = dict(
    seed=67,
    max_depth=7,
    angle=90.0,
    branch_angle=42,
    length=42,
    length_scale=0.90,
    min_length=1,
    attraction_strength=0.21,
    angle_jitter=3.14,
    length_jitter=0.5,
    influence_a_on=True,
    influence_b_on=True,
)
print("Run:", RUN)
```


## AI Assistance Record

### Tools and Scope

- **Interface / Model:** Gemini (version/model unknown), December 2026, chat mode.
- **Purpose & Scope:** Light troubleshooting and phrasing help only—specifically checking why the starter script did not open a plot window, confirming which lines control key parameters, and translating/simplifying parts of this `README.md` draft. Core geometry rules, parameter tuning (`length=42`, `length_scale=0.90`, `branch_angle=42`, `max_depth=7`, `seed=67`, `attraction_strength=0.21`), and final runs were handled directly in VS Code.

### Selected Interactions

1. **Starter run & `images/` output check**
   - **Request and response:** Asked in Danish why no plot window appeared and how to save outputs into the VS Code `images/` folder (`"Den plotter ikke et vindue med resultaterne. Og så vil jeg egenligt også gerne have at den ligger billederne i min VSC mappe som hedder 'images'"` / *"It doesn't plot a window with the results. And I would actually also like it to put the images in my VSC folder called 'images'"*). The response pointed out the unimplemented `generate_fractal()` stub and showed a complete recursive version exporting PNGs to `images/`.
   - **Contribution:** Affected the `generate_fractal()` block and `main()` export path in the Python script.
   - **Decision:** Kept the basic recursive structure and `images/` save path, but stripped out the extra runs and `.json` exports so the script stayed simple.
   - **Check and learning:** Ran the script myself in VS Code and confirmed `baseline.png` and `combined.png` appeared in `images/`. Learned how a stubbed function prevents `plt.show()` from ever being reached.

2. **Parameter lookup & beginner-friendly write-up**
   - **Request and response:** Asked for quick line references (`"Kan du hjælpe mig med at identificere hvilke linjer kode som justerer om obstacles er on eller off?"` / *"Can you help me identify which lines of code adjust whether obstacles are on or off?"*) and a simpler English wording for the documentation (`"det skal være på engelsk"` / *"it should be in English"*).
   - **Contribution:** Affected the `README.md` explanations rather than the core spatial math.
   - **Decision:** Adapted only short phrasing where the template felt overly dense, while keeping my own parameter choices and observations.
   - **Check and learning:** Cross-checked the cited parameter names against my script and inspected the resulting figures by eye.

---
