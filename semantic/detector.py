from ultralytics import YOLO
import cv2
import os

MODEL_PATH = r"D:\SemanticWasteAI\models\trained\semantic_waste_yolo11\weights\best.pt"
model = YOLO(MODEL_PATH)


def detect(image_path):
    img = cv2.imread(image_path)

    if img is None:
        print("ERROR: Could not read image:")
        print(image_path)
        return []

    results = model(
        image_path,
        conf=0.40,
        iou=0.45,
        imgsz=640,
        verbose=True
    )

    crops = []
    os.makedirs("output", exist_ok=True)

    crop_index = 0

    for r in results:
        boxes = r.boxes

        if boxes is None or len(boxes) == 0:
            continue

        for box in boxes:
            conf = float(box.conf[0])

            # Ignore weak detections
            if conf < 0.40:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            # Keep coordinates inside image
            h, w = img.shape[:2]
            x1 = max(0, min(x1, w - 1))
            y1 = max(0, min(y1, h - 1))
            x2 = max(0, min(x2, w))
            y2 = max(0, min(y2, h))

            if x2 <= x1 or y2 <= y1:
                continue

            crop = img[y1:y2, x1:x2]
            crop_path = f"output/crop_{crop_index}.jpg"

            cv2.imwrite(crop_path, crop)

            crops.append({
                "crop": crop_path,
                "bbox": (x1, y1, x2, y2),
                "class": int(box.cls[0]),
                "confidence": conf
            })

            crop_index += 1

    return crops