import json

with open("knowledge/waste_db.json", "r") as f:
    waste_db = json.load(f)


def retrieve_information(llm_answer):

    answer = llm_answer.lower()

    for item in waste_db:

        if item in answer:
            return waste_db[item]

    return None