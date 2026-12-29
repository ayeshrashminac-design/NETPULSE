
import math

print("NETPULSE DNS RESPONSE TIME EVALUATION")
print("-" * 65)

# Fixed baseline from the first five Test Lab measurements
mean = 21.80
std_dev = 1.17

medium_boundary = mean + (2 * std_dev)
high_boundary = mean + (3 * std_dev)

print(f"Mean: {mean:.2f} ms")
print(f"Standard deviation: {std_dev:.2f} ms")
print(f"Medium boundary: {medium_boundary:.2f} ms")
print(f"High boundary: {high_boundary:.2f} ms")
print("-" * 65)

test_cases = [
    (20, "Normal"),
    (22, "Normal"),
    (21, "Normal"),
    (23, "Normal"),
    (23, "Normal"),
    (25, "Anomaly"),
    (27, "Anomaly"),
    (30, "Anomaly"),
    (35, "Anomaly"),
    (40, "Anomaly")
]

correct = 0

for i, (value, expected) in enumerate(test_cases, 1):
    predicted = "Anomaly" if value > medium_boundary else "Normal"

    if predicted == expected:
        correct += 1

    print(
        f"Test {i:02d} | {value:5.2f} ms | "
        f"Expected: {expected:7} | Predicted: {predicted}"
    )

accuracy = (correct / len(test_cases)) * 100

print("-" * 65)
print(f"Correct predictions: {correct}/{len(test_cases)}")
print(f"Accuracy: {accuracy:.2f}%")
print("-" * 65)
