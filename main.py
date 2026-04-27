import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from perlin_noise import PerlinNoise

def generate_noise_map(octaves, size=100):
    noise = PerlinNoise(octaves=octaves, seed=1)
    return np.array([[noise([i/size, j/size]) for j in range(size)] for i in range(size)])

# Initial parameters
size = 60  # Keep the default resolution a bit lower for smooth slider interaction; you can increase it manually.
init_octs = [3, 6, 12, 24]
init_weights = [1.0, 0.5, 0.25, 0.125]

# Create canvas: 1 row with 5 plots
fig, axes = plt.subplots(1, 5, figsize=(20, 5))
plt.subplots_adjust(bottom=0.35)  # Leave space at the bottom for sliders

# Store image objects
imgs = []
noise_maps = []

# Initial computation
for i in range(4):
    m = generate_noise_map(init_octs[i], size)
    noise_maps.append(m)
    imgs.append(axes[i].imshow(m, cmap='gray'))
    axes[i].set_title(f"Layer {i+1}\n(Oct:{init_octs[i]})")
    axes[i].axis('off')

# Compute final combined result
final_map = sum(noise_maps[i] * init_weights[i] for i in range(4))
imgs.append(axes[4].imshow(final_map, cmap='terrain'))
axes[4].set_title("Final Result\n(Combined)")
axes[4].axis('off')

# --- Sliders ---
ax_color = 'lightgoldenrodyellow'
sliders_oct = []
sliders_weight = []

for i in range(4):
    # Octave slider
    ax_oct = plt.axes([0.1, 0.22 - (i * 0.05), 0.3, 0.03], facecolor=ax_color)
    s_oct = Slider(ax_oct, f'L{i+1} Oct', 1, 48, valinit=init_octs[i], valfmt='%0.0f')
    sliders_oct.append(s_oct)

    # Weight slider
    ax_weight = plt.axes([0.55, 0.22 - (i * 0.05), 0.3, 0.03], facecolor=ax_color)
    s_weight = Slider(ax_weight, f'L{i+1} Weight', 0.0, 2.0, valinit=init_weights[i])
    sliders_weight.append(s_weight)

def update(val):
    # Read all slider values and update plots
    current_maps = []
    for i in range(4):
        # Regenerate noise for this layer
        new_map = generate_noise_map(int(sliders_oct[i].val), size)
        current_maps.append(new_map)
        # Update individual panel
        imgs[i].set_data(new_map)
        imgs[i].set_clim(new_map.min(), new_map.max())
        axes[i].set_title(f"Layer {i+1}\n(Oct:{int(sliders_oct[i].val)})")
    
    # Update the final combined panel
    new_final = sum(current_maps[i] * sliders_weight[i].val for i in range(4))
    imgs[4].set_data(new_final)
    imgs[4].set_clim(new_final.min(), new_final.max())
    
    fig.canvas.draw_idle()

# Bind update events
for s in sliders_oct + sliders_weight:
    s.on_changed(update)

print("UI started. Adjust the sliders...")
plt.show()