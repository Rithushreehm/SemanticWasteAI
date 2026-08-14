from ultralytics import YOLO
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

model = YOLO(
    PROJECT_ROOT / "models" / "trained" / "semantic_waste_yolo11" / "weights" / "best.pt"
)

results = model.predict(
    source=PROJECT_ROOT / "data" / "processed" / "test" / "images",
    imgsz=640,
    conf=0.25,
    save=True
)

print("Prediction completed!")