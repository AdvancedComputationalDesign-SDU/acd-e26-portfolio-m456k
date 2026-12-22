"""Assignment 1: Two Stones, One Pond.

Two seeded circular waves fade with distance and interfere. Red and blue show
one stone each, green shows the strength of their sum, and the surface height
is the water level (R + B) / 2. Built on the course starter script; see
README.md for the algorithm, parameters and development record.
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# 1. Square grid: rows are y, columns are x.
canvas_size = 96
domain_size = 1.0
x_coords = np.linspace(0, domain_size, canvas_size)
y_coords = np.linspace(0, domain_size, canvas_size)
x, y = np.meshgrid(x_coords, y_coords)

# 2. Seeded stone positions and phases (values recorded in README.md).
seed = 42
rng = np.random.default_rng(seed)
stone_1_x = rng.uniform(0.2, 0.45)
stone_1_y = rng.uniform(0.3, 0.7)
phase_1 = rng.uniform(0, 2 * np.pi)
print("Stone 1 centre:", stone_1_x, stone_1_y, "Phase 1:", phase_1)
# Stone 2 is placed in the right half so the two ring systems overlap.
stone_2_x = rng.uniform(0.55, 0.8)
stone_2_y = rng.uniform(0.3, 0.7)
phase_2 = rng.uniform(0, 2 * np.pi)
print("Stone 2 centre:", stone_2_x, stone_2_y, "Phase 2:", phase_2)

# 3. One circular wave per stone: sine of the distance to the stone.
frequency = 10  # rings per unit distance
# Distance from every point to each stone:
distance_1 = np.sqrt((x - stone_1_x)**2 + (y - stone_1_y)**2)
distance_2 = np.sqrt((x - stone_2_x)**2 + (y - stone_2_y)**2)
# Gaussian fading: 1 at the stone, about 0.61 at fade_width.
fade_width = 0.3
envelope_1 = np.exp(-distance_1**2 / (2 * fade_width**2))
envelope_2 = np.exp(-distance_2**2 / (2 * fade_width**2))
# Circular waves with fading (-1 to 1).
wave_1 = envelope_1 * np.sin(2 * np.pi * frequency * distance_1 + phase_1)
wave_2 = envelope_2 * np.sin(2 * np.pi * frequency * distance_2 + phase_2)
interference = wave_1 + wave_2  # sum of both waves.

# 4. RGB channels (0 to 1).
red = 0.5 + 0.5 * wave_1   # stone 1
blue = 0.5 + 0.5 * wave_2  # stone 2
# Green shows strength of the combined waves
green = 0.5 * np.abs(interference)
canvas_rgb = np.stack((red, green, blue), axis=-1)
# Starter checks: shape, finite values and the [0, 1] range.
if canvas_rgb.shape != (canvas_size, canvas_size, 3):
    raise ValueError("Square RGB must have shape (canvas_size, canvas_size, 3)")
if not np.isfinite(canvas_rgb).all():
    raise ValueError("RGB values must be finite")
rgb_min = canvas_rgb.min()
rgb_max = canvas_rgb.max()
print("RGB range:", rgb_min, rgb_max)
if rgb_min < 0.0 or rgb_max > 1.0:
    raise ValueError("RGB values must be in [0, 1]. Inspect your fields and choose an "
        "explicit remapping, or document deliberate clipping before this check.")

# 5. Surface height is the average of red and blue.
# This combines the two waves: height = 0.5 + 0.25 * (wave_1 + wave_2).
# Green is not used for the height
height_field = 0.5 * (canvas_rgb[:, :, 0] + canvas_rgb[:, :, 2])
height_label = "Water level (R + B) / 2"
height_limits = (0.0, 1.0)  # fixed, so all surfaces use the same scale
# Starter checks: height shape, finite values and display limits.
if height_field.shape != x.shape:
    raise ValueError("Height must have the same shape as the coordinate arrays")
if not np.isfinite(height_field).all():
    raise ValueError("Height values must be finite; inspect your height mapping")
height_min = height_field.min()
height_max = height_field.max()
if height_limits is None:
    padding = 0.05 * max(height_max - height_min, abs(height_min), abs(height_max), 1.0)
    height_limits = (height_min - padding, height_max + padding)
if (not np.isfinite(height_limits).all()
        or height_limits[0] >= height_limits[1]):
    raise ValueError("Height limits must be finite and ordered from low to high")
if height_min < height_limits[0] or height_max > height_limits[1]:
    raise ValueError("Height limits must contain all heights; widen the limits")
print("Coordinates / height:", x.shape, y.shape, height_field.shape)
print("Shape:", canvas_rgb.shape, "Range:", canvas_rgb.min(), canvas_rgb.max())
print("Height range:", height_min, height_max, "Display limits:", height_limits)
print("Seed:", seed)

# 6. Show the RGB image on screen.
# origin="lower" puts y = 0 at the bottom
image_fig, image_ax = plt.subplots(figsize=(5, 5))
image_ax.imshow(canvas_rgb, origin="lower",
                extent=(0, domain_size, 0, domain_size), aspect="equal")
image_ax.set_title("Two stones, one pond")
image_ax.axis("off")
image_fig.tight_layout()

# 7. Start with the full grid. A larger step can alias fine patterns into false
# broad ripples.
sample_step = 1
plot_x = x[::sample_step, ::sample_step]
plot_y = y[::sample_step, ::sample_step]
plot_z = height_field[::sample_step, ::sample_step]
plot_rgb = canvas_rgb[::sample_step, ::sample_step]

surface_fig = plt.figure(figsize=(7, 5))
surface_ax = surface_fig.add_subplot(projection="3d")
surface_ax.plot_surface(plot_x, plot_y, plot_z, facecolors=plot_rgb,
                        rstride=1, cstride=1, shade=False, linewidth=0,
                        antialiased=False)
surface_ax.set(xlabel="x coordinate", ylabel="y coordinate",
               zlabel=height_label, zlim=height_limits)
# A shallow vertical display changes the appearance, not the stored heights.
surface_ax.set_box_aspect((domain_size, domain_size, 0.4), zoom=0.85)
surface_fig.subplots_adjust(left=0.02, right=0.86, bottom=0.10, top=0.98)

# 8. Save the image pixels (imsave) and the surface figure (savefig).
output_dir = Path(__file__).resolve().parent / "images"
output_dir.mkdir(exist_ok=True)
plt.imsave(output_dir / "my_pattern.png", canvas_rgb, origin="lower")
surface_fig.savefig(output_dir / "my_surface.png", dpi=180)

# 9. Same rule again for the parameter study and the finer grid.
# Only fade_width or the grid size changes. The formula from sections 3-4 is
# repeated here; section 10 checks that both copies give the same image.
fine_size = 2 * canvas_size - 1  # keeps every original sample
# Each pair is (fade_width, grid size): three study values, then the fine grid.
variant_settings = [
    (0.15, canvas_size),
    (fade_width, canvas_size),
    (0.6, canvas_size),
    (fade_width, fine_size),
]
variant_images = []
for width, size in variant_settings:
    coords = np.linspace(0, domain_size, size)
    vx, vy = np.meshgrid(coords, coords)
    # Same distances, fading waves and RGB rules as sections 3-4.
    d_1 = np.sqrt((vx - stone_1_x)**2 + (vy - stone_1_y)**2)
    d_2 = np.sqrt((vx - stone_2_x)**2 + (vy - stone_2_y)**2)
    w_1 = (np.exp(-d_1**2 / (2 * width**2))
           * np.sin(2 * np.pi * frequency * d_1 + phase_1))
    w_2 = (np.exp(-d_2**2 / (2 * width**2))
           * np.sin(2 * np.pi * frequency * d_2 + phase_2))
    rgb = np.stack((0.5 + 0.5 * w_1, 0.5 * np.abs(w_1 + w_2), 0.5 + 0.5 * w_2),
                   axis=-1)
    if rgb.min() < 0.0 or rgb.max() > 1.0:
        raise ValueError("Variant RGB values must be in [0, 1]")
    variant_images.append(rgb)

# Parameter study: the three fade_width values side by side
study_fig, study_axs = plt.subplots(1, 3, figsize=(12, 4.4))
for i in range(3):
    width = variant_settings[i][0]
    study_axs[i].imshow(variant_images[i], origin="lower",
                        extent=(0, domain_size, 0, domain_size))
    study_axs[i].set_title(f"fade_width = {width} (N = {canvas_size})")
    study_axs[i].axis("off")
study_fig.tight_layout()

# Resolution check
resolution_fig, resolution_axs = plt.subplots(1, 2, figsize=(8, 4.4))
for ax, rgb in zip(resolution_axs, [variant_images[1], variant_images[3]]):
    ax.imshow(rgb, origin="lower", extent=(0, domain_size, 0, domain_size))
    ax.set_title(f"N = {rgb.shape[0]}, fade_width = {fade_width}")
    ax.axis("off")
resolution_fig.tight_layout()

# 10. Numerical checks.
# The study image for fade_width = 0.3 must equal the main image.
print("Study copy matches main image:",
      np.allclose(variant_images[1], canvas_rgb))
# Every second fine sample lies on the original grid, so values should match.
fine_rgb = variant_images[3]
print("Largest difference at shared samples:",
      np.abs(fine_rgb[::2, ::2] - canvas_rgb).max())
# Corner (x = 1, y = 1) is far from both stones, so the water should be calm.
print("Corner (1, 1) RGB:", canvas_rgb[-1, -1])
print("Corner envelopes:", envelope_1[-1, -1], envelope_2[-1, -1])
# Highest green value on both grids.
print("Green range at N =", canvas_size, ":", green.min(), green.max())
print("Green range at N =", fine_size, ":",
      fine_rgb[:, :, 1].min(), fine_rgb[:, :, 1].max())

# Save the study and resolution check figures.
plt.imsave(output_dir / "my_pattern_fine.png", fine_rgb, origin="lower")
study_fig.savefig(output_dir / "parameter_study_fade_width.png", dpi=150)
resolution_fig.savefig(output_dir / "resolution_check.png", dpi=150)

# Show all images.
plt.show()
plt.close(image_fig)
plt.close(surface_fig)
plt.close(study_fig)
plt.close(resolution_fig)
