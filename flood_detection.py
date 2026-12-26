import os
import numpy as np
import rasterio

input_dir = "data/processed/tiles"
output_dir = "data/processed/flood_masks"

os.makedirs(output_dir, exist_ok=True)

# Preliminary water threshold in decibels
THRESHOLD_DB = -17

for filename in os.listdir(input_dir):
    if filename.endswith(".tif"):
        input_path = os.path.join(input_dir, filename)

        with rasterio.open(input_path) as src:
            vv = src.read(1).astype("float32")
            profile = src.profile.copy()

            # Convert linear power to decibels
            vv_db = 10 * np.log10(np.maximum(vv, 1e-10))

            # Exclude invalid and non-positive pixels
            valid = np.isfinite(vv) & (vv > 0)

            flood_mask = (
                valid & (vv_db < THRESHOLD_DB)
            ).astype("uint8")

            profile.update(
                count=1,
                dtype="uint8",
                nodata=0,
                compress="deflate"
            )

            output_path = os.path.join(
                output_dir,
                "flood_" + filename
            )

            with rasterio.open(output_path, "w", **profile) as dst:
                dst.write(flood_mask, 1)

        print("Processed:", filename)

print("Flood detection completed!")