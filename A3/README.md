# Assignment 3: Adaptive Surface Panelization

![Adaptive_panelization.gh](gif/subdivision.gif)

[Download my Grasshopper Script](ACD_assignment_3.gh)
## Run Instructions

![Adaptive_panelization.gh](images/HiRes.png)
#### _To run the scripts, slider like the ones shown in the picture should be applied accordingly (float and interger). Surface output from the "Surface Generation" should be connected to the surface input of "Adaptive_panelization"_


## Algorithm (PSEUDO CODE)

#### Validate grid and division counts

#### Build U, V mesh and heightmap

#### Generate NURBS surface and sample points
#### New Surface function = (a * (0.6 * U + 0.8 * np.sin(np.pi * (1.3 * U + 0.7 * V)) * np.cos(0.5 * np.pi * V)))

#### Create initial normalized U, V grid

#### Build panels and calculate areas, and average gaps

#### Score all the individual U and V strips (rows and coloums)

#### Pick worst strip and midpoint

#### Split grid at the chosen strip and rebuild panels

#### Output panels, errors, and stats until tolerance is met


## Settings

### Height field, amplitude and XY footprint
#### Asymmetric sin/cos height field with amplitude = 8.4, XY footprint X ∈ [0, 16.3] (depth = 16.3), Y ∈ [0, 20.6] (width = 20.6)


### Source point spacing and resulting sample counts
#### 20 × 20 source point grid (nu = 20, nv = 20; normalized spacing 1/19 in U and V), 15 × 6 surface sample grid (u_div = 15, v_div = 6)


### Starting U and V quad counts for each run
#### u_count = 2, v_count = 2 (up to pass_limit = 6 refinement splits)


### Fit tolerance (model units)
#### 0.20 (can vary)


### Grasshopper gradient bounds
#### 0.0 to fit_tolerance (0.20)


### Strip ranking and tie-break
#### (max_gap + 0.5 * avg_gap) * total_area on strips with max_gap > 0.20; strict > keeps the first highest-scoring strip encountered (U column strips checked before V row strips)



## Comparison
### Tolerance = 0.50
![Adaptive_panelization.gh](images/Tolerance_0.50.png)
#### _Here very few iterations and total panels are needed before they all meet the tolerance_


### Tolerance = 0.20
![Adaptive_panelization.gh](images/Tolerance_0.20.png)
#### _Here almost double the panels and splitting are required to fufill the tolerance requirement_


### Tolerance = 0.05
![Adaptive_panelization.gh](images/Tolerance_0.05.png)
#### _Here almost 600 sub-panels are required to meet the surface fitting tolrance of almost 0._


## Development Record

- **Prediction**. Where did you expect the initial layout to fit poorly?
- **Revision**. Describe a change you made and explain its effect.
- **Checks**. Show one height-to-Z sample, the coarse quad count, and one verified strip decision.
- **Conclusion**. Explain which result you would keep and what you learned.

## AI Assistance Record

### For surface generation, no AI was used, and is done by following the lecure recording and lecture slides.

### For the Adaptive_Panelization some AI was used to help figure out the bigger def and for loops 
#### exmaple of promt used:
#### _i have defined new grasshopprt imputs as udiv and vdiv, so this no longer gives any issues. I would now like for us to extend to the code. I would like for it to happen in small step where i tell what i want and you help me integrate it into the code. Are you ready for this?_

#### _okay, my general goal is to increase the u_div and v_div depending on where its needed the most on the surface. i want this to happen with iterations, so that i end up having a sliderimput which counts iterations and for each iteration the most critical panel or row of panels are identified and is split into two "divs". Does this make sence?_

#### _The most critical panel should be found by combining the average distance from panel (fx center) to the closest point on the surface. And i would like to splite row/coloum_



### Tools and Scope

Name each interface, model/version where known, approximate date, mode (chat, autocomplete, or agent), purpose, and affected parts of the submission. Unknown details can be stated as unknown.

### Selected Interactions (1)

### Question was asked because I was having trouble solving the issue of the script only splitting U or V strips. 
#### _For the code i want it to split either row or colum where the highest error planes are located. So that the code checks which row or coloum has the (distance from surface) * (row/coloum area)_

### Answer:
#### _Python
#### def score_strip(panels, fit_tolerance):
####    """Return one score from a strip's panel gaps, areas, and fit tolerance.

####    Prioritizes strips with panels over fit_tolerance by weighting gap
####    deviation by the total area of the row/column strip.
####    """
####    if not panels:
####        return 0.0

####    tol = max(float(fit_tolerance), 1e-9)
####    max_gap = max(float(p["gap"]) for p in panels)
####    if max_gap <= fit_tolerance:
####        return 0.0

####    avg_gap = sum(float(p["gap"]) for p in panels) / len(panels)
####    total_area = sum(float(p["area"]) for p in panels)

####    # Combine peak and average normalized deviation, scaled by strip area
####    gap_weight = (max_gap / tol) + 0.5 * (avg_gap / tol)
####    return gap_weight * max(total_area, 1e-9)



### Selected Interactions (2)
### Question: _Ive made a mp4 video of the subdivision sequence. How can i get this into the README ?_

### Answer: _If your subdivision clip is short and you want it to loop automatically without clicking play—or if you view the README in tools/mirrors that do not render uploaded .mp4 players—convert the .mp4 to a .gif and add it with standard Markdown:_

---

## References
### ACD-Reference/dev_tools/markdown
### ACD-Reference/dev_tools/git
