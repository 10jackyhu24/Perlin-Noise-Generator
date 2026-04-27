import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, TextBox, Button
from perlin_noise import PerlinNoise
from matplotlib.colors import ListedColormap
import matplotlib.patches as mpatches

class BiomeGenerator:
    def __init__(self, size=60):
        self.size = size
        self.seed = 1
        self.offset_x = 0.0
        self.offset_y = 0.0
        self.move_step = 0.2
        self.current_zoom = 0.4  # Default zoom factor
        
        self.init_octs = [3, 6, 12, 24]
        self.init_weights = [1.0, 0.5, 0.25, 0.125]
        
        self.fig, self.axes = plt.subplots(1, 5, figsize=(22, 7))
        plt.subplots_adjust(bottom=0.45, right=0.85)
        
        self.imgs = []
        self.sliders_oct = []
        self.sliders_weight = []
        
        self.biome_info = [
            ("Deep Ocean", '#003366'),
            ("Shallow Water", '#3366ff'),
            ("Desert", '#e6cc80'),
            ("Grassland", '#4dff4d'),
            ("Rainforest", '#008000'),
            ("Mountain", '#663300'),
            ("Snow Peak", '#ffffff')
        ]
        self.custom_cmap = ListedColormap([info[1] for info in self.biome_info])
        
        self.setup_ui()
        self.create_legend()
        self.update(None)

    def create_legend(self):
        patches = [mpatches.Patch(color=info[1], label=info[0]) for info in self.biome_info]
        self.fig.legend(handles=patches, loc='center right', title="Biomes", borderaxespad=1)

    def generate_noise_stack(self, octaves_list, weights_list, seed_offset, zoom_val):
        total_noise = np.zeros((self.size, self.size))
        individual_maps = []
        actual_seed = self.seed + seed_offset
        
        for oct, weight in zip(octaves_list, weights_list):
            noise_gen = PerlinNoise(octaves=int(oct), seed=actual_seed)
            # Apply zoom_val here
            m = np.array([[noise_gen([((j / self.size) * zoom_val) + self.offset_x, 
                                      ((i / self.size) * zoom_val) + self.offset_y]) 
                           for j in range(self.size)] for i in range(self.size)])
            individual_maps.append(m)
            total_noise += m * weight
            
        return total_noise, individual_maps

    def setup_ui(self):
        ax_color = 'lightgoldenrodyellow'
        
        # 1. Height-map detail sliders (L1-L4)
        for i in range(4):
            ax_oct = plt.axes([0.1, 0.35 - (i * 0.04), 0.25, 0.025], facecolor=ax_color)
            s_oct = Slider(ax_oct, f'L{i+1} Oct', 1, 48, valinit=self.init_octs[i], valfmt='%0.0f')
            s_oct.on_changed(self.update)
            self.sliders_oct.append(s_oct)
            
            ax_weight = plt.axes([0.45, 0.35 - (i * 0.04), 0.25, 0.025], facecolor=ax_color)
            s_weight = Slider(ax_weight, f'L{i+1} Weight', 0.0, 2.0, valinit=self.init_weights[i])
            s_weight.on_changed(self.update)
            self.sliders_weight.append(s_weight)

        # 2. Zoom slider (controls map zoom)
        ax_zoom = plt.axes([0.1, 0.15, 0.25, 0.03], facecolor='honeydew')
        self.slider_zoom = Slider(ax_zoom, 'Map Zoom', 0.01, 2.0, valinit=self.current_zoom)
        self.slider_zoom.on_changed(self.update)

        # 3. Seed input box
        ax_seed = plt.axes([0.45, 0.15, 0.1, 0.03])
        self.txt_seed = TextBox(ax_seed, 'Seed: ', initial=str(self.seed))
        self.txt_seed.on_submit(self.submit_seed)

        # 4. Movement buttons
        btn_h, btn_w = 0.04, 0.05
        self.ax_up = plt.axes([0.85, 0.20, btn_w, btn_h])
        self.ax_down = plt.axes([0.85, 0.10, btn_w, btn_h])
        self.ax_left = plt.axes([0.79, 0.15, btn_w, btn_h])
        self.ax_right = plt.axes([0.91, 0.15, btn_w, btn_h])
        
        self.btn_up = Button(self.ax_up, 'UP (Y+)')
        self.btn_down = Button(self.ax_down, 'DN (Y-)')
        self.btn_left = Button(self.ax_left, 'LT (X-)')
        self.btn_right = Button(self.ax_right, 'RT (X+)')
        
        self.btn_up.on_clicked(lambda x: self.move(0, -self.move_step))
        self.btn_down.on_clicked(lambda x: self.move(0, self.move_step))
        self.btn_left.on_clicked(lambda x: self.move(-self.move_step, 0))
        self.btn_right.on_clicked(lambda x: self.move(self.move_step, 0))

    def submit_seed(self, text):
        try:
            self.seed = int(text)
            self.update(None)
        except ValueError:
            pass

    def move(self, dx, dy):
        # Movement amount is also affected by zoom to keep the control feeling consistent
        current_z = self.slider_zoom.val
        self.offset_x += dx * current_z
        self.offset_y += dy * current_z
        self.update(None)

    def determine_biome(self, height, moisture, h_weights):
        # Absolute normalization reference
        h_amp = sum(h_weights) * 0.7
        m_amp = 1.5 * 0.7
        h = np.clip((height + h_amp) / (2 * h_amp), 0, 1)
        m = np.clip((moisture + m_amp) / (2 * m_amp), 0, 1)
        
        biome_map = np.zeros(h.shape)
        for i in range(self.size):
            for j in range(self.size):
                # Optimized thresholds: increase the appearance rate of extreme biomes
                if h[i, j] < 0.4:
                    biome_map[i, j] = 0 if h[i, j] < 0.25 else 1
                elif h[i, j] > 0.65:
                    biome_map[i, j] = 6 if m[i, j] > 0.55 else 5
                else:
                    if m[i, j] < 0.35:
                        biome_map[i, j] = 2
                    elif m[i, j] < 0.65:
                        biome_map[i, j] = 3
                    else:
                        biome_map[i, j] = 4
        return biome_map

    def update(self, val):
        octs = [s.val for s in self.sliders_oct]
        weights = [s.val for s in self.sliders_weight]
        z_val = self.slider_zoom.val
        
        # Generate using the current zoom value
        height_map, layers = self.generate_noise_stack(octs, weights, 0, z_val)
        moisture_map, _ = self.generate_noise_stack([4, 10], [1.0, 0.5], 100, z_val)
        
        biome_result = self.determine_biome(height_map, moisture_map, weights)
        
        if not self.imgs:
            for i in range(4):
                img = self.axes[i].imshow(
                    layers[i], cmap='gray', origin='upper', 
                    vmin=-weights[i] * 0.7, vmax=weights[i] * 0.7
                )
                self.imgs.append(img)
                self.axes[i].axis('off')
            img_final = self.axes[4].imshow(
                biome_result, cmap=self.custom_cmap, origin='upper', vmin=0, vmax=6
            )
            self.imgs.append(img_final)
            self.axes[4].axis('off')
        else:
            for i in range(4):
                self.imgs[i].set_data(layers[i])
                self.imgs[i].set_clim(-weights[i] * 0.7, weights[i] * 0.7)
            self.imgs[4].set_data(biome_result)
        
        self.axes[4].set_title(
            f"Biome Map (Zoom:{z_val:.2f})\nX:{self.offset_x:.1f} Y:{self.offset_y:.1f}"
        )
        self.fig.canvas.draw_idle()

if __name__ == "__main__":
    app = BiomeGenerator(size=50) 
    plt.show()