def classify_waste(category):
    category = category.lower().strip()

    if "dry" in category:
        return {
            "category": "Dry Waste",
            "bin": "DRY_BIN",
            "action": "Place waste in dry waste bin"
        }

    elif "wet" in category:
        return {
            "category": "Wet Waste",
            "bin": "WET_BIN",
            "action": "Place waste in wet waste bin"
        }

    elif "recyclable" in category or "recycle" in category:
        return {
            "category": "Recyclable Waste",
            "bin": "RECYCLABLE_BIN",
            "action": "Place waste in recyclable waste bin"
        }

    else:
        return {
            "category": "Unknown",
            "bin": "NO_BIN",
            "action": "Do not sort automatically"
        }