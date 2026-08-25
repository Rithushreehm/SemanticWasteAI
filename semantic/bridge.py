class SimulationBridge:
    def __init__(self, simulator):
        self.simulator = simulator

    def run_action(self, object_name, bin_name, direction=None, distance=None):
        print("\n===== SIMULATION BRIDGE =====")
        print("Object :", object_name)
        print("Bin    :", bin_name)
        print("Dir    :", direction)
        print("Dist   :", distance)

        self.simulator.set_target(object_name, bin_name, direction, distance)