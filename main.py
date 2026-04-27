import matplotlib.pyplot as plt
from perlin_noise import PerlinNoise

noise = PerlinNoise(octaves=10, seed=1)

xpix, ypix = 100, 100

pic = []
for i in range(xpix):
    row = []
    for j in range(ypix):
        noise_val = noise([i/xpix, j/ypix])
        row.append(noise_val)
    pic.append(row)

plt.imshow(pic, cmap='gray')
plt.show()