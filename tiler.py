import os
import rasterio
from rasterio.windows import Window


def tile_raster(input_path, output_dir, tile_size=256):
    os.makedirs(output_dir, exist_ok=True)

    with rasterio.open(input_path) as src:
        print("Satellite image opened successfully!")
        print("Image dimensions:", src.width, src.height)
        print("Number of bands:", src.count)
        print("CRS:", src.crs)

        tile_count = 0

        for row in range(0, src.height, tile_size):
            for col in range(0, src.width, tile_size):
                width = min(tile_size, src.width - col)
                height = min(tile_size, src.height - row)

                if width != tile_size or height != tile_size:
                    continue

                window = Window(col, row, width, height)
                image = src.read(window=window)
                profile = src.profile.copy()

                profile.update(
                    height=height,
                    width=width,
                    transform=src.window_transform(window),
                    compress="deflate"
                )

                output_path = os.path.join(
                    output_dir,
                    f"tile_{tile_count}.tif"
                )

                with rasterio.open(output_path, "w", **profile) as dst:
                    dst.write(image)

                tile_count += 1

        print("Total tiles generated:", tile_count)


if __name__ == "__main__":
    tile_raster(
        "data/raw/sample.tif",
        "data/processed/tiles",
        tile_size=256
    )