"""
02_funnel_analysis.py
----------------------
Loads ecommerce_events.csv and performs the full funnel analysis:
  1. Overall funnel: users reaching each stage, stage-to-stage conversion,
     drop-off rate, and overall conversion vs. the first stage.
  2. Segmented funnel by device, to locate the biggest bottleneck.
  3. Saves funnel_summary.csv, funnel_by_device.csv
  4. Saves two charts: funnel_chart.png, dropoff_by_device.png

Run: python3 02_funnel_analysis.py
Requires: pandas, matplotlib
"""

import pandas as pd
import matplotlib.pyplot as plt

STAGES = ["visit", "product_view", "add_to_cart", "purchase"]

# ---------------------------------------------------------------
# 1. Load data
# ---------------------------------------------------------------
df = pd.read_csv("ecommerce_events.csv", parse_dates=["event_time"])

# Guard against duplicate events per user/stage (keep first occurrence)
df = df.drop_duplicates(subset=["user_id", "stage"])

# ---------------------------------------------------------------
# 2. Overall funnel: distinct users reaching each stage
# ---------------------------------------------------------------
stage_counts = (
    df.groupby("stage")["user_id"]
    .nunique()
    .reindex(STAGES)
    .rename("users")
    .to_frame()
)

first_stage_users = stage_counts.loc[STAGES[0], "users"]

stage_counts["conversion_from_prev_%"] = (
    stage_counts["users"] / stage_counts["users"].shift(1) * 100
)
stage_counts.loc[STAGES[0], "conversion_from_prev_%"] = 100.0

stage_counts["dropoff_from_prev_%"] = 100 - stage_counts["conversion_from_prev_%"]
stage_counts["overall_conversion_%"] = stage_counts["users"] / first_stage_users * 100

stage_counts = stage_counts.round(2)
stage_counts.to_csv("funnel_summary.csv")

print("=" * 60)
print("OVERALL FUNNEL SUMMARY")
print("=" * 60)
print(stage_counts.to_string())

# ---------------------------------------------------------------
# 3. Segmented funnel by device (find the bottleneck)
# ---------------------------------------------------------------
device_stage_counts = (
    df.groupby(["device", "stage"])["user_id"]
    .nunique()
    .unstack("stage")
    .reindex(columns=STAGES)
)

device_conv = device_stage_counts.div(device_stage_counts[STAGES[0]], axis=0) * 100
device_conv = device_conv.round(2)
device_conv.to_csv("funnel_by_device.csv")

print("\n" + "=" * 60)
print("OVERALL CONVERSION %% BY DEVICE (relative to visit)")
print("=" * 60)
print(device_conv.to_string())

# Stage-to-stage conversion by device (this is what reveals WHERE the
# bottleneck is, not just that one device underperforms overall)
print("\n" + "=" * 60)
print("STAGE-TO-STAGE CONVERSION %% BY DEVICE")
print("=" * 60)
for i in range(1, len(STAGES)):
    prev, cur = STAGES[i - 1], STAGES[i]
    step_conv = (device_stage_counts[cur] / device_stage_counts[prev] * 100).round(2)
    print(f"{prev} -> {cur}:")
    print(step_conv.to_string())
    print()

# ---------------------------------------------------------------
# 4. Charts
# ---------------------------------------------------------------
# Funnel chart (horizontal bar, widest at top)
fig, ax = plt.subplots(figsize=(8, 5))
colors = ["#4C72B0", "#55A868", "#C44E52", "#8172B2"]
ax.barh(STAGES[::-1], stage_counts["users"][::-1], color=colors[::-1])
for i, (stage, users) in enumerate(stage_counts["users"][::-1].items()):
    pct = stage_counts.loc[stage, "overall_conversion_%"]
    ax.text(users, i, f"  {int(users):,} ({pct}%)", va="center", fontsize=10)
ax.set_xlabel("Distinct users")
ax.set_title("E-commerce Conversion Funnel")
plt.tight_layout()
plt.savefig("funnel_chart.png", dpi=150)
plt.close()

# Drop-off by device, stage-to-stage (grouped bar chart)
step_labels = [f"{STAGES[i-1]}\n->{STAGES[i]}" for i in range(1, len(STAGES))]
fig, ax = plt.subplots(figsize=(8, 5))
width = 0.25
x = range(len(step_labels))
for j, device in enumerate(device_stage_counts.index):
    dropoffs = []
    for i in range(1, len(STAGES)):
        prev, cur = STAGES[i - 1], STAGES[i]
        conv = device_stage_counts.loc[device, cur] / device_stage_counts.loc[device, prev] * 100
        dropoffs.append(100 - conv)
    ax.bar([xi + j * width for xi in x], dropoffs, width=width, label=device)
ax.set_xticks([xi + width for xi in x])
ax.set_xticklabels(step_labels)
ax.set_ylabel("Drop-off %")
ax.set_title("Stage-to-Stage Drop-off Rate by Device")
ax.legend(title="Device")
plt.tight_layout()
plt.savefig("dropoff_by_device.png", dpi=150)
plt.close()

print("Saved: funnel_summary.csv, funnel_by_device.csv, funnel_chart.png, dropoff_by_device.png")
