from .detector import detect
from .vision import analyze_image
from .decision import make_decision
from simulation.bin_simulator import BinSimulator
from navigation.localization import estimate_position
from navigation.motion import RobotMotion

import cv2


def process_image(image):

    robot = BinSimulator()

    motion = RobotMotion()

    print("\nRunning YOLO detector...")

    crops = detect(image)

    print(f"\nDetected {len(crops)} object(s)\n")

    # Read image once
    img = cv2.imread(image)

    image_width = img.shape[1]

    # ==================================================
    # YOLO DETECTED OBJECT
    # ==================================================

    if crops:

        for obj in crops:

            crop_path = obj["crop"]
            bbox = obj["bbox"]

            print("=" * 60)
            print("Crop:", crop_path)

            semantic_result = analyze_image(crop_path)

            print("\n===== SEMANTIC AI ANALYSIS =====")
            print(semantic_result)

            # ------------------------------------------
            # LOCALIZATION
            # ------------------------------------------

            direction, distance = estimate_position(
                image_width,
                bbox
            )

            print("\n===== LOCALIZATION =====")
            print("Direction :", direction)
            print("Distance  :", distance)
            motion.move(direction, distance)

            # ------------------------------------------
            # DECISION
            # ------------------------------------------

            decision = make_decision(semantic_result)

            print("\n===== FINAL SEGREGATION DECISION =====")
            print("Category :", decision["category"])
            print("Bin      :", decision["bin"])
            print("Action   :", decision["action"])

            robot.segregate(
                "Detected Waste",
                decision["bin"]
            )

    # ==================================================
    # YOLO DID NOT DETECT OBJECT
    # ==================================================

    else:

        print("\nYOLO did not detect a known object.")
        print("Activating Semantic AI fallback...\n")

        semantic_result = analyze_image(image)

        print("\n===== SEMANTIC AI ANALYSIS =====")
        print(semantic_result)

        decision = make_decision(semantic_result)

        print("\n===== FINAL SEGREGATION DECISION =====")
        print("Category :", decision["category"])
        print("Bin      :", decision["bin"])
        print("Action   :", decision["action"])

        robot.segregate(
            "Detected Waste",
            decision["bin"]
        )

    robot.show_bins()


def main():

    image = input("Image Path : ").strip().strip('"')

    process_image(image)


if __name__ == "__main__":
    main()