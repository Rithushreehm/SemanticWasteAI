class SafetyChecker:
    def is_safe(self, detected_objects):
        """
        detected_objects: list of strings like
        ["wall", "person", "bench", "stairs", "door"]
        """

        dangerous = {
            "wall",
            "bench",
            "stairs",
            "door",
            "person",
            "human",
            "human body",
            "chair",
            "table",
            "pillar",
            "obstacle"
        }

        for obj in detected_objects:
            obj = obj.lower().strip()

            if obj in dangerous:
                if obj == "person" or obj == "human":
                    return {
                        "safe": False,
                        "action": "STOP_AND_WAIT",
                        "reason": "Human detected in path"
                    }

                if obj == "stairs":
                    return {
                        "safe": False,
                        "action": "FORBIDDEN_ZONE",
                        "reason": "Stairs detected"
                    }

                if obj in {"wall", "bench", "door", "chair", "table", "pillar", "obstacle"}:
                    return {
                        "safe": False,
                        "action": "REROUTE",
                        "reason": f"{obj.capitalize()} detected in path"
                    }

        return {
            "safe": True,
            "action": "MOVE_FORWARD",
            "reason": "Path is clear"
        }


if __name__ == "__main__":
    checker = SafetyChecker()

    print(checker.is_safe(["wall"]))
    print(checker.is_safe(["person"]))
    print(checker.is_safe(["stairs"]))
    print(checker.is_safe(["clear"]))