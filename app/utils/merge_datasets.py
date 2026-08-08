import shutil
from pathlib import Path

# =====================================================
# PROJECT PATHS
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA = PROJECT_ROOT / "data" / "processed"

# =====================================================
# DATASET LOCATIONS
# =====================================================

DATASETS = {
    "dry": RAW_DATA / "Extract_dry",
    "wet": RAW_DATA / "Extract_wet",
    "recyclable": RAW_DATA / "Extracted_Recyclable",
}

# =====================================================
# FINAL CLASS IDS
# =====================================================

CLASS_IDS = {
    "dry": 0,
    "wet": 1,
    "recyclable": 2,
}


# =====================================================
# CREATE OUTPUT FOLDERS
# =====================================================

def create_output_folders():

    folders = [
        PROCESSED_DATA / "train" / "images",
        PROCESSED_DATA / "train" / "labels",

        PROCESSED_DATA / "valid" / "images",
        PROCESSED_DATA / "valid" / "labels",

        PROCESSED_DATA / "test" / "images",
        PROCESSED_DATA / "test" / "labels",
    ]

    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)

    print("Output folders created.")


# =====================================================
# REWRITE YOLO LABEL CLASS
# =====================================================

def rewrite_label(label_path, output_label_path, new_class):

    with open(label_path, "r") as f:
        lines = f.readlines()

    new_lines = []

    for line in lines:

        parts = line.strip().split()

        if len(parts) < 5:
            continue

        parts[0] = str(new_class)

        new_lines.append(" ".join(parts))

    with open(output_label_path, "w") as f:
        f.write("\n".join(new_lines))


# =====================================================
# COPY DATASET
# =====================================================

def copy_dataset(category, dataset_path):

    print(f"\nProcessing {dataset_path.name}")

    class_id = CLASS_IDS[category]

    for split in ["train", "valid", "test"]:

        image_folder = dataset_path / split / "images"
        label_folder = dataset_path / split / "labels"

        if not image_folder.exists():
            print(f"  {split} folder not found.")
            continue

        output_images = PROCESSED_DATA / split / "images"
        output_labels = PROCESSED_DATA / split / "labels"

        image_count = 0

        for image in image_folder.iterdir():

            if image.suffix.lower() not in [
                ".jpg",
                ".jpeg",
                ".png",
                ".bmp",
                ".webp"
            ]:
                continue

            new_name = f"{category}_{dataset_path.name}_{image.name}"

            shutil.copy2(
                image,
                output_images / new_name
            )

            label = label_folder / f"{image.stem}.txt"

            if label.exists():

                rewrite_label(
                    label,
                    output_labels / f"{Path(new_name).stem}.txt",
                    class_id
                )

            image_count += 1

        print(f"  {split}: {image_count} images")


# =====================================================
# CREATE DATA.YAML
# =====================================================

def create_data_yaml():

    yaml_file = PROCESSED_DATA / "data.yaml"

    content = """train: train/images
val: valid/images
test: test/images

nc: 3

names:
  0: Dry Waste
  1: Wet Waste
  2: Recyclable Waste
"""

    with open(yaml_file, "w") as f:
        f.write(content)

    print("data.yaml created.")


# =====================================================
# MAIN
# =====================================================

def main():

    create_output_folders()

    print("\nScanning datasets...")

    for category, folder in DATASETS.items():

        print(f"\nCategory: {category}")

        if not folder.exists():
            print("Folder not found.")
            continue

        for dataset in folder.iterdir():

            if dataset.is_dir():
                copy_dataset(category, dataset)

    create_data_yaml()

    print("\nDataset merge completed successfully.")


if __name__ == "__main__":
    main()