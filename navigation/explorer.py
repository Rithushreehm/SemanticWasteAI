class Explorer:

    def __init__(self):
        self.state = "SEARCHING"

    def searching(self):
        print("\nSearching for waste...")

    def waste_detected(self):
        self.state = "TARGET_FOUND"
        print("\nWaste detected!")

    def moving(self):
        self.state = "MOVING"
        print("Navigating to waste...")

    def collecting(self):
        self.state = "COLLECTING"
        print("Collecting waste...")

    def disposing(self):
        self.state = "DISPOSING"
        print("Disposing waste...")

    def resume(self):
        self.state = "SEARCHING"
        print("\nResuming exploration...")