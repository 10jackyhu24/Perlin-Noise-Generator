import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from perlin_noise import PerlinNoise
from matplotlib.colors import ListedColormap


class BiomeGenerator:
    def __init__(self, size=60):
        self.size = size
        self.init_octs = [3, 6, 12, 24]
        self.init_weights = [1.0, 0.5, 0.25, 0.125]

        # Create canvas
        self.fig, self.axes = plt.subplots(1, 5, figsize=(22, 6))
        plt.subplots_adjust(bottom=0.4)

        self.imgs = []
        self.sliders_oct = []
        self.sliders_weight = []

        # Define biome colors (custom colormap)
        # Order: 0=Deep Ocean, 1=Shallow Ocean, 2=Desert, 3=Grassland, 4=Rainforest, 5=Mountain, 6=Snow
        self.biome_colors = [
            '#003366', '#3366ff', '#e6cc80', '#4dff4d',
            '#008000', '#663300', '#ffffff'
        ]
        self.custom_cmap = ListedColormap(self.biome_colors)

        self.setup_ui()
        self.update(None)

    def generate_noise_stack(self, octaves_list, weights_list, seed):
        """Blend multiple Perlin noise layers into a single map."""
        total_noise = np.zeros((self.size, self.size))
        individual_maps = []

        for oct, weight in zip(octaves_list, weights_list):
            noise_gen = PerlinNoise(octaves=int(oct), seed=seed)
            m = np.array([
                [noise_gen([i / self.size, j / self.size]) for j in range(self.size)]
                for i in range(self.size)
            ])
            individual_maps.append(m)
            total_noise += m * weight

        return total_noise, individual_maps

    def determine_biome(self, height, moisture):
        """Determine biome codes based on height and moisture."""
        # Normalize to 0 ~ 1
        h = (height - height.min()) / (height.max() - height.min())
        m = (moisture - moisture.min()) / (moisture.max() - moisture.min())

        biome_map = np.zeros(h.shape)

        for i in range(self.size):
            for j in range(self.size):
                # Simple biome decision matrix
                if h[i, j] < 0.3:  # Sea level
                    biome_map[i, j] = 0 if h[i, j] < 0.15 else 1
                elif h[i, j] > 0.8:  # High elevation
                    biome_map[i, j] = 6 if m[i, j] > 0.5 else 5
                else:  # Mid elevation (plains/forest/desert)
                    if m[i, j] < 0.3:
                        biome_map[i, j] = 2  # Desert
                    elif m[i, j] < 0.6:
                        biome_map[i, j] = 3  # Grassland
                    else:
                        biome_map[i, j] = 4  # Rainforest
        return biome_map

    def setup_ui(self):
        ax_color = 'lightgoldenrodyellow'
        for i in range(4):
            # Octave slider
            ax_oct = plt.axes([0.1, 0.25 - (i * 0.05), 0.3, 0.03], facecolor=ax_color)
            s_oct = Slider(ax_oct, f'L{i+1} Oct', 1, 48, valinit=self.init_octs[i], valfmt='%0.0f')
            self.sliders_oct.append(s_oct)
            s_oct.on_changed(self.update)

            # Weight slider
            ax_weight = plt.axes([0.55, 0.25 - (i * 0.05), 0.3, 0.03], facecolor=ax_color)
            s_weight = Slider(ax_weight, f'L{i+1} Weight', 0.0, 2.0, valinit=self.init_weights[i])
            self.sliders_weight.append(s_weight)
            s_weight.on_changed(self.update)

    def update(self, val):
        octs = [s.val for s in self.sliders_oct]
        weights = [s.val for s in self.sliders_weight]

        # 1. Generate height map (seed=1)
        height_map, layers = self.generate_noise_stack(octs, weights, seed=1)

        # 2. Generate moisture map (seed=2; fixed parameters to keep the UI simple)
        moisture_map, _ = self.generate_noise_stack([4, 10], [1.0, 0.5], seed=2)

        # 3. Determine biomes
        biome_result = self.determine_biome(height_map, moisture_map)

        # 4. Update plots
        if not self.imgs:
            for i in range(4):
                self.imgs.append(self.axes[i].imshow(layers[i], cmap='gray'))
                self.axes[i].set_title(f"Height L{i+1}")
                self.axes[i].axis('off')
            self.imgs.append(self.axes[4].imshow(biome_result, cmap=self.custom_cmap))
            self.axes[4].set_title("Biome Map\n(H + M)")
            self.axes[4].axis('off')
        else:
            for i in range(4):
                self.imgs[i].set_data(layers[i])
                self.imgs[i].set_clim(layers[i].min(), layers[i].max())
            self.imgs[4].set_data(biome_result)
            self.imgs[4].set_clim(0, 6)

        self.fig.canvas.draw_idle()

    def run(self):
        print("Biome generator started...")
        plt.show()


if __name__ == "__main__":
    app = BiomeGenerator(size=50)
    app.run()