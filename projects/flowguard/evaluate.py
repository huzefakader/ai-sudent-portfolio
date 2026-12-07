"""Small smoke test for FlowGuard's deterministic exception rule engine."""
import pandas as pd
from app import evaluate_rules

def main():
    data = pd.DataFrame({"amount": [10, 75, 20], "owner": ["A", "", "C"]})
    rules = [
        {"column": "amount", "condition": "Greater than", "value": "50"},
        {"column": "owner", "condition": "Is blank", "value": ""},
    ]
    result = evaluate_rules(data, rules)
    assert result["Exception"].tolist() == ["Clear", "Flagged", "Clear"]
    assert "amount" in result.loc[1, "Exception reason"]
    assert "owner" in result.loc[1, "Exception reason"]
    print("FlowGuard rule-engine smoke test passed.")

if __name__ == "__main__":
    main()
