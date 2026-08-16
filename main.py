import cv2
import time

from semantic.detector import detect
from semantic.vision import analyze_image
from semantic.decision import make_decision
from simulation.arm_simulator import ArmSimulator
from simulation.smart_lid import SmartLidSimulator


def main():
    print("\n==========================================")
    print(" SEMANTIC WASTE AI - AUTONOMOUS ROBOT")
    print("==========================================")

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("ERROR: Could not open webcam.")
        return

    cv2.namedWindow("Semantic Waste AI - Autonomous", cv2.WINDOW_NORMAL)

    print("\nAutonomous mode started.")
    print("Press Q or ESC to quit.\n")

    arm = ArmSimulator()
    lid = SmartLidSimulator()

    last_process_time = 0
    process_interval = 3.0   # seconds between automatic scans

    while True:
        ret, frame = camera.read()
        if not ret:
            print("ERROR: Could not read webcam.")
            break

        cv2.imshow("Semantic Waste AI - Autonomous", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == ord("Q") or key == 27:
            print("\nStopping autonomous mode...")
            break

        current_time = time.time()

        # Run detection automatically every few seconds
        if current_time - last_process_time >= process_interval:
            last_process_time = current_time
            frame_copy = frame.copy()
            image_path = "output/autonomous_capture.jpg"
            cv2.imwrite(image_path, frame)

            print("\n==========================================")
            print("FRAME CAPTURED")
            print("==========================================")

            print("\nRunning YOLO detector...")
            crops = detect(image_path)

            print(f"\nDetected {len(crops)} object(s)")

            if len(crops) == 0:
                print("\nNo waste detected.")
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

                if decision["bin"] != "UNKNOWN_BIN":
                    arm.pick_and_place_on_lid("Detected Waste")
                    lid.tilt_to_bin(decision["bin"])
                else:
                    print("\nWaste requires manual review.")

            print("\nAutonomous scan complete. Continuing patrol...\n")

    camera.release()
    cv2.destroyAllWindows()
    cv2.waitKey(1)

    print("\nAutonomous robot stopped.")
    print("Program exited successfully.")


if __name__ == "__main__":
    main()
        
