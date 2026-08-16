import time


class SmartLidSimulator:
    def tilt_to_bin(self, bin_name):
        print("\n===== SMART LID =====")

        if bin_name == "WET_BIN":
            print("Tilting lid to WET_BIN side...")
        elif bin_name == "DRY_BIN":
            print("Tilting lid to DRY_BIN side...")
        elif bin_name == "RECYCLABLE_BIN":
            print("Tilting lid to RECYCLABLE_BIN side...")
        else:
            print("Unknown bin. Keeping lid centered.")
            return

        time.sleep(1)
        print("Waste dropped into correct compartment.")
        print("Lid returning to center...")
        time.sleep(0.8)