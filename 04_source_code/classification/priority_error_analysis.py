import pandas as pd

# Load the dataset
DATA_PATH = "01_initial_data/cleaned ticket24-25.csv"

df = pd.read_csv(DATA_PATH)

# Display priority distribution
print("\nPriority Distribution:")
print(df["priority"].value_counts())

# Display category vs priority distribution
print("\nCategory vs Priority:")
print(pd.crosstab(df["category"], df["priority"]))

# Show examples of High priority tickets
print("\nSample High Priority Tickets:")
high_tickets = df[df["priority"].str.strip().str.title() == "High"]

print(
    high_tickets[["category", "subject", "body", "priority"]]
    .head(20)
    .to_string(index=False)
)
# Check priority consistency for similar ticket categories

print("\n\nPriority Distribution Within Each Category (%)")

priority_percentage = pd.crosstab(
    df["category"],
    df["priority"],
    normalize="index"
) * 100

print(priority_percentage.round(2))
# Compare similar ticket descriptions with their assigned priorities

print("\n\nSample Medium Priority Internet Outage Tickets:")

medium_outage = df[
    (df["category"] == "No Internet / Connection Down") &
    (df["priority"].str.strip().str.title() == "Medium")
]

print(
    medium_outage[["subject", "body", "priority"]]
    .head(10)
    .to_string(index=False)
)
# Compare High and Medium outage tickets

print("\n\nHigh Priority Outage Examples:")
high_outage = df[
    (df["category"] == "No Internet / Connection Down") &
    (df["priority"].str.strip().str.title() == "High")
]

print(
    high_outage[["subject", "body", "priority"]]
    .head(10)
    .to_string(index=False)
)

print("\nMedium Priority Outage Examples:")
print(
    medium_outage[["subject", "body", "priority"]]
    .head(10)
    .to_string(index=False)
)
# ============================================================
# CHECK DUPLICATE / SIMILAR TICKET TEXT WITH DIFFERENT PRIORITIES
# ============================================================

print("\n\nChecking duplicate ticket descriptions with conflicting priorities...")

duplicate_check = df.copy()

duplicate_check["normalized_body"] = (
    duplicate_check["body"]
    .fillna("")
    .str.lower()
    .str.strip()
)

# Find identical bodies that have multiple priority labels
priority_conflicts = (
    duplicate_check.groupby("normalized_body")["priority"]
    .nunique()
)

conflicting_bodies = priority_conflicts[priority_conflicts > 1]

print(f"\nIdentical ticket bodies with conflicting priorities: {len(conflicting_bodies)}")

if len(conflicting_bodies) > 0:

    print("\nExamples of conflicting tickets:")

    conflict_rows = duplicate_check[
        duplicate_check["normalized_body"].isin(conflicting_bodies.index)
    ]

    print(
        conflict_rows[["subject", "body", "category", "priority"]]
        .head(15)
        .to_string(index=False)
    )
# Count rows affected by conflicting priority labels

conflict_rows = duplicate_check[
    duplicate_check["normalized_body"].isin(conflicting_bodies.index)
]

print("\nConflicting Priority Data Quality Summary:")
print(f"Conflicting groups: {len(conflicting_bodies)}")
print(f"Rows affected: {len(conflict_rows)}")
print(f"Percentage of dataset affected: {len(conflict_rows) / len(df) * 100:.2f}%")

print("\nPriority labels within conflicting tickets:")
print(conflict_rows["priority"].value_counts())
# ============================================================
# CREATE CLEAN PRIORITY EXPERIMENT DATA
# Exclude identical ticket bodies with conflicting labels
# ============================================================

print("\n\nCreating experimental dataset without priority conflicts...")

clean_priority_df = duplicate_check[
    ~duplicate_check["normalized_body"].isin(conflicting_bodies.index)
].copy()

print(f"Original dataset: {len(df)}")
print(f"Experimental dataset: {len(clean_priority_df)}")
print(f"Removed rows: {len(df) - len(clean_priority_df)}")

print("\nPriority distribution after filtering:")
print(clean_priority_df["priority"].value_counts())