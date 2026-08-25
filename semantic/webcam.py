import cv2
import json
import os

from .detector import detect
from .vision import analyze_image
from .decision import make_decision
from simulation.arm_simulator import ArmSimulator
from simulation.smart_lid import SmartLidSimulator
from navigation.integrated_navigation import IntegratedNavigation


def append_to_bridge_queue(object_name, bin_name):
    queue_path = "output/bridge_queue.json"
    queue = []

    if os.path.exists(queue_path):
        try:
            with open(queue_path, "r") as f:
                data = json.load(f)
                if isinstance(data, list):
                    queue = data
        except Exception:
            queue = []

    queue.append({
        "object_name": object_name,
        "bin_name": bin_name
    })

    with open(queue_path, "w") as f:
        json.dump(queue, f)


def main():
    print("\n==========================================")
    print(" SEMANTIC AI - WEBCAM WASTE SEGREGATION")
    print("==========================================")

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("ERROR: Could not open webcam.")
        return

    cv2.namedWindow("Semantic Waste AI - Webcam", cv2.WINDOW_NORMAL)

    print("\nWebcam started.")
    print("SPACE = Capture and analyze")
    print("Q = Quit")
    print("ESC = Quit\n")

    arm = ArmSimulator()
    lid = SmartLidSimulator()
    navigator = IntegratedNavigation()

    os.makedirs("output", exist_ok=True)

    while True:
        ret, frame = camera.read()

        if not ret:
            print("ERROR: Could not read webcam.")
            break

        cv2.imshow("Semantic Waste AI - Webcam", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q") or key == ord("Q") or key == 27:
            print("\nStopping webcam...")
            break

        if key == 32:
            image_path = "output/webcam_capture.jpg"
            cv2.imwrite(image_path, frame)

            print("\n==========================================")
            print("IMAGE CAPTURED")
            print("==========================================")

            print("\nRunning YOLO detector...")
            crops = detect(image_path)

            print(f"\nDetected {len(crops)} object(s)")

            if len(crops) == 0:
                print("\nNo waste detected.")
                print("Try moving the waste closer to the camera.")
                continue

            for index, crop in enumerate(crops):
                print("\n" + "=" * 60)
                print(f"OBJECT {index + 1}")
                print("=" * 60)

                crop_path = crop["crop"]
                bbox = crop["bbox"]

                print("Crop:", crop_path)
                print("BBox:", bbox)

                result = analyze_image(crop_path)

                print("\n===== SEMANTIC AI ANALYSIS =====")
                print(result)

                decision = make_decision(result)

                print("\n===== FINAL SEGREGATION DECISION =====")
                print("Category :", decision["category"])
                print("Bin      :", decision["bin"])
                print("Action   :", decision["action"])

                bridge_data = {
                    "object_name": f"Detected Waste {index + 1}",
                    "bin_name": decision["bin"]
                }

                with open("output/bridge.json", "w") as f:
                    json.dump(bridge_data, f)

                append_to_bridge_queue(
                    f"Detected Waste {index + 1}",
                    decision["bin"]
                )

                if decision["bin"] != "UNKNOWN_BIN":
                    image_width = frame.shape[1]
                    navigator.navigate_to_object(image_width, bbox)
                    arm.pick_and_place_on_lid("Detected Waste")
                    lid.tilt_to_bin(decision["bin"])
                else:
                    print("\nWaste requires manual review.")

            print("\nPress SPACE for another image.")
            print("Press Q or ESC to quit.")

    camera.release()
    cv2.destroyAllWindows()
    cv2.waitKey(1)

    print("\nWebcam stopped.")
    print("Program exited successfully.")


if __name__ == "__main__":
    main()