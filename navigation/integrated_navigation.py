import time

from navigation.localization import estimate_position
from navigation.motion import RobotMotion
from navigation.safety import SafetyChecker
from navigation.geofence import GeofenceChecker


class IntegratedNavigation:
    def __init__(self):
        self.motion = RobotMotion()
        self.safety = SafetyChecker()
        self.geofence = GeofenceChecker()

    def navigate_to_object(self, image_width, bbox, detected_objects=None):
        print("\n===== NAVIGATION =====")

        if not bbox or len(bbox) != 4:
            print("Invalid bounding box. Navigation skipped.")
            return

        detected_objects = detected_objects or []

        safety_result = self.safety.is_safe(detected_objects)
        print("Safety Check :", safety_result["reason"])
        print("Safety Action:", safety_result["action"])

        if not safety_result["safe"]:
            print("Navigation blocked.")
            return

        x1, y1, x2, y2 = bbox
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2

        geofence_result = self.geofence.check_point(center_x, center_y)
        print("Geofence Check :", geofence_result["reason"])
        print("Geofence Action:", geofence_result["action"])

        if not geofence_result["safe"]:
            print("Navigation blocked by geofence.")
            return

        direction, distance = estimate_position(image_width, bbox)

        print("Direction :", direction)
        print("Distance  :", distance)

        self.motion.move(direction, distance)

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