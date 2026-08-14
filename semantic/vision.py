from ollama import chat
from PIL import Image
import tempfile
import os

print("Vision module started!")


def analyze_image(image_path):

    if not os.path.exists(image_path):
        return f"Error: Image not found:\n{image_path}"

    temp_path = None

    try:
        img = Image.open(image_path)

        # Keep images reasonably small for faster Gemma inference
        img.thumbnail((512, 512))

        temp = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".jpg"
        )

        temp_path = temp.name
        temp.close()

        img.save(temp_path, format="JPEG")

        print("Analyzing image with Semantic AI... Please wait.\n")

        prompt = """
You are the semantic reasoning module of an autonomous waste
collection and segregation robot.

Analyze the image carefully.

The object may be something that was NOT present in the
training dataset.

Determine:

1. Object Name
2. Material
3. Condition
   - Dry
   - Wet
   - Soiled/contaminated
   - Contains liquid
   - Unknown

4. Waste Category
   - Dry Waste
   - Wet Waste
   - Recyclable Waste

5. Reason
6. Recommended bin
   - DRY_BIN
   - WET_BIN
   - RECYCLABLE_BIN

IMPORTANT WASTE-SEGREGATION RULES:

1. Classify the WASTE MATERIAL, not simply the surface condition.

2. A packaging item does NOT become Wet Waste merely because
   it has liquid, moisture, stains, or food residue on it.

3. Examples:

   - Banana peel → Wet Waste
   - Fruit/vegetable waste → Wet Waste
   - Food leftovers → Wet Waste
   - Leaves/organic garden waste → Wet Waste

   - Dry paper → Dry Waste
   - Tissue → Dry Waste when dry
   - Cardboard packaging → Dry Waste
   - Paper/carton packaging with milk or liquid residue → Dry Waste
   - A milk carton with spilled milk on its surface → Dry Waste

   - Plastic bottle → Recyclable Waste
   - Glass bottle → Recyclable Waste
   - Metal can → Recyclable Waste

4. For packaging containing liquid:
   Ask:
   "Is the object itself organic waste, or is it packaging?"

   If it is packaging, classify according to the packaging material,
   not according to the liquid residue.

5. Do NOT classify a milk carton as Wet Waste just because
   milk is visible on or inside the carton.

6. Do NOT classify a plastic or glass container as Wet Waste
   merely because it contains liquid.

7. Wet Waste means primarily biodegradable/organic waste such as
   food scraps, fruit, vegetables, peels, and similar organic matter.

8. Recyclable Waste means recoverable materials such as
   plastic, glass, and metal packaging.

9. Dry Waste means non-wet non-organic waste such as paper,
   cardboard, tissues, and similar dry materials.

Return the answer clearly and concisely.
"""        

        response = chat(
            model="gemma3:4b",
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [temp_path]
                }
            ],
        )

        return response["message"]["content"]

    except Exception as e:
        return f"\nSemantic AI Error:\n{e}"

    finally:

        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except PermissionError:
                pass


if __name__ == "__main__":

    print("Main function running...\n")

    image = input("Enter image path:\n").strip().strip('"')

    result = analyze_image(image)

    print("\n==============================")
    print("Semantic AI Analysis")
    print("==============================")
    print(result)