from .detector import detect
from .vision import analyze_image
from .decision import make_decision
from simulation.bin_simulator import BinSimulator


def process_image(image):

    robot = BinSimulator()

    print("\nRunning YOLO detector...")

    crops = detect(image)

    print(f"\nDetected {len(crops)} object(s)\n")

    # ==================================================
    # YOLO DETECTED OBJECT
    # ==================================================

    if crops:

        for crop in crops:

            print("=" * 60)
            print("Crop:", crop)

            semantic_result = analyze_image(crop)

            print("\n===== SEMANTIC AI ANALYSIS =====")
            print(semantic_result)

            decision = make_decision(semantic_result)

            print("\n===== FINAL SEGREGATION DECISION =====")
            print("Category :", decision["category"])
            print("Bin      :", decision["bin"])
            print("Action   :", decision["action"])

            # Autonomous bin segregation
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

        # Autonomous bin segregation
        robot.segregate(
            "Detected Waste",
            decision["bin"]
        )

    # Show virtual bins
    robot.show_bins()


def main():

    image = input("Image Path : ").strip().strip('"')

    process_image(image)


if __name__ == "__main__":
    main()