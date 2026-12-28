"""Assignment 1: Parametric RGB Composition and 3D Surfaces."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# PARAMETERS - change these to get a different expression
canvas_size = 400          # pixels per side (sharpness only)
seed = 67                  # new seed = rings start at new positions

center_r = (0.23, 0.27)    # (x, y) centre of the red rings
center_g = (0.44, 0.53)    # (x, y) centre of the green rings
center_b = (0.72, 0.78)    # (x, y) centre of the blue rings

ring_freq = 12             # rings per unit length
freq_step = 5              # thickness relationship ratio
circle_size = 25           # how far the rings reach before fading (thickness)
sharpness = 1              # low gives soft egde, and high gives hard egde (shouldnt be >1)
height_scale = 0.2         # vertical stretch amplitude (for the 3D view )


rng = np.random.default_rng(seed)       # Random Phase
phases = rng.uniform(0, 2 * np.pi, 3)   


def make_pattern(size, freq):               #Return x, y, RGB image and height for one resolution and frequency
    coords = np.linspace(0, 1, size)
    x, y = np.meshgrid(coords, coords)

    channels = []
    for i, (cx, cy) in enumerate([center_r, center_g, center_b]):
        distance = np.sqrt((x - cx)**2 + (y - cy)**2)                       # pixel Distance to center
        wave = 0.5 + 0.5 * np.cos(2 * np.pi * (freq + i * freq_step) * distance + phases[i])  #wave from 0 to 1
        rings = wave**sharpness                                     # high sharpness exponensial thins lines. 

                                                                    
        envelope = np.exp(-distance**2 / (2 * circle_size**2))         # Gaussian envelope that fades the rings out

        channels.append(rings * envelope)                               # save the colour

    rgb = np.stack(channels, axis=-1)                               # shape (N, N, 3), values 0-1
    height = rgb.mean(axis=-1)                                      # getting average of colour
    return x, y, rgb, height                                        # get x, y, rgb and height


output_dir = Path(__file__).resolve().parent / "images"             # images folder becomes directory for images

x, y, rgb, height = make_pattern(canvas_size, ring_freq)                # create the patterns
plt.imsave(output_dir / "my_pattern.png", rgb, origin="lower")          # Plot the patterns 
print("Shape:", rgb.shape, "RGB range:", rgb.min(), rgb.max())          # Print RBG values
print("Height range:", height.min(), height.max())                      # hight domain
print("Seed:", seed, "Phases (R, G, B):", np.round(phases, 3))          # Print information 

# Numerical check: red value in the red centre 
# distance = 0 there, so red should equal (0.5 + 0.5*cos(phase))**sharpness
_, _, check_rgb, _ = make_pattern(101, ring_freq)
observed = check_rgb[round(center_r[1] * 100), round(center_r[0] * 100), 0]
expected = (0.5 + 0.5 * np.cos(phases[0]))**sharpness
print("Red at its centre:", observed, "expected:", expected)

# Figure 1: the three passes and the combined RGB 
channel_fig, axes = plt.subplots(2, 2, figsize=(8, 8))              # making a 2x2 canvas with plots sized 8x8
titles = ["Red pass", "Green pass", "Blue pass", "RGB pass"]        # naming each pass
for i, axis in enumerate(axes.flat):                                
    if i < 3:
        image = np.zeros_like(rgb)
        image[..., i] = rgb[..., i]                                 # produce only one colour pass in plot 0,1,2
    else:
        image = rgb                                                 # the last plit (3) becomes rbg
    axis.imshow(image, origin="lower", extent=(0, 1, 0, 1))         # axis labesl xy from 0-1
    axis.set(title=titles[i], xlabel="x", ylabel="y")               # title and axis name
channel_fig.tight_layout()                                          # no overlapping
channel_fig.savefig(output_dir / "channels.png", dpi=180)           # save figure

# Figure 2: 3D surface 
step = 2                                                            # every 2nd sample in the 3D view, so it is not too slow
surface_fig = plt.figure(figsize=(8, 6))                            # figure size 8x6
ax = surface_fig.add_subplot(projection="3d")                                   # 3D-akse
ax.plot_surface(x[::step, ::step], y[::step, ::step], height[::step, ::step],   # x, y and height
                facecolors=rgb[::step, ::step], rstride=1, cstride=1,           # Colour points 
                shade=False, linewidth=0, antialiased=False)                    # no shades
ax.set(xlabel="x coordinate", ylabel="y coordinate",
       zlabel="Mean of R, G, B", zlim=(0, 1))                                   # labeling
ax.set_box_aspect((1, 1, height_scale))
ax.view_init(elev=45, azim=-60)
surface_fig.savefig(output_dir / "my_surface.png", dpi=180)                     # save 3D plot

plt.show()                                                                      # open all windows 
plt.close("all")                                                                        