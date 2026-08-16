import time

class RobotMotion:
    def move(self, direction, distance):
        print("\n===== ROBOT MOTION =====")

        if direction == "LEFT":
            print("Turning left slightly to align with the object...")
            time.sleep(0.7)
        elif direction == "RIGHT":
            print("Turning right slightly to align with the object...")
            time.sleep(0.7)
        elif direction == "CENTER":
            print("Object is in front. Keeping alignment straight...")
            time.sleep(0.5)
        else:
            print("Unknown direction. Holding position...")
            return

        if distance == "FAR":
            print("Object is far. Moving forward at normal speed...")
            time.sleep(1.2)
        elif distance == "MEDIUM":
            print("Object is moderately close. Moving forward carefully...")
            time.sleep(1.0)
        elif distance == "NEAR":
            print("Object is near. Slowing down and preparing to stop...")
            time.sleep(0.8)
            print("Robot stopped near the object.")
        else:
            print("Unknown distance. Holding position...")
            return

        print("Navigation step completed.")