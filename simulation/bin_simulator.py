import time


class BinSimulator:

    def __init__(self):
        self.bins = {
            "WET_BIN": [],
            "DRY_BIN": [],
            "RECYCLABLE_BIN": []
        }

    def move_to_bin(self, bin_name):
        print(f"\nRobot navigating to {bin_name}...")
        time.sleep(1)

        print(f"Robot reached {bin_name}")

    def open_bin(self, bin_name):
        print(f"Opening {bin_name}...")
        time.sleep(0.5)

    def place_waste(self, object_name, bin_name):
        print(f"Placing {object_name} into {bin_name}...")
        time.sleep(1)

        self.bins[bin_name].append(object_name)

        print("Waste successfully placed.")

    def close_bin(self, bin_name):
        print(f"Closing {bin_name}...")
        time.sleep(0.5)

    def segregate(self, object_name, bin_name):

        if bin_name not in self.bins:
            print("Unknown bin. Waste not placed.")
            return

        print("\n==============================")
        print("AUTONOMOUS SEGREGATION")
        print("==============================")

        print("Object :", object_name)
        print("Target :", bin_name)

        self.move_to_bin(bin_name)
        self.open_bin(bin_name)
        self.place_waste(object_name, bin_name)
        self.close_bin(bin_name)

        print("\nSegregation completed.")

    def show_bins(self):

        print("\n==============================")
        print("BIN STATUS")
        print("==============================")

        for bin_name, objects in self.bins.items():

            print(f"\n{bin_name}")

            if objects:
                for obj in objects:
                    print(f"  - {obj}")
            else:
                print("  Empty")
if __name__ == "__main__":

    robot = BinSimulator()

    robot.segregate(
        "Cardboard Box",
        "RECYCLABLE_BIN"
    )

    robot.show_bins()