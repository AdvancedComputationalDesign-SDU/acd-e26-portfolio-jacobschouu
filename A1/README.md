# Assignment 1: Offset RGB Ring Interference and 3D Height Surface
![Cover Picture](images/Cover_Picture.jpg)
## Contents

- [Algorithm and Parameters](#algorithm-and-parameters)
- [Technical Explanation](#technical-explanation)
- [Results](#results)
- [Development Record](#development-record)
- [AI Assistance Record](#ai-assistance-record)
- [References](#references)

## Algorithm and Parameters

Visual question: How do three offset cosine ring fields with slightly stepped frequencies and a shared RGB-mean height mapping behave as both a 2D image and a 3D surface?

Pseudo-code / steps:
1. **Domain and grid:** Build 1D coordinates `coords = linspace(0, 1, N)` and form `(x, y) = meshgrid(coords, coords)`.
2. **Continuous channels:** For channel `i` in `{0, 1, 2}` (R, G, B) with centre `(cx_i, cy_i)`:
   - Compute `d_i = sqrt((x - cx_i)^2 + (y - cy_i)^2)`.
   - Compute `wave_i = 0.5 + 0.5 * cos(2 * pi * (freq + i * freq_step) * d_i + phase_i)`.
   - Apply sharpness: `rings_i = wave_i^sharpness`.
   - Apply Gaussian envelope: `env_i = exp(-d_i^2 / (2 * circle_size^2))`.
   - Channel value: `C_i = rings_i * env_i`.
3. **Randomness and RGB range:** Draw `phases` from `Uniform(0, 2*pi)` using `default_rng(seed)`. Stack into `rgb` of shape `(N, N, 3)`. Since `rings_i` is in `[0, 1]` and `env_i` is in `(0, 1]` for `circle_size > 0`, values stay in `[0, 1]` without extra clipping.
4. **Height mapping:** Compute `height = mean(rgb, axis=-1)` (so `z` is also in `[0, 1]`).
5. **Sampling, checks, and exports:** Export `my_pattern.png` (`origin="lower"`), `channels.png` (2x2 pass view), and `my_surface.png` (subsampled by `step = 2` on `x, y, height, rgb`). Run a `101 x 101` centre check for the red channel against `(0.5 + 0.5 * cos(phase_0))^sharpness`. (Note: `output_dir` expects `images/` to already exist unless `mkdir` is added.)

| Setting | Your recorded value or rule |
| --- | --- |
| Environment and execution | Python 3.x, NumPy, Matplotlib; run script directly (`python script.py`) — [fill in exact versions] |
| Domain and sampling | `x, y` in `[0, 1]`, `N = 400`, RGB shape `(400, 400, 3)` |
| Design parameters | `center_r=(0.23, 0.27)`, `center_g=(0.44, 0.53)`, `center_b=(0.72, 0.78)`, `ring_freq=12`, `freq_step=5`, `circle_size=25`, `sharpness=1`, `height_scale=0.2` |
| Randomness | `seed = 67`, `phases = rng.uniform(0, 2*pi, 3)` — [paste printed values from terminal] |
| Channels and value treatment | `C_i = ((0.5 + 0.5*cos(...))**sharpness) * exp(-d_i^2 / (2*circle_size^2))`; no explicit clipping |
| Height and display | `height = rgb.mean(axis=-1)`, `zlim=(0, 1)`, `box_aspect=(1, 1, 0.2)`, `elev=45, azim=-60`, `shade=False` |
| Sampling, boundaries, and orientation | Surface uses `step = 2` (`::2`), no cropping, `origin="lower"` on 2D exports |

## Technical Explanation

I wanted to make a composition where three ring patterns pull against each other along a diagonal instead of sitting on top of the exact same centre. Each RGB channel uses a radial cosine wave shifted by a seeded random phase, exponentiated by `sharpness`, and multiplied by a Gaussian envelope. Because `freq_step = 5`, the green and blue rings pack tighter than the red ones, so where they cross you get shifting colour fringes and moire-like bands instead of flat primaries.

Turning the mean of R, G, and B into `height` gives a rough relief map of where all three channels line up at once. I picked `seed = 67` with the current centres because the diagonal spread keeps the three cores readable while still letting them overlap in the middle.

The 2D RGB image keeps the exact channel separation and crispness (especially in `channels.png`), while the 3D surface shows the ridge structure. The trade-off is that the surface drops every second sample (`step = 2`) and squashes `z` with `height_scale = 0.2`, which hides fine ring peaks and can make bright single-channel areas look lower than a three-channel overlap.

## Results

### Selected Square RGB Image

The main feature from the interaction is the diagonal band of mixed colours where the three offset ring sets overlap, with `freq_step = 5` creating changing spacing across the frame. `channels.png` helps separate each channel's centre from the combined result.
![4 channels output](images/channels.png)
![Selected RGB composition](images/my_pattern.png)
*Figure 1: `400 x 400` RGB ring composition at `seed = 67`, `ring_freq = 12`, `freq_step = 5`, `sharpness = 1`.*

### Matching Colored Surface

![Surface derived from the same composition](images/my_surface.png)
*Figure 2: 3D surface with `height = mean(R, G, B)`, `x, y` in `[0, 1]`, `zlim = (0, 1)`, aspect `(1, 1, 0.2)`, `elev = 45`, `azim = -60`, subsampled by `step = 2`.*

This view reveals the 3D ridges where channels add up, but loses `N x N` micro-detail because of `step = 2`, hides occlusion from behind, and flattens height cues due to `height_scale = 0.2`.

### Three-Value Parameter Study

Fixed settings: `N = 400`, `seed = 67` (same `phases`), `center_r = (0.23, 0.27)`, `center_g = (0.44, 0.53)`, `center_b = (0.72, 0.78)`, `ring_freq = 12`, `freq_step = 5`, `circle_size = 25`, `height_scale = 0.2`.

Varied parameter: `sharpness` in `{0.5, 1, 2}` — [replace with your actual 3 saved images and note which one you re-ran if needed].

- **Prediction:** Lower `sharpness` (`0.5`) should make the rings look softer/wider; higher (`2`) should thin the bright crests and make darker gaps more dominant.
- **Observations:** [Fill in what you see in your 3 exports.]
- **Selection rationale:** I kept `sharpness = 1` as the final setting because it balances readable rings and smooth transitions without over-thinning the ridges.

## Development Record

- **Intention and prediction:** I started from a radial RGB interference setup and wanted to see how `sharpness` changes the contrast between the three centres. I expected `sharpness > 1` to pinch the rings thinner.
- **Meaningful revision:** In the script, `circle_size = 25` makes `exp(-d^2 / (2 * 25^2))` almost flat (`~1`) across `[0, 1]`, so it barely fades the rings at the edges. I left it in for this run, and a good next revision would be `circle_size` around `0.3–0.8` (plus `output_dir.mkdir(parents=True, exist_ok=True)`).
- **Study conclusion:** [Summarize the `sharpness` comparison once your 3 images are saved.]
- **Numerical and sampling checks:**
  - *Centre check:* Compared `check_rgb` on a `101 x 101` grid at `round(center_r[1]*100), round(center_r[0]*100)` against `(0.5 + 0.5*cos(phases[0]))**sharpness` — [paste observed vs. expected]. Note that `round(...)` is a nearest-grid approximation, not exact sub-pixel sampling.
  - *Resolution / surface check:* [Compare `400 x 400` vs. a finer grid like `800 x 800` with fixed `seed`, and note any visual difference between `step = 2` and full-grid `step = 1`.]
- **Learning and limitations:** I have a better feel for how phase + frequency step controls interference and how `rgb.mean` couples colour to height. Main limitations: `circle_size = 25` doesn't really act as a local fade on `[0, 1]`, `sharpness` isn't clamped in code (even though the comment says it shouldn't be `> 1`), and `images/` isn't auto-created.

## AI Assistance Record

- Used AI to draft the `README.md` structure and wording from the script and template.
- Verified/kept all parameter values, equations, and placeholders tied to my own local runs (did not invent terminal outputs or image observations).

## References

- NumPy & Matplotlib documentation for `np.meshgrid`, `np.cos`, `plt.imsave`, and `Axes3D.plot_surface`.
