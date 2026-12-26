from decision_explainer import explain_decision


def result(**overrides):
    data = {
        "excluded": {},
        "feasible_count": 0,
        "alternatives": [],
        "budget": 150,
        "hard_cap": 500,
        "minutes": 20,
        "future_options": [],
        "substitutes": []
    }
    data.update(overrides)
    return data


def meal(price=175, eta=20):
    return {
        "id": "TEST001",
        "name": "Test meal",
        "restaurant": "Test restaurant",
        "price": price,
        "eta": eta,
        "extra_budget": max(0, price-150),
        "extra_minutes": max(0, eta-20)
    }


def test_feasible_explanation():
    e = explain_decision(result(feasible_count=3))
    assert e["status"] == "FEASIBLE"
    assert e["read_only"] is True


def test_budget_adjustment():
    e = explain_decision(result(alternatives=[meal()]))
    c = e["minimum_changes"][0]
    assert e["status"] == "ADJUSTABLE"
    assert c["type"] == "budget_adjustment"
    assert c["extra_budget"] == 25
    assert c["required_budget"] == 175


def test_delivery_adjustment():
    e = explain_decision(
        result(alternatives=[meal(140,28)])
    )
    c = e["minimum_changes"][0]
    assert c["type"] == "delivery_adjustment"
    assert c["extra_minutes"] == 8


def test_joint_adjustment():
    e = explain_decision(
        result(alternatives=[meal(175,28)])
    )
    assert e["minimum_changes"][0]["type"] == "joint_adjustment"


def test_hard_budget_cannot_be_relaxed():
    e = explain_decision(
        result(alternatives=[meal(600,25)])
    )
    assert e["minimum_changes"] == []
    assert e["status"] == "INFEASIBLE"


def test_future_availability():
    e = explain_decision(result(future_options=[meal()]))
    assert e["status"] == "WAIT_AVAILABLE"


def test_substitution_available():
    e = explain_decision(result(substitutes=[meal()]))
    assert e["status"] == "SUBSTITUTION_AVAILABLE"


def test_infeasible():
    e = explain_decision(result())
    assert e["status"] == "INFEASIBLE"


def test_protected_constraints():
    e = explain_decision(result())
    assert len(e["protected_constraints"]) == 4
    assert "Listed allergy exclusions" in e["protected_constraints"]
    assert "Remaining profile budget" in e["protected_constraints"]


def test_evidence_counts():
    e = explain_decision(
        result(excluded={"safety":5,"city":20,"closed":0})
    )
    counts = {
        x["constraint"]:x["count"]
        for x in e["evidence"]
    }
    assert counts == {"safety":5,"city":20}
