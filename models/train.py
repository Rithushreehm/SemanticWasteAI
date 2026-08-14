from ultralytics import YOLO
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

def main():
    model = YOLO(
        PROJECT_ROOT / "models" / "trained" /
        "semantic_waste_yolo11" / "weights" / "last.pt"
    )

    model.train(resume=True)

if __name__ == "__main__":
    main()