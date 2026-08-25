class GeofenceChecker:
    def __init__(self, min_x=0, max_x=640, min_y=0, max_y=480):
        self.min_x = min_x
        self.max_x = max_x
        self.min_y = min_y
        self.max_y = max_y

    def is_inside(self, x, y):
        return self.min_x <= x <= self.max_x and self.min_y <= y <= self.max_y

    def check_point(self, x, y):
        if self.is_inside(x, y):
            return {
                "safe": True,
                "action": "MOVE",
                "reason": "Inside allowed area"
            }

        return {
            "safe": False,
            "action": "STOP",
            "reason": "Outside geofence"
        }
if __name__ == "__main__":
    geo = GeofenceChecker()
    print(geo.check_point(100, 100))
    print(geo.check_point(700, 100))