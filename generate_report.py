import os
import glob
import rasterio
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

mask_dir = "data/processed/flood_masks"
output_dir = "outputs"

os.makedirs(output_dir, exist_ok=True)

tile_names = []
areas = []
total_area = 0

for file in sorted(glob.glob(os.path.join(mask_dir, "*.tif"))):
    with rasterio.open(file) as src:
        mask = src.read(1)
        pixel_area = abs(src.transform.a * src.transform.e)
        detected_pixels = np.count_nonzero(mask == 1)
        area = detected_pixels * pixel_area / 1000000

        tile_names.append(os.path.basename(file))
        areas.append(area)
        total_area += area

# Create chart
plt.figure(figsize=(9, 5))
plt.bar(tile_names, areas)
plt.title("Potential Water Area by Tile")
plt.xlabel("Satellite Image Tiles")
plt.ylabel("Area (sq km)")
plt.xticks(rotation=20)
plt.tight_layout()

chart_path = os.path.join(output_dir, "area_chart.png")
plt.savefig(chart_path, dpi=200)
plt.close()

# Create text report
report_path = os.path.join(output_dir, "flood_analysis_report.txt")

with open(report_path, "w") as report:
    report.write("FLOOD DETECTION ANALYSIS REPORT\n")
    report.write("=" * 40 + "\n\n")
    report.write("Study area: Mumbai, Maharashtra, India\n")
    report.write("Satellite: Sentinel-1 RTC\n")
    report.write("Scene date: 27 October 2024\n")
    report.write("Detection method: VV backscatter threshold\n")
    report.write("Threshold: -17 dB\n\n")

    report.write("TILE-WISE RESULTS\n")
    report.write("-" * 40 + "\n")

    for name, area in zip(tile_names, areas):
        report.write(f"{name}: {area:.6f} sq km\n")

    report.write("\n")
    report.write(f"TOTAL POTENTIAL WATER AREA: {total_area:.6f} sq km\n")
    report.write(f"TOTAL AREA IN HECTARES: {total_area * 100:.4f}\n")
    report.write(f"NUMBER OF TILES: {len(tile_names)}\n")
    report.write(f"REPORT GENERATED: {datetime.now()}\n\n")

    report.write(
        "IMPORTANT: These results represent potential water "
        "detections based on a preliminary radar threshold. "
        "They are not independently validated flood measurements.\n"
    )

print("PROJECT REPORT GENERATED SUCCESSFULLY!")
print("Total potential water area:", round(total_area, 6), "sq km")
print("Chart saved:", chart_path)
print("Report saved:", report_path)