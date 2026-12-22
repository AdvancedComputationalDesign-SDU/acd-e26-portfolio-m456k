# Assignment 1: Two Stones, One Pond

Two stones are dropped into a still pond. Their circular ripples fade with distance and interfere where they meet.

**Visual question:** Where do the two ripple systems reinforce each other, and how does the fading distance of the ripples control the size and position of that area?

## Contents

- [Algorithm and Parameters](#algorithm-and-parameters)
- [Technical Explanation](#technical-explanation)
- [Results](#results)
- [Development Record](#development-record)
- [AI Assistance Record](#ai-assistance-record)
- [References](#references)

## Algorithm and Parameters

```text
1. Domain and sampling
   x, y in [0, 1] x [0, 1] (equal spans), N = 96 samples per axis.
   x_coords = y_coords = linspace(0, 1, N); x, y = meshgrid(x_coords, y_coords).
   Rows store y, columns store x.

2. Seeded parameters (seed = 42, drawn in this order)
   stone_1_x ~ U(0.2, 0.45),  stone_1_y ~ U(0.3, 0.7),  phase_1 ~ U(0, 2*pi)
   stone_2_x ~ U(0.55, 0.8),  stone_2_y ~ U(0.3, 0.7),  phase_2 ~ U(0, 2*pi)

3. Continuous components, in calculation order (i = 1, 2)
   distance_i   = sqrt((x - stone_i_x)^2 + (y - stone_i_y)^2)
   envelope_i   = exp(-distance_i^2 / (2 * fade_width^2))
   wave_i       = envelope_i * sin(2*pi * frequency * distance_i + phase_i)
   interference = wave_1 + wave_2

4. Channels (no clipping or rescaling is needed)
   R = 0.5 + 0.5 * wave_1            in [0, 1]
   B = 0.5 + 0.5 * wave_2            in [0, 1]
   G = 0.5 * |interference|          in [0, 1]
   rgb = stack((R, G, B), axis=-1)
   Shape (N, N, 3); shape, finiteness and range checked.

5. Height
   height = (R + B) / 2 = 0.5 + 0.25 * interference
   Displayed with fixed limits (0, 1); full grid (sample_step = 1).

6. Study and checks
   Steps 3–4 are repeated in a loop for fade_width = 0.15, 0.3 and 0.6
   (N = 96) and for fade_width = 0.3 on a finer grid (2N - 1 = 191).
   The results are compared, the checks are printed and all figures are saved.
```

All functions used are continuous (including the absolute value), and nothing is cropped, shifted or wrapped.

| Setting | Recorded value or rule |
| :--- | :--- |
| Environment and execution | Python 3.9.10, NumPy 2.0.2, Matplotlib 3.9.4 (`acd` conda environment, Windows). Run `conda activate acd`, then `python pattern_generator.py`. No extra dependencies. |
| Domain and sampling | x, y ∈ [0, 1] (equal spans 1.0); N = 96; RGB shape `(96, 96, 3)`. Finer check: N = 191, shape `(191, 191, 3)`. |
| Design parameters | `frequency = 10` rings per unit distance (wavelength 0.1); `fade_width = 0.3` (envelope ≈ 0.61 at this distance). |
| Randomness | `seed = 42`. Stone 1: (0.39349, 0.47555), `phase_1` = 5.39473. Stone 2: (0.72434, 0.33767), `phase_2` = 6.13002. Stone separation 0.35843. |
| Channels and value treatment | As in step 4; all values stay in [0, 1] (observed 0.0000255 to 0.99773), so no clipping is needed. |
| Height and display | (R + B) / 2, observed 0.08675 to 0.90983; z-limits (0, 1); box aspect (1, 1, 0.4); default camera view; no physical units. |
| Sampling, boundaries, and orientation | Full 96 × 96 grid on the surface (`sample_step = 1`). No crop or shift. Display and export both use `origin="lower"` (row 0 = y = 0 at the bottom). |

## Technical Explanation

The composition shows what happens when two circular waves meet. Each stone creates a wave from the distance to its position and a sine function. Where the waves meet, they either reinforce each other or cancel each other out, which creates new patterns between the two stones.

The RGB channels show the waves separately. Red represents the first stone and blue represents the second stone. Green shows the strength of the two waves added together. It becomes brighter where the waves reinforce each other, whether both are positive or both are negative, and darker where they cancel each other out. Together with red and blue, this creates mixed colours in the overlapping areas. The pattern looks clearest between the stones, where the two ring systems overlap.

The most important change was the Gaussian fading. Without it, the rings covered the whole image with the same strength, so the composition had no clear focus. With `fade_width = 0.3`, the waves gradually disappear further away from the stones. The values 0.15 and 0.6 were also tested, but 0.3 was selected because the waves remain visible between the stones without filling the entire image.

The height of the 3D surface is the average of red and blue: `height = (R + B) / 2`, which equals `0.5 + 0.25 * (wave_1 + wave_2)`. Red and blue are used because they represent the two separate waves. Green shows the strength of their sum, but not whether the combined wave is high or low. The surface makes the high and low parts of the waves easier to see, but some parts are hidden by the viewing angle. The 2D image is therefore better for seeing the full pattern.

## Results

### Selected Square RGB Image

![Selected RGB composition](images/my_pattern.png)

*Figure 1. Final composition (`images/my_pattern.png`): N = 96, `fade_width = 0.3`, `frequency = 10`, seed 42. Stone 1 (red rings) lies left of the centre and stone 2 (blue rings) lies to the lower right. The bright green areas between them appear where the waves reinforce each other.*

### Matching Colored Surface

![Surface derived from the same composition](images/my_surface.png)

*Figure 2. Surface from the same 96 × 96 samples (`images/my_surface.png`). Height = (R + B) / 2, z-limits (0, 1), box aspect (1, 1, 0.4), default camera view. The face colours are the pixels of Figure 1. The surface shows where the water is high or low, but parts of it are hidden by the viewing angle.*

### Three-Value Parameter Study

![Three values of fade_width](images/parameter_study_fade_width.png)

*Figure 3. Study of `fade_width` = 0.15, 0.3 and 0.6 (`images/parameter_study_fade_width.png`). Fixed for all three: N = 96, domain [0, 1]², `frequency = 10`, seed 42 and the same stone positions and phases. The prediction, observations and selection are given in the Development Record.*

## Development Record

### Intention and Prediction

The aim was to show how two fading circular waves combine where they overlap. The concept was suggested by AI and is based on distance fields and sine waves from L05 and the Gaussian "smooth influence" from BRIEF.md.

Before the parameter study, the envelope was calculated by hand at the midpoint between the stones and at the corner (1, 1):

| `fade_width` | Midpoint | Corner | Prediction |
| :--- | :--- | :--- | :--- |
| 0.15 | 0.490 | 6.2 × 10⁻⁷ | Little overlap between the stones. |
| 0.3 | 0.837 | 0.028 | Strong overlap, calm edges. |
| 0.6 | 0.956 | 0.409 | Rings across the whole square. |

### Meaningful Revision

The main revision was to multiply each wave by a Gaussian envelope, so the rings fade with distance from the stone.

```diff
-wave_1 = np.sin(2 * np.pi * frequency * distance_1 + phase_1)
+envelope_1 = np.exp(-distance_1**2 / (2 * fade_width**2))
+wave_1 = envelope_1 * np.sin(2 * np.pi * frequency * distance_1 + phase_1)
```

The same change was made for `wave_2`.

| ![Before: no fading](images/dev_stage3a_rgb_no_fade.png) | ![After: with fading](images/dev_stage3b_rgb_with_fade.png) |
| :--- | :--- |
| *Before: no fading* | *After: `fade_width = 0.3`* |

Without fading, the rings covered the whole image with the same strength, so the composition had no clear focus. With fading, the overlap between the stones becomes the centre of the image and the edges turn calm. The highest green value drops from about 1.0 to 0.83.

### Study Conclusion

The results matched the predictions (Figure 3). With 0.15, the waves barely reach each other. With 0.6, the rings fill the whole image and the focus is lost. The value 0.3 was selected because it gives a clear overlap while the edges stay calm.

### Numerical and Sampling Checks

| Check | Expected | Result |
| :--- | :--- | :--- |
| Envelopes at corner (1, 1) | 0.0281 and 0.0573, calculated by hand | 0.0281 and 0.0573 |
| RGB at the same corner | Calm water: R and B ≈ 0.5, G ≈ 0 | (0.490, 0.013, 0.523) |
| Study image for 0.3 compared with the main image | Identical | `np.allclose` → True |
| N = 96 compared with N = 191 at shared points | Identical, since 191 = 2 · 96 − 1 | Largest difference 0.0 |

![N = 96 and N = 191 comparison](images/resolution_check.png)

*Figure 4. The same rule at N = 96 and N = 191 (`images/resolution_check.png`). The finer grid shows the same pattern, only smoother, so N = 96 is sufficient. The surface uses every grid point, so no reduced surface needed checking.*

### Learning and Limitations

The project gave a better understanding of how `meshgrid`, distance and sine functions create circular patterns, and of how separate RGB channels can show different parts of a pattern. The biggest surprise was how much `fade_width` changed the image while the formulas stayed the same. A question that remains is how other height calculations would change the surface.

The waves are a visual model and do not behave like real water over time. The green channel does not show whether the water is high or low. The pattern formula is written twice in the code, so a check confirms that both copies give the same image.

## AI Assistance Record

### Tools and Scope

I used ChatGPT during this assignment to develop my ideas, improve my understanding of the starter code, solve problems and get feedback on my work.

I sometimes shared screenshots, code or error messages to get more detailed explanations or suggestions. AI helped me explore different possibilities, understand the methods better and review my code and README.

### Selected Interactions

**Interaction 1: Developing the idea**
I asked AI for ideas for my composition and mentioned that I wanted to work with circular waves. AI suggested different concepts, including Two Stones, One Pond and Fading Ripples. We discussed how the two ideas could be combined, and I decided to create two overlapping waves that gradually fade with distance.

**Interaction 2: Understanding the starter code and solving problems**
I asked AI to explain parts of the starter code that I did not fully understand. I also had problems activating my Conda environment in VS Code, so AI suggested switching from PowerShell to Command Prompt. I followed the suggestion, activated my acd environment and checked that my program ran successfully.

**Interaction 3: Reviewing my code and README**
I asked AI to review my code and README and suggest what could be improved. AI gave feedback on the organisation of pattern_generator.py, helped me set up the parameter study and numerical checks, and suggested improvements to the explanations in README.md. I reviewed the suggestions, made adjustments and checked that the documentation and figures matched my final results.


## References

- Course starter `pattern_generator.py`, `BRIEF.md` and `TEMPLATE.md`, 
- ACD E26 lectures:
  - L01 *Introduction to Computational Design with Python*: variables, arithmetic, imports and comments.
  - L02 *Python Programming Fundamentals*: conditions, lists, tuples, indexing and f-strings.
  - L03 *Iteration and Debugging*: `for` loops, `range`, `zip`, `.append` and exceptions.
  - L04 *Data Structures and Visualization*: NumPy arrays, `shape`, `min`/`max`, `np.allclose`, `plt.subplots` and `savefig`.
  - L05 *Manipulate Data Structures with NumPy*: `linspace`, `meshgrid`, distance fields, sine waves, seeded randomness, RGB channels and 3D surfaces.
- AI assistance: ChatGPT.
