import time

from navigation.localization import estimate_position
from navigation.motion import RobotMotion


class IntegratedNavigation:
    def __init__(self):
        self.motion = RobotMotion()

    def navigate_to_object(self, image_width, bbox):
        """
        Convert YOLO bounding box into robot movement.

        Args:
            image_width (int): Width of the camera frame
            bbox (tuple): (x1, y1, x2, y2)
        """

        print("\n===== NAVIGATION =====")

        if not bbox or len(bbox) != 4:
            print("Invalid bounding box. Navigation skipped.")
            return

        direction, distance = estimate_position(image_width, bbox)

        print("Direction :", direction)
        print("Distance  :", distance)

        # Move robot based on localization output
        self.motion.move(direction, distance)

        # Final approach behavior
        if distance == "FAR":
            print("Approaching object from a long distance...")
            time.sleep(0.5)

        elif distance == "MEDIUM":
            print("Approaching object...")
            time.sleep(0.5)

        elif distance == "NEAR":
            print("Object reached. Stopping for pickup...")
            time.sleep(0.5)

        else:
            print("Unknown distance. Holding position.")
            time.sleep(0.5)