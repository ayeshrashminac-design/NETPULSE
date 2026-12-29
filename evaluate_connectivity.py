
print("NETPULSE CONNECTIVITY EVALUATION")
print("-" * 65)

test_cases = [
    (1, "Normal"),
    (1, "Normal"),
    (1, "Normal"),
    (1, "Normal"),
    (1, "Normal"),
    (0, "Anomaly"),
    (0, "Anomaly"),
    (0, "Anomaly"),
    (0, "Anomaly"),
    (0, "Anomaly")
]

correct = 0

for i, (availability, expected) in enumerate(test_cases, 1):

    predicted = "Normal" if availability == 1 else "Anomaly"

    status = "Available" if availability == 1 else "Unavailable"

    if predicted == expected:
        correct += 1

    print(
        f"Test {i:02d} | {status:11} | "
        f"Expected: {expected:7} | Predicted: {predicted}"
    )

accuracy = (correct / len(test_cases)) * 100

print("-" * 65)
print(f"Correct predictions: {correct}/{len(test_cases)}")
print(f"Accuracy: {accuracy:.2f}%")
print("-" * 65)
