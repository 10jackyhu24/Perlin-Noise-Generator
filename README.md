# Perlin-Noise-Generator

An interactive Perlin noise visualizer built with **Python + Matplotlib**.

It generates **4 Perlin noise layers** (each with its own octave setting) and shows a **final combined map** created by weighting and summing the layers. You can tweak octaves and weights in real time using sliders.

## Features

- 4 independent Perlin noise layers (grayscale previews)
- 1 combined output preview (terrain colormap)
- Real-time controls:
  - **Octaves** slider for each layer
  - **Weight** slider for each layer

## Requirements

- Python **3.11** (recommended)
- Dependencies (see `requirements.txt`):
  - `numpy`
  - `matplotlib`
  - `perlin-noise`

## Installation

1. Create and activate a virtual environment (optional but recommended).
2. Install dependencies:

    ```bash
    pip install -r requirements.txt
    ```

## Usage

Run the script:

    ```bash
    python main.py
    ```

A Matplotlib window will open:

- The first 4 panels show each noise layer.
- The 5th panel shows the final combined result.
- Use the sliders to adjust:
  - `L1 Oct` ~ `L4 Oct`: octaves for each layer (integer)
  - `L1 Weight` ~ `L4 Weight`: contribution of each layer

## How it works (high level)

- Each layer is generated using `perlin_noise.PerlinNoise(octaves=..., seed=1)`.
- A 2D noise map is created by sampling the noise function on a `size × size` grid.
- The final map is computed as:

    ```
    final_map = layer1 * w1 + layer2 * w2 + layer3 * w3 + layer4 * w4
    ```

## Customization

In `main.py`:

- `size`: grid resolution (higher = sharper but slower updates)
- `init_octs`: initial octave values
- `init_weights`: initial blending weights

## Notes

- The update callback currently regenerates all 4 layers on every slider move; for higher `size`, interactive performance may drop.
- The random seed is fixed (`seed=1`) to keep results deterministic.