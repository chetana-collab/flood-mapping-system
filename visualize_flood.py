import os
import rasterio
import matplotlib.pyplot as plt

input_dir = "data/processed/flood_masks"
output_dir = "outputs"

os.makedirs(output_dir, exist_ok=True)

files = sorted(
    f for f in os.listdir(input_dir)
    if f.endswith(".tif")
)

if not files:
    print("No flood mask files found!")
    raise SystemExit

fig, axes = plt.subplots(2, 2, figsize=(10, 8))
axes = axes.flatten()

for i, filename in enumerate(files[:4]):
    path = os.path.join(input_dir, filename)

    with rasterio.open(path) as src:
        mask = src.read(1)

    axes[i].imshow(mask, cmap="Blues", vmin=0, vmax=1)
    axes[i].set_title(filename)
    axes[i].axis("off")

for i in range(len(files[:4]), 4):
    axes[i].axis("off")

plt.suptitle("Sentinel-1 Flood Detection Results")
plt.tight_layout()

output_path = os.path.join(output_dir, "flood_detection_preview.png")
plt.savefig(output_path, dpi=200, bbox_inches="tight")

print("Visualization saved successfully!")
print("Location:", output_path)

plt.show()