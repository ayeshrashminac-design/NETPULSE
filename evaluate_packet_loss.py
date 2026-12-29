
# NETPULSE - Packet Loss Anomaly Evaluation
# Independent evaluation using a fixed baseline

MEAN = 0.50
STD_DEV = 0.07

MEDIUM_BOUNDARY = MEAN + (2 * STD_DEV)
HIGH_BOUNDARY = MEAN + (3 * STD_DEV)

# (Test name, packet loss percentage, expected result)
test_cases = [
    ("Normal 01", 0.50, "Normal"),
    ("Normal 02", 0.40, "Normal"),
    ("Normal 03", 0.60, "Normal"),
    ("Normal 04", 0.50, "Normal"),
    ("Normal 05", 0.50, "Normal"),
    ("Anomaly 01", 0.70, "Anomaly"),
    ("Anomaly 02", 0.80, "Anomaly"),
    ("Anomaly 03", 1.00, "Anomaly"),
    ("Anomaly 04", 1.50, "Anomaly"),
    ("Anomaly 05", 2.00, "Anomaly"),
]

def detect_anomaly(value):
    return "Anomaly" if value > MEDIUM_BOUNDARY else "Normal"

TP = TN = FP = FN = 0

print("NETPULSE PACKET LOSS EVALUATION")
print("-" * 65)
print(f"Mean: {MEAN}%")
print(f"Standard deviation: {STD_DEV}%")
print(f"Medium boundary: {MEDIUM_BOUNDARY:.2f}%")
print(f"High boundary: {HIGH_BOUNDARY:.2f}%")
print("-" * 65)

for name, value, expected in test_cases:
    predicted = detect_anomaly(value)

    if expected == "Anomaly" and predicted == "Anomaly":
        TP += 1
    elif expected == "Normal" and predicted == "Normal":
        TN += 1
    elif expected == "Normal" and predicted == "Anomaly":
        FP += 1
    else:
        FN += 1

    print(
        f"{name:12} | {value:5.2f}% | "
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
print(f"TP: {TP}")
print(f"TN: {TN}")
print(f"FP: {FP}")
print(f"FN: {FN}")
print("-" * 65)
print(f"Accuracy:  {accuracy:.2f}%")
print(f"Precision: {precision:.2f}%")
print(f"Recall:    {recall:.2f}%")
print(f"F1-score:  {f1:.2f}%")
