import re


# ==========================================================
# FIELD EXTRACTION
# ==========================================================

def extract_field(text, field):
    """
    Extract fields such as:

    Object Name: Cardboard Box
    Material: Paper
    Condition: Dry
    Waste Category: Dry Waste
    """

    pattern = rf"{re.escape(field)}\s*:\s*(.+)"
    match = re.search(pattern, text, re.IGNORECASE)

    if match:
        value = match.group(1).strip().lower()

        # Remove Markdown formatting
        value = value.replace("**", "")
        value = value.replace("__", "")
        value = value.strip()

        return value

    return ""


# ==========================================================
# DECISION ENGINE
# ==========================================================

def make_decision(semantic_result):

    text = semantic_result.lower()

    # ------------------------------------------------------
    # Extract information from Gemma
    # ------------------------------------------------------

    object_name = extract_field(text, "object name")
    material = extract_field(text, "material")
    condition = extract_field(text, "condition")
    category = extract_field(text, "waste category")

    print("\n[Decision Engine]")
    print("Object    :", object_name)
    print("Material  :", material)
    print("Condition :", condition)
    print("AI Category:", category)

    # ======================================================
    # SAFETY GATE: NON-WASTE OBJECTS
    # ======================================================

    non_waste_objects = [
        "person",
        "face",
        "human",
        "hand",
        "head",
        "body",
        "skin",
        "phone",
        "mobile",
        "wallet",
        "keys",
        "spectacles",
        "glasses",
        "watch",
        "shoe",
        "shoes"
    ]

    for item in non_waste_objects:
        if item in object_name or item in material:
            return {
                "category": "Not Waste",
                "bin": "UNKNOWN_BIN",
                "action": "IGNORE_OBJECT"
            }
    # ======================================================
    # RULE 1: ORGANIC / WET WASTE
    # ======================================================

    wet_objects = [

        # Fruits
    "banana",
    "banana peel",
    "orange",
    "orange peel",
    "apple",
    "apple peel",
    "melon",
    "melon slice",
    "watermelon",
    "watermelon slice",
    "papaya",
    "mango",
    "pineapple",
    "fruit",
    "fruit peel",
    "fruit waste",

    # Vegetables
    "vegetable",
    "vegetable peel",
    "vegetable waste",

    # Food
    "food",
    "food waste",
    "food leftovers",
    "food scrap",
    "food scraps",

    # Organic
    "organic waste",
    "leaf",
    "leaves",
    "garden waste"
    ]

    for item in wet_objects:

        if item in object_name or item in material:

            return {
                "category": "Wet Waste",
                "bin": "WET_BIN",
                "action": "PICK_AND_PLACE"
            }

    # ======================================================
    # RULE 2: TISSUE / PAPER TOWELS
    # ======================================================

    tissue_objects = [

        "tissue",
        "tissues",
        "paper towel",
        "paper towels",
        "used tissue",
        "used paper towel"
    ]

    for item in tissue_objects:

        if item in object_name:

            return {
                "category": "Dry Waste",
                "bin": "DRY_BIN",
                "action": "PICK_AND_PLACE"
            }

    # ======================================================
    # RULE 3: FLEXIBLE / MULTILAYER PACKAGING
    #
    # Snack wrappers, sachets, packets etc. are treated
    # as DRY waste in our 3-bin project.
    # ======================================================

    flexible_wrappers = [

        "wrapper",
        "snack wrapper",
        "food wrapper",

        "chips packet",
        "chip packet",
        "chips wrapper",

        "snack packet",
        "food packet",

        "packet",
        "sachet",

        "laminated wrapper",
        "multilayer wrapper",
        "multilayer packaging",
        "flexible packaging",

        "candy wrapper",
        "chocolate wrapper",
        "biscuit wrapper",
        "cookie wrapper",

        "foil wrapper",

        "instant noodle packet",
        "noodle packet",

        "tea sachet",
        "coffee sachet"
    ]

    for item in flexible_wrappers:

        if item in object_name:

            return {
                "category": "Dry Waste",
                "bin": "DRY_BIN",
                "action": "PICK_AND_PLACE"
            }

    # ======================================================
    # RULE 4: CONTAMINATED PAPER / CARDBOARD
    #
    # Important:
    # Paper/cardboard does NOT become Wet Waste because
    # it has food/liquid contamination.
    #
    # It remains DRY_BIN in our project.
    # ======================================================

    paper_material = (
        "paper" in material
        or "cardboard" in material
        or "cardstock" in material
        or "paper/cardboard" in material
    )

    contamination_words = [

        "soiled",
        "contaminated",
        "food residue",
        "food residue present",

        "stained",
        "stain",

        "dirty",
        "greasy",
        "grease",

        "oil",
        "oily",

        "sauce",

        "wet",
        "moist",
        "moisture",

        "liquid",
        "liquid residue",

        "food"
    ]

    if paper_material:

        if (
            any(word in text for word in contamination_words)
            or "soiled" in condition
            or "contaminated" in condition
            or "wet" in condition
            or "contains liquid" in condition
        ):

            return {
                "category": "Dry Waste",
                "bin": "DRY_BIN",
                "action": "PICK_AND_PLACE"
            }

    # ======================================================
    # RULE 5: PAPER / CARDBOARD
    #
    # IMPORTANT:
    # In THIS project, paper and cardboard are DRY WASTE.
    #
    # Do NOT send ordinary paper/cardboard directly to
    # RECYCLABLE_BIN.
    # ======================================================

    if (
        "paper" in material
        or "cardboard" in material
        or "cardstock" in material
        or "paper/cardboard" in material
    ):

        return {
            "category": "Dry Waste",
            "bin": "DRY_BIN",
            "action": "PICK_AND_PLACE"
        }

    # ======================================================
    # RULE 6: RECYCLABLE RIGID OBJECTS
    # ======================================================

    recyclable_objects = [

        # Plastic
        "plastic bottle",
        "plastic bottles",
        "plastic container",
        "plastic jar",
        "plastic box",
        "plastic can",

        # Glass
        "glass bottle",
        "glass bottles",
        "glass jar",
        "glass container",
        "glass cup",

        # Metal
        "metal can",
        "metal container",
        "metal box",
        "aluminum can",
        "aluminium can",
        "steel can",
        "tin can",

        # Other rigid recyclable packaging
        "recyclable bottle",
        "recyclable container"
    ]

    for item in recyclable_objects:

        if item in object_name:

            return {
                "category": "Recyclable Waste",
                "bin": "RECYCLABLE_BIN",
                "action": "PICK_AND_PLACE"
            }

    # ======================================================
    # RULE 7: GLASS MATERIAL
    # ======================================================

    if "glass" in material:

        return {
            "category": "Recyclable Waste",
            "bin": "RECYCLABLE_BIN",
            "action": "PICK_AND_PLACE"
        }

    # ======================================================
    # RULE 8: METAL MATERIAL
    # ======================================================

    if "metal" in material:

        return {
            "category": "Recyclable Waste",
            "bin": "RECYCLABLE_BIN",
            "action": "PICK_AND_PLACE"
        }

    # ======================================================
    # RULE 9: PLASTIC MATERIAL
    #
    # Rigid plastic → Recyclable
    # Flexible/unknown plastic → Dry
    # ======================================================

    if "plastic" in material:

        rigid_plastic_objects = [

            "bottle",
            "container",
            "jar",
            "box",
            "can"
        ]

        for item in rigid_plastic_objects:

            if item in object_name:

                return {
                    "category": "Recyclable Waste",
                    "bin": "RECYCLABLE_BIN",
                    "action": "PICK_AND_PLACE"
                }

        # Unknown/flexible plastic packaging
        # is treated as Dry Waste.

        return {
            "category": "Dry Waste",
            "bin": "DRY_BIN",
            "action": "PICK_AND_PLACE"
        }

    # ======================================================
    # RULE 10: EXPLICIT GEMMA CATEGORY
    #
    # Only use Gemma's category if our stronger material/
    # object rules did not already determine the answer.
    # ======================================================

    if "wet waste" in category:

        return {
            "category": "Wet Waste",
            "bin": "WET_BIN",
            "action": "PICK_AND_PLACE"
        }

    if "recyclable waste" in category:

        return {
            "category": "Recyclable Waste",
            "bin": "RECYCLABLE_BIN",
            "action": "PICK_AND_PLACE"
        }

    if "dry waste" in category:

        return {
            "category": "Dry Waste",
            "bin": "DRY_BIN",
            "action": "PICK_AND_PLACE"
        }

    # ======================================================
    # RULE 11: FALLBACK
    # ======================================================

    return {
        "category": "Unknown",
        "bin": "UNKNOWN_BIN",
        "action": "HOLD_AND_REQUEST_REVIEW"
    }