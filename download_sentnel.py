import os
import time
import traceback
import pystac_client
import planetary_computer
import rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds, Window

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
bbox = [72.85, 19.00, 72.90, 19.05]


def download_band(url, bbox):
    for attempt in range(5):
        try:
            with rasterio.open(url) as src:
                bounds = transform_bounds(
                    "EPSG:4326", src.crs, *bbox
                )

                window = from_bounds(*bounds, transform=src.transform)
                window = window.round_offsets().round_lengths()

                full_window = Window(0, 0, src.width, src.height)
                window = window.intersection(full_window)

                image = src.read(1, window=window)

                return image, src.profile.copy(), src.window_transform(window)

        except rasterio.errors.RasterioIOError:
            print("Retrying download:", attempt + 1)
            if attempt == 4:
                raise
            time.sleep(5)


try:
    print("Connecting to satellite catalogue...")

    catalog = pystac_client.Client.open(
        "https://planetarycomputer.microsoft.com/api/stac/v1",
        modifier=planetary_computer.sign_inplace
    )

    print("Searching Mumbai satellite images...")

    search = catalog.search(
        collections=["sentinel-1-rtc"],
        bbox=bbox,
        datetime="2024-06-01/2024-10-31",
        max_items=30
    )

    items = list(search.items())

    item = next(
        (i for i in items if "vv" in i.assets and "vh" in i.assets),
        None
    )

    if item is None:
        raise RuntimeError("No satellite scene found.")

    print("Selected scene:", item.id)

    arrays = []
    profile = None

    for band in ["vv", "vh"]:
        print("Downloading band:", band)

        image, band_profile, transform = download_band(
            item.assets[band].href, bbox
        )

        arrays.append(image)

        if profile is None:
            profile = band_profile
            profile.update(
                driver="GTiff",
                count=2,
                height=image.shape[0],
                width=image.shape[1],
                transform=transform,
                compress="deflate"
            )

    if arrays[0].shape != arrays[1].shape:
        raise RuntimeError("Band dimensions do not match.")

    output_folder = os.path.join(BASE_DIR, "data", "raw")
    os.makedirs(output_folder, exist_ok=True)

    output_path = os.path.join(output_folder, "sample.tif")

    print("Saving satellite image...")

    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(arrays[0], 1)
        dst.write(arrays[1], 2)

    print("SUCCESS! Satellite image saved.")
    print("File size:", os.path.getsize(output_path), "bytes")

except Exception:
    print("DOWNLOAD FAILED:")
    traceback.print_exc()