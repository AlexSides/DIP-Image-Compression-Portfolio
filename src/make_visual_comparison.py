from pathlib import Path
import cv2
import matplotlib.pyplot as plt

project = Path(".")
plot_dir = project / "results" / "plots"
plot_dir.mkdir(parents=True, exist_ok=True)

paths = [
    ("Original", project / "datasets" / "dataset_224" / "images" / "test_Image_1.jpg"),
    ("Lossless", project / "outputs" / "lossless" / "224" / "test_Image_1_lossless.png"),
    ("DCT", project / "outputs" / "dct" / "224" / "test_Image_1_dct.png"),
    ("Wavelet", project / "outputs" / "wavelet" / "224" / "test_Image_1_wavelet.png"),
    ("Fractal-style", project / "outputs" / "fractal" / "224" / "test_Image_1_fractal.png"),
]

images = []

for label, path in paths:
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"Could not read {label}: {path}")
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    images.append((label, img))

plt.figure(figsize=(15, 4))

for i, (label, img) in enumerate(images, start=1):
    plt.subplot(1, len(images), i)
    plt.imshow(img)
    plt.title(label)
    plt.axis("off")

plt.tight_layout()

out_path = plot_dir / "visual_comparison_224_test_Image_1.png"
plt.savefig(out_path, dpi=300)
plt.close()

print(f"Saved: {out_path}")
