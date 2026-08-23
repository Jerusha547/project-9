import json
from collections import Counter


def load_audit(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def severity_counts(data):
    counts = Counter({
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0,
    })

    for vuln in data.get("vulnerabilities", []):
        severity = vuln.get("severity", "Unknown")

        if severity in counts:
            counts[severity] += 1

    return counts


before = severity_counts(
    load_audit("pip_audit_before.json")
)

after = severity_counts(
    load_audit("pip_audit_after.json")
)

print("=" * 60)
print("PROJECT 9 — DEPENDENCY CVE COMPARISON")
print("=" * 60)

print()

print("UNPINNED BASELINE")
for severity in ["Critical", "High", "Medium", "Low"]:
    print(f"{severity}: {before[severity]}")

print()

print("HARDENED PINNED")
for severity in ["Critical", "High", "Medium", "Low"]:
    print(f"{severity}: {after[severity]}")

print()

before_total = sum(before.values())
after_total = sum(after.values())

print(f"Baseline Total: {before_total}")
print(f"Hardened Total: {after_total}")
print(f"Total Reduction: {before_total - after_total}")