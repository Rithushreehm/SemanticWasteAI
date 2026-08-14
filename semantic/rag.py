import json
import os


# Get project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Knowledge database path
DB_PATH = os.path.join(BASE_DIR, "knowledge", "waste_db.json")


with open(DB_PATH, "r", encoding="utf-8") as f:
    waste_db = json.load(f)


def retrieve_information(llm_answer):
    """
    Find relevant waste information from the knowledge database
    using the semantic AI response.
    """

    answer = llm_answer.lower()

    for item, information in waste_db.items():

        if item.lower() in answer:
            return information

    return None