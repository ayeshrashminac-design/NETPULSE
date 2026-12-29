
# NETPULSE - Independent Statistical Evaluation
# Uses a fixed baseline from measurements 3-7.
# Does not modify the database.

import math

# Fixed baseline
MEAN = 41.80
STD_DEV = 1.17

MEDIUM_BOUNDARY = MEAN + (2 * STD_DEV)
HIGH_BOUNDARY = MEAN + (3 * STD_DEV)

# Test data: (Test name, latency, actual expected class)
test_cases = [
    ("Normal 01", 40.0, "Normal"),
    ("Normal 02", 42.0, "Normal"),
    ("Normal 03", 41.0, "Normal"),
    ("Normal 04", 43.0, "Normal"),
    ("Normal 05", 43.0, "Normal"),
    ("Normal 06", 42.5, "Normal"),
    ("Normal 07", 43.5, "Normal"),
    ("Anomaly 01", 44.5, "Anomaly"),
    ("Anomaly 02", 46.0, "Anomaly"),
    ("Anomaly 03", 50.0, "Anomaly"),
]

def detect_anomaly(latency):
    if latency > MEDIUM_BOUNDARY:
        return "Anomaly"
    return "Normal"

TP = 0
TN = 0
FP = 0
FN = 0

print("NETPULSE INDEPENDENT EVALUATION")
print("-" * 65)
print(f"Fixed mean: {MEAN} ms")
print(f"Standard deviation: {STD_DEV} ms")
print(f"Medium boundary: {MEDIUM_BOUNDARY:.2f} ms")
print(f"High boundary: {HIGH_BOUNDARY:.2f} ms")
print("-" * 65)

for name, latency, expected in test_cases:
    predicted = detect_anomaly(latency)

    if expected == "Anomaly" and predicted == "Anomaly":
        TP += 1
    elif expected == "Normal" and predicted == "Normal":
        TN += 1
    elif expected == "Normal" and predicted == "Anomaly":
        FP += 1
    else:
        FN += 1

    print(
        f"{name:12} | {latency:6.2f} ms | "
        f"Expected: {expected:7} | Predicted: {predicted}"
    )

total = len(test_cases)
accuracy = (TP + TN) / total * 100
precision = TP / (TP + FP) * 100 if TP + FP else 0
recall = TP / (TP + FN) * 100 if TP + FN else 0
f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0
)

print("-" * 65)
print("CONFUSION MATRIX")
print(f"True Positives (TP):  {TP}")
print(f"True Negatives (TN):  {TN}")
print(f"False Positives (FP): {FP}")
print(f"False Negatives (FN): {FN}")

print("-" * 65)
print(f"Accuracy:  {accuracy:.2f}%")
print(f"Precision: {precision:.2f}%")
print(f"Recall:    {recall:.2f}%")
print(f"F1-score:  {f1:.2f}%")
