import time

from navigation.explorer import Explorer


class RobotController:

    def __init__(self):
        self.explorer = Explorer()

    def start(self):

        print("=" * 50)
        print("SEMANTIC WASTE AI ROBOT")
        print("=" * 50)

        while True:

            # --------------------------
            # SEARCHING
            # --------------------------
            self.explorer.searching()
            print("Scanning environment...")
            time.sleep(2)

            waste_found = input("\nWaste detected? (y/n/q): ").lower().strip()

            if waste_found == "q":
                print("\nRobot stopped.")
                break

            if waste_found == "n":
                print("Nothing detected.\n")
                continue

            if waste_found != "y":
                print("Invalid input. Please enter y, n, or q.\n")
                continue

            # --------------------------
            # TARGET FOUND
            # --------------------------
            self.explorer.waste_detected()

            # --------------------------
            # NAVIGATION
            # --------------------------
            self.explorer.moving()
            print("Calculating path...")
            time.sleep(2)
            print("Reached waste.")

            # --------------------------
            # PICKING
            # --------------------------
            self.explorer.collecting()
            time.sleep(2)
            print("Waste picked.")

            # --------------------------
            # SMART LID
            # --------------------------
            self.explorer.disposing()
            time.sleep(2)
            print("Waste segregated.")

            self.explorer.resume()


if __name__ == "__main__":
    robot = RobotController()
    robot.start()