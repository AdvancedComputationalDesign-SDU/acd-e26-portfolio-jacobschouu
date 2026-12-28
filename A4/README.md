# Assignment 4: Parametric Structural Canopy Documentation
![cover](images/Support_Side.png)
[Download the grasshopper script](parametric_canopy.gh)
## Table of Contents

- [Pseudo-Code](#pseudo-code)
- [Technical Explanation](#technical-explanation)
- [Design Variations](#design-variations)
- [Challenges and Solutions](#challenges-and-solutions)
  - [Development Record](#development-record)
- [References and AI Acknowledgments](#references-and-ai-acknowledgments)
  - [AI Assistance Record](#ai-assistance-record)

---

## Pseudo-Code

#### Main Pseudo-Flow
##### 1 - Construct Points
##### 2 - Displace them due to heightmap
##### 3 - Generate surface from those points
##### 4 - Panelize the surface
##### 5 - Extract panel area and vertices
##### 6 - Create target and find corrosponding panel vertices
##### 7 - Construct branching supports which spans between reference and target vertices

### Grasshopper Components 
![The 4 Grasshopper Components](images/Grasshopper_Components.png)
*There are 4 main components to this operation. First is "Surface Generation", second is "Adaptive Panelization", third is "Roots" and the forth is "Generate Supports"*


### Component Information Exchange
![Information Exchange](images/Pseudo_Information_Flow.png)
*This shows how each of the steps contributes inputs for later components*

### Generate Surface
![Generate Surface Outcome](images/Surface.png)

#### Psuedo Code (component)
##### 1 - Make 2D points array (x,y)
##### 2 - Define a heightmap to displace points virtically
##### 3 - Introduce rng whiting heighmap function for iterating
##### 4 - Construct Surface from points 

#### Inputs:
##### **width**            - The width of the point array
##### **depth**            - The depth of the point array
##### **uv_spacing**       - The distance in between the points
##### **height_scale**     - Amplitude of the heightmap funktion
##### **seed**             - Random number which is affecting the heightmap
##### **z_displacement**   - Vertical Displacement added to all points to place surface above ground

#### Outputs:
##### **Surafce**          - The generated surface



### Generate Panels
![Adaptization process](images/Panel_Animation.gif)
![Generate Panels Outcome](images/Surface_with_panel_and_vertices.png)

#### Pseudo Code (Adaptive Panelization)
##### 1 - Make a start UV grid from u_count and v_count
##### 2 - Find the 4 corner points on the surface for every grid cell
##### 3 - Make a panel from the 4 corners
##### 4 - Calculate the area of each panel
##### 5 - Calculate the gap from panel center to the surface
##### 6 - Give every row and column a score based on gap and area
##### 7 - Split the worst row or column at its midpoint
##### 8 - Rebuild the panels and repeat from step 5
##### 9 - Output the final panels and the unique panel vertices

#### Inputs:
##### **surface**          - The generated surface
##### **u_count**          - The amount division rows on surface
##### **v_count**          - The amount division coloums on surface
##### **pass_limit**       - Number of row/coloum split-iterations
##### **fit_tolerance**    - The allowed gap between panel centroid and surface (low tolorance)

#### Outputs:
##### **panel_surafce**    - The surface of each constructed panel
##### **panel_vertices**   - List of vertex (vertices) no duplicates



### Roots
***I didnt really have a good visualisation for this, but it just workds like closest point***
#### Pseudo Code (Snap Roots)
##### 1 - Get the surface, the points and the MD slider values as input
##### 2 - Read the U and V domain of the surface
##### 3 - Map each slider value (0-1) to a point on the surface
##### 4 - Find the closest input point to that surface point
##### 5 - Add the closest point to the list of roots
##### 6 - Repeat for every slider and output the roots

#### Inputs:
##### **surface**          - The generated surface
##### **lifted_points**    - This is the panel_vertices point cloud
##### **target_roots**     - The parametric uv location of the wanted support on the surface

#### Outputs:
##### **Roots**            - The corosponding panel_vertex (vertices) to the desired surface uv point



### Generate Supports
![Generate Supports Outcome](images/Support_attachments.png)
![Generate Support Sideview](images/Support_Side.png)

#### Pseudo Code (Branching Supports)
##### 1 - Find the base point on the ground below the MD slider point
##### 2 - Define a fork point straight above the base (top of the trunk)
##### 3 - Give every root its own group and add the closest free panel vertices
##### 4 - Make a branch agent (class) for each group, starting at the fork
##### 5 - Each branch checks if it should attach (one target left, max_depth reached or no more height)
##### 6 - If not, grow a new segment towards the center of its targets (angle, length and seed)
##### 7 - If the new segment goes through the roof, try to attach directly instead
##### 8 - Otherwise split the targets in two and make two child branches
##### 9 - Repeat from step 5 for every child (recursion)
##### 10 - When attaching, check that the tip touches the surface and does not pierce it
##### 11 - Prune misses and branches without any contact
##### 12 - Add the trunk and output support curves (data tree) and contact points

#### Inputs:
##### **surface**          - The generated surface (roof)
##### **panel_vertices**   - Panel corners, used as targets for the branches
##### **length**           - Length of the trunk and base length for the branches
##### **angle**            - Branch tilt from vertical (degrees)
##### **max_depth**        - Max number of recursion levels (1-6)
##### **seed**             - Random seed for small variations in angle and length
##### **ground_z**         - Height of the ground where the trunk starts
##### **roots**            - Selected vertices, one main branch per root
##### **uv_point**         - MD slider (0-1) that places the trunk under the surface

#### Outputs:
##### **support_curves**   - Branch curves as a data tree {main branch; depth}
##### **contact_points**   - Verified points where branches touch the surface



---

## Technical Explanation

#### 1 - Heightmap Generation
I make a 2D grid of U and V values (0-1) with NumPy, and calculate a height value for every point:

`f(U,V) = 0.6U + 0.8 · sin(π(1.3U + 0.7V) + p1) · cos(0.5πV + p2)`

The first part makes a slope and the second part makes the waves. The seed gives two random phase shifts (p1, p2), so the surface gets a different shape without changing the wave strength.

#### 2 - Point Grid Creation
The points are spread evenly over the footprint. Width goes along X and depth along Y, and uv_spacing decides how many points there are.

#### 3 - Point Grid Manipulation
The field values are turned into elevations with:

Z = z_placement + height_scale · f(U,V)

For the sample point at (width, 0), so U=1 and V=0:


#### 4 - Surface Construction
A NURBS surface (degree 3) is made through all the points. This is the roof surface.

#### 5 - Tessellation
The surface starts with a UV grid from u_count and v_count. For each panel the script checks the gap between the panel center and the surface. The worst row or column is split in the middle, until the gaps are within fit_tolerance or pass_limit is reached. The panel corners (panel_vertices) are used for the roots and as targets for the supports.

#### 6 - Support Structure Generation
The trunk starts on the ground below the MD slider point. From the top of the trunk there is one main branch per root. Each branch grows towards its targets and splits in two, until there is only one target left or max_depth is reached. A contact is only kept if the end is within 0.01 of the surface and the branch does not go through the roof. Branches with no contact are removed.

#### OOP - Tracing one instance
I use a class called Branch. Looking at main branch 1 (length = 20, angle = 34, max_depth = 4, seed = 9):

- **State:** It starts at the top of the trunk, has depth 1, length 15 (20 · 0.75) and 8 target vertices.
- **Decision:** It has more than one target and has not reached max_depth, so it does not attach yet. It grows a segment at about 34° (± 5°) and splits into two new branches with 4 targets each.
- **In the canopy:** It is seen as the first branch from the trunk, where it forks into two smaller ones.

---

## Design Variations

*(Include images and descriptions for one controlled comparison. Explain the difference between the two runs, or why two implementations of the same rule agree.)*

### Parameter Tables

*(Provide the exact parameter sets and seeds used for each run. Add or remove columns to reflect your implementation.)*

| Width | Depth | uv_spacing | height_scale | seed | z_placement | u_count | v_count | pass_limit | fit_tolerance | length | angle |  seed(2) | ground_z |

| A | 150.0 | 250.0 | 6 | 60.0 | 4 | 100 | 6 | 6 | 15 | 1.00 | 40.0 | 43.0 | 13 | 0 |

1. **Variation A — reference**
![Variation A](images/Variation_A.png)

| B | 150.0 | 250.0 | 6 | 25.0 | 8 | 75 | 2 | 2 | 29 | 0.25 | 18.0 | 32.0 | 9 | 0 |
2. **Variation B — comparison**
![Variation B](images/Support_attachments.png)

### Close-up of branch
![brach + target close-up](images/Close_up.png)

---

## Challenges and Solutions
### Examples

#### **Challenge 1** - To have the support hit the surface at the right spot. This was solved by introcusing a quick "closest point" code which could compare a random surface uv point to existing panel vertices. The thought was that the support had to be attached to a vertex "construction wise"

#### **Challenge 2** - If the height_scale becomes high it terminates too many support elements. One possible solution would be to have them see the surface as an opsticle which it has to manouvre around, but i couldnt get that to work

### Development Record

#### Intention and prediction
I wanted the surface, panels and supports to be connected, so the branches end in the panel vertices. I compare max_depth 2 and 4 with all other settings fixed. I expect 4 to give 8 targets per root instead of 2, so a more dense support structure with more contact points.

#### Meaningful revision
At first the branches went towards the four corners of the surface. I changed it so each root gets its own main branch, ending in panel vertices, and no vertex can be used twice.


---

## References and AI Acknowledgments

##### Python for CAD
- [Rhino.Python Guides](https://developer.rhino3d.com/guides/rhinopython/)
- [rhinoscriptsyntax reference](https://developer.rhino3d.com/api/RhinoScriptSyntax/)
- [RhinoCommon API](https://developer.rhino3d.com/api/rhinocommon/) - points, curves, NURBS surfaces and intersections

##### Mathematical functions and randomness
- [NumPy documentation](https://numpy.org/doc/) - meshgrid, linspace, sin/cos and random generator
- [Python random module](https://docs.python.org/3/library/random.html) - seeded variation in the branches

##### OOP and recursion
- [Python tutorial on classes](https://docs.python.org/3/tutorial/classes.html)

##### Previous work
- My own code from earlier assignments (recursive trees and adaptive panelization)

##### AI tools
- Claude (Anthropic) - help with writing, debugging and explaining code, and drafting report text

### AI Assistance Record

Follow the [AI policy](BRIEF.md#academic-integrity-and-ai-tool-use). If you used no AI, write **“I did not use AI tools for this assignment.”** and omit the tool/interaction prompts below. Retain the Development Record.

An attachment check, controlled comparison or chosen-agent state trace can support both records.

#### Tools and Scope

| **Interface** | Claude (Anthropic), chat interface |
| **Model** | Claude Sonnet 5.6 |
| **Date** | December 2026 |
| **Mode** | Chat |
| **Purpose** | Writing, changing and debugging code, explaining errors and drafting report text |


#### Selected Interactions

##### 1 - Seed changes the shape of the surface
**Prompt:** "Så i stedet for at sinuskurver bliver mere eller mindre intens, så vil jeg hellere have at den blive 'fazed' / shifted så den fremstår helt anderledes."
*(Instead of changing the wave intensity, I want the seed to phase shift it.)* (rough translation)

**Contribution** (surface generation, `heightmap`):
- Before: `r2 * 0.8 * np.sin(np.pi * (1.3 * U + 0.7 * V))`
- After: `0.8 * np.sin(np.pi * (1.3 * U + 0.7 * V) + p1)`

**Decision:** I rejected the first AI version with random factors, because the shapes looked too similar. I kept the phase shift.

**Check and learning:** I expected different seeds to move the peaks and valleys. I observed that shifting from amplitude addition to phase addition solved this issue. I learned the difference between amplitude and phase.

##### 2 - Branches end in panel points
**Prompt:** "Jeg skal bruge koden nu, men hvor den ender i de punkter som lige har skabt. Så jeg skal bruge et input som hedder 'roots'."
*(The tree must end in the points just created, using a "roots" input.)* (rough translation)

**Contribution** (supports):
- Before: for corner_uv in [(0, 0), (1, 0), (1, 1), (0, 1)]:
- After: groups = target_groups()

**Decision:** I accepted it, since the number of roots now controls the number of main branches.

**Check and learning:** I expected one main branch per root. I observed that this was true, and then it split into 2 for each added depth. I learned how outputs from one component control another.

