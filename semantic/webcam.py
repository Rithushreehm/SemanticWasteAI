import cv2

from .detector import detect
from .vision import analyze_image
from .decision import make_decision
from simulation.arm_simulator import ArmSimulator
from simulation.smart_lid import SmartLidSimulator
from navigation.integrated_navigation import IntegratedNavigation


def main():

    print("\n==========================================")
    print(" SEMANTIC AI - WEBCAM WASTE SEGREGATION")
    print("==========================================")

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("ERROR: Could not open webcam.")
        return

    cv2.namedWindow(
        "Semantic Waste AI - Webcam",
        cv2.WINDOW_NORMAL
    )

    print("\nWebcam started.")
    print("SPACE = Capture and analyze")
    print("Q = Quit")
    print("ESC = Quit\n")

    arm = ArmSimulator()
    lid = SmartLidSimulator()
    navigator = IntegratedNavigation()

    while True:

        ret, frame = camera.read()

        if not ret:
            print("ERROR: Could not read webcam.")
            break

        cv2.imshow(
            "Semantic Waste AI - Webcam",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        # ==========================================
        # QUIT
        # ==========================================
        if key == ord("q") or key == ord("Q") or key == 27:
            print("\nStopping webcam...")
            break

        # ==========================================
        # SPACE = CAPTURE
        # ==========================================
        if key == 32:

            image_path = "output/webcam_capture.jpg"

            cv2.imwrite(image_path, frame)

            print("\n==========================================")
            print("IMAGE CAPTURED")
            print("==========================================")

            # ======================================
            # YOLO
            # ======================================
            print("\nRunning YOLO detector...")

            crops = detect(image_path)

            print(f"\nDetected {len(crops)} object(s)")

            # ======================================
            # NO OBJECT
            # ======================================
            if len(crops) == 0:
                print("\nNo waste detected.")
                print("Try moving the waste closer to the camera.")
                continue

            # ======================================
            # PROCESS OBJECTS
            # ======================================
            for index, crop in enumerate(crops):

                print("\n" + "=" * 60)
                print(f"OBJECT {index + 1}")
                print("=" * 60)

                crop_path = crop["crop"]
                bbox = crop["bbox"]

                print("Crop:", crop_path)
                print("BBox:", bbox)

                # ==================================
                # GEMMA
                # ==================================
                result = analyze_image(crop_path)

                print("\n===== SEMANTIC AI ANALYSIS =====")
                print(result)

                # ==================================
                # DECISION ENGINE
                # ==================================
                decision = make_decision(result)

                print("\n===== FINAL SEGREGATION DECISION =====")
                print("Category :", decision["category"])
                print("Bin      :", decision["bin"])
                print("Action   :", decision["action"])

                # ==================================
                # SIMULATED ARM + SMART LID
                # ==================================
                if decision["bin"] != "UNKNOWN_BIN":
                    image_width = frame.shape[1]
                    navigator.navigate_to_object(image_width, bbox)
                    arm.pick_and_place_on_lid("Detected Waste")
                    lid.tilt_to_bin(decision["bin"])
                else:
                    print("\nWaste requires manual review.")

            print("\nPress SPACE for another image.")
            print("Press Q or ESC to quit.")

    # ==========================================
    # CLEANUP
    # ==========================================
    camera.release()
    cv2.destroyAllWindows()
    cv2.waitKey(1)

    print("\nWebcam stopped.")
    print("Program exited successfully.")


if __name__ == "__main__":
    main()