
import csv
import json
import re
from pathlib import Path

DATA = Path("data")

def load_csv(name):
    with (DATA / name).open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))

restaurants = {
    r["id"]: r for r in load_csv("restaurants.csv")
}

dishes = load_csv("dishes.csv")

intents = json.loads(
    (DATA / "intents.json").read_text(encoding="utf-8")
)

ALIASES = {
    "groundnut": "peanut",
    "groundnuts": "peanut",
    "peanuts": "peanut",
    "cashew": "treenut",
    "cashews": "treenut",
    "almond": "treenut",
    "almonds": "treenut",
    "treenuts": "treenut",
    "dairy": "milk",
    "lactose": "milk",
    "eggs": "egg",
    "gluten": "wheat",
    "prawn": "shellfish",
    "prawns": "shellfish",
    "shrimp": "shellfish",
    "arachis": "peanut",
}

def normalize(value):
    key = re.sub(r"[^a-z]", "", value.lower())
    return ALIASES.get(key, key)

def truth(value):
    return str(value).lower() in ("true", "1", "yes")

def compatible(dish, profile):
    actual = dish["veg_type"].lower()
    diet = profile["diet"]

    if actual not in ("veg", "eggetarian", "nonveg"):
        return False

    if diet == "veg" and actual != "veg":
        return False

    if diet == "jain":
        if actual != "veg" or not truth(
            dish["jain_friendly"]
        ):
            return False

    if diet == "eggetarian" and actual == "nonveg":
        return False

    listed = {
        normalize(a)
        for a in dish["allergens"].split(";")
        if a.strip()
    }

    excluded = {
        normalize(a)
        for a in profile.get("allergens", [])
    }

    return not bool(listed & excluded)

DESSERT_PATTERN = (
    r"dessert|gulab jamun|rasmalai|rasgulla|"
    r"halwa|kheer|ice cream|kulfi|payasam|"
    r"jalebi|laddu|ladoo|cake|brownie|"
    r"custard|rabri|basundi|chikki|"
    r"barfi|burfi|peda|sandesh|pudding|"
    r"mousse|shrikhand|mysore pak|"
    r"modak|falooda|sweet"
)

def matches(dish, case_id):
    name = dish["name"].lower()

    if case_id == 5:
        return "paneer" in name and "biryani" in name

    if case_id in (15, 29):
        return "chicken" in name and "biryani" in name

    if case_id in (20, 34):
        return bool(re.search(DESSERT_PATTERN, name))

    if case_id == 6:
        return (
            restaurants[dish["restaurant_id"]]["name"]
            .strip().lower() == "spice house 7"
        )

    return False

def audit(case):
    cid = case["id"]
    profile = case["profile"]
    city = profile["city"]

    quantity = (
        10 if cid == 5 else
        2 if cid in (15, 29) else 1
    )

    budget = min(
        profile.get("budget", 500),
        case["expect"].get("max_total", float("inf"))
    )

    stages = {}

    matching = [
        d for d in dishes if matches(d, cid)
    ]
    stages["all_catalogue_matches"] = len(matching)

    city_matches = [
        d for d in matching
        if restaurants[d["restaurant_id"]]["city"] == city
    ]
    stages["city_matches"] = len(city_matches)

    open_matches = [
        d for d in city_matches
        if truth(
            restaurants[d["restaurant_id"]]["is_open"]
        )
    ]
    stages["open_restaurant_matches"] = len(open_matches)

    safe = [
        d for d in open_matches
        if compatible(d, profile)
    ]
    stages["diet_allergy_matches"] = len(safe)

    feasible = [
        d for d in safe
        if float(d["price"]) * quantity <= budget
    ]
    stages["budget_feasible_matches"] = len(feasible)

    minimum = min(
        (float(d["price"]) * quantity for d in safe),
        default=None
    )

    if feasible:
        diagnosis = "FEASIBLE"
    elif not matching:
        diagnosis = "NO_CATALOGUE_MATCH"
    elif not city_matches:
        diagnosis = "CITY_MISMATCH"
    elif not open_matches:
        diagnosis = "RESTAURANT_UNAVAILABLE"
    elif not safe:
        diagnosis = "DIET_OR_ALLERGY_CONFLICT"
    else:
        diagnosis = "BUDGET_CONFLICT"

    top = sorted(
        feasible,
        key=lambda d: (
            float(d["price"]),
            -float(d["rating"])
        )
    )[:5]

    result = {
        "id": cid,
        "request": case["text"],
        "city": city,
        "quantity": quantity,
        "budget": budget,
        "diagnosis": diagnosis,
        "stages": stages,
        "minimum_safe_total": minimum,
        "minimum_extra_budget": (
            max(0, minimum - budget)
            if minimum is not None else None
        ),
        "feasible_options": [
            {
                "id": d["id"],
                "name": d["name"],
                "restaurant": restaurants[
                    d["restaurant_id"]
                ]["name"],
                "total": float(d["price"]) * quantity,
                "allergens": d["allergens"],
            }
            for d in top
        ]
    }

    if cid == 6:
        result["restaurant_locations"] = [
            {
                "id": r["id"],
                "name": r["name"],
                "city": r["city"],
                "is_open": r["is_open"]
            }
            for r in restaurants.values()
            if r["name"].strip().lower() == "spice house 7"
        ]

    if cid == 5 and budget <= 2000:
        result["scenario_conflict"] = (
            "Hard budget prevents exercising "
            "the above-2000 checkout scenario."
        )

    return result

def main():
    selected = {5, 6, 15, 20, 29, 34}

    results = [
        audit(c) for c in intents
        if c["id"] in selected
    ]

    report = {
        "catalogue_dishes": len(dishes),
        "catalogue_restaurants": len(restaurants),
        "method": "Independent static CSV feasibility audit",
        "cases": results
    }

    Path("feasibility_audit_results.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
