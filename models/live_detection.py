from ultralytics import YOLO
from pathlib import Path
import cv2

# ==========================
# Project Root
# ==========================
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# ==========================
# Waste Detection Model
# ==========================
waste_model = YOLO(
    PROJECT_ROOT /
    "models" /
    "trained" /
    "semantic_waste_yolo11" /
    "weights" /
    "best.pt"
)

# ==========================
# General Object Detector
# (COCO pretrained)
# ==========================
general_model = YOLO(
    PROJECT_ROOT /
    "models" /
    "weights" /
    "yolo11n.pt"
)

# ==========================
# COCO classes that ARE waste
# ==========================
allowed_classes = [
    "bottle",
    "cup",
    "wine glass",
    "fork",
    "knife",
    "spoon",
    "bowl",
    "banana",
    "apple",
    "orange",
    "broccoli",
    "carrot",
    "pizza",
    "hot dog",
    "donut",
    "cake"
]

# ==========================
# Camera
# ==========================
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open camera")
    exit()

print("Press Q to quit.")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    # -----------------------
    # General Object Detection
    # -----------------------
    general_results = general_model.predict(
        frame,
        conf=0.35,
        verbose=False
    )

    waste_possible = False

    if len(general_results[0].boxes) > 0:

        for box in general_results[0].boxes:

            cls = int(box.cls[0])

            label = general_model.names[cls]

            if label in allowed_classes:
                waste_possible = True
                break

    # -----------------------
    # If object is NOT waste
    # -----------------------
    if not waste_possible:

        cv2.putText(
            frame,
            "NOT WASTE",
            (20,40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,0,255),
            2
        )

        cv2.imshow("SemanticWasteAI", frame)

    else:

        results = waste_model.predict(
            frame,
            conf=0.60,
            verbose=False
        )

        annotated = results[0].plot()

        if len(results[0].boxes) > 0:

            print("\nDetected Waste")

            for box in results[0].boxes:

                cls = int(box.cls[0])

                conf = float(box.conf[0])

                label = waste_model.names[cls]

                print(f"{label} : {conf:.2f}")

        else:

            cv2.putText(
                annotated,
                "Waste Not Identified",
                (20,40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0,0,255),
                2
            )

        cv2.imshow("SemanticWasteAI", annotated)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()