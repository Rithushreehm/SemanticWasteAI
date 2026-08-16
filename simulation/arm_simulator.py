import time


class ArmSimulator:
    def pick_and_place_on_lid(self, object_name):
        print("\n===== ROBOT ARM =====")
        print("Arm extending...")
        time.sleep(0.8)

        print("Gripper opening...")
        time.sleep(0.5)

        print(f"Picking {object_name}...")
        time.sleep(1)

        print("Gripper closing...")
        time.sleep(0.5)

        print("Lifting object...")
        time.sleep(0.8)

        print("Placing object on smart lid...")
        time.sleep(1)

        print("Arm retracting...")
        time.sleep(0.8)