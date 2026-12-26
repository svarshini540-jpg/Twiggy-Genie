"""Deterministic explanations for counterfactual meal decisions."""

def explain_decision(result):
    counts = result["excluded"]
    feasible = result["feasible_count"]
    alternatives = result["alternatives"]

    labels = {
        "city": "Outside delivery city",
        "query": "Different dish preference",
        "safety": "Dietary or allergy incompatibility",
        "closed": "Restaurant currently closed",
        "temporal": "Outside simulated serving hours",
        "hard_budget": "Exceeds remaining profile budget",
        "flexible": "Exceeds requested budget or delivery time"
    }

    evidence = [
        {
            "constraint": key,
            "label": labels[key],
            "count": count
        }
        for key, count in counts.items()
        if key in labels and count > 0
    ]

    changes = []

    for meal in alternatives:
        extra_budget = meal["extra_budget"]
        extra_minutes = meal["extra_minutes"]

        if meal["price"] > result["hard_cap"]:
            continue

        if extra_budget and extra_minutes:
            kind = "joint_adjustment"
        elif extra_budget:
            kind = "budget_adjustment"
        elif extra_minutes:
            kind = "delivery_adjustment"
        else:
            continue

        changes.append({
            "dish_id": meal["id"],
            "dish": meal["name"],
            "restaurant": meal["restaurant"],
            "type": kind,
            "extra_budget": extra_budget,
            "extra_minutes": extra_minutes,
            "required_budget": max(
                result["budget"], meal["price"]
            ),
            "required_minutes": max(
                result["minutes"], meal["eta"]
            ),
            "price": meal["price"],
            "eta": meal["eta"]
        })

    if feasible:
        status = "FEASIBLE"
        summary = (
            f"{feasible} catalogue options satisfy the "
            "current simulation constraints."
        )
    elif changes:
        status = "ADJUSTABLE"
        summary = (
            "No exact feasible option. Pareto-minimal "
            "budget or delivery adjustments are available."
        )
    elif result.get("future_options"):
        status = "WAIT_AVAILABLE"
        summary = (
            "No current exact match. Future simulated "
            "serving windows may provide alternatives."
        )
    elif result.get("substitutes"):
        status = "SUBSTITUTION_AVAILABLE"
        summary = (
            "No exact feasible match. Different dishes "
            "are available within current limits."
        )
    else:
        status = "INFEASIBLE"
        summary = (
            "No verified alternative satisfies the "
            "protected constraints."
        )

    return {
        "version": "1.0",
        "status": status,
        "summary": summary,
        "method": "Deterministic Pareto counterfactual analysis",
        "evidence": evidence,
        "minimum_changes": changes,
        "protected_constraints": [
            "Profile dietary restrictions",
            "Listed allergy exclusions",
            "Remaining profile budget",
            "Delivery city"
        ],
        "read_only": True,
        "limitations": [
            "Catalogue-based evidence only",
            "Exclusion counts may overlap",
            "Delivery estimates are simulated",
            "Alternatives require fresh checkout validation",
            "Listed allergens do not guarantee absence of cross-contact"
        ]
    }
