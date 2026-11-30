"""Titanic dataset cleaning script.

Run:  python clean_titanic.py
Reads  data/Titanic-Dataset-raw.csv
Writes data/Titanic-Dataset-cleaned.csv and data/data_quality_report.txt
"""
import pandas as pd

RAW = "data/Titanic-Dataset-raw.csv"
CLEAN = "data/Titanic-Dataset-cleaned.csv"
REPORT = "data/data_quality_report.txt"

df = pd.read_csv(RAW)
log = []


def note(msg):
    log.append(msg)
    print(msg)


# ---------------------------------------------------------------- 1. AUDIT
note("=== BEFORE CLEANING ===")
note(f"Shape: {df.shape}")
note("Missing values:\n" + df.isna().sum()[lambda s: s > 0].to_string())
note(f"Fully duplicated rows: {df.duplicated().sum()}")
note(f"Duplicate PassengerId: {df.PassengerId.duplicated().sum()}")
note(f"Duplicate Name: {df.Name.duplicated().sum()}")
note(f"Duplicate Ticket (legit - families/groups share tickets): {df.Ticket.duplicated().sum()}")
note("Dtypes:\n" + df.dtypes.astype(str).to_string())

# ------------------------------------------------- 2. TEXT / WHITESPACE
text_cols = ["Name", "Sex", "Ticket", "Cabin", "Embarked"]
before = df[text_cols].copy()
for c in text_cols:
    df[c] = df[c].astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
changed = (before.astype("string").fillna("") != df[text_cols].fillna("")).sum().sum()
note(f"\nWhitespace fixed in {changed} cell(s) (Name rows 16 and 858 had trailing spaces)")

# Sex / Embarked: consistent case
df["Sex"] = df["Sex"].str.lower()
df["Embarked"] = df["Embarked"].str.upper()

# -------------------------------------------------- 3. TITLE (feature)
df["Title"] = df["Name"].str.extract(r",\s*([^\.]+)\.")[0].str.strip()
title_map = {"Mlle": "Miss", "Ms": "Miss", "Mme": "Mrs",
             "Lady": "Rare", "the Countess": "Rare", "Sir": "Rare", "Don": "Rare",
             "Jonkheer": "Rare", "Dr": "Rare", "Rev": "Rare",
             "Col": "Rare", "Major": "Rare", "Capt": "Rare"}
df["Title"] = df["Title"].replace(title_map)
note("Titles standardised (Mlle/Ms->Miss, Mme->Mrs, rare titles grouped as 'Rare')")

# ------------------------------------------------ 4. MISSING VALUES
# Embarked: 2 missing -> mode
mode_port = df["Embarked"].mode()[0]
df["Embarked"] = df["Embarked"].fillna(mode_port)
note(f"Embarked: 2 missing filled with mode '{mode_port}'")

# Age: 177 missing -> median by Pclass + Sex + Title; keep a flag
df["Age_Imputed"] = df["Age"].isna()
grp = df.groupby(["Pclass", "Sex", "Title"])["Age"].transform("median")
grp2 = df.groupby(["Pclass", "Sex"])["Age"].transform("median")
df["Age"] = df["Age"].fillna(grp).fillna(grp2).fillna(df["Age"].median())
df.loc[df["Age_Imputed"], "Age"] = df.loc[df["Age_Imputed"], "Age"].round()
note(f"Age: {df.Age_Imputed.sum()} missing filled with group median (Pclass, Sex, Title); flagged in Age_Imputed")

# Cabin: 687 missing (77%) -> do NOT invent values
df["Has_Cabin"] = df["Cabin"].notna()
df["Deck"] = df["Cabin"].str[0].fillna("Unknown")
df["Cabin"] = df["Cabin"].fillna("Unknown")
note("Cabin: 687 missing kept as 'Unknown' (too sparse to impute); Deck + Has_Cabin derived")

# ------------------------------------------ 5. INCONSISTENT / ODD VALUES
df["Fare_Zero"] = df["Fare"].eq(0)
note(f"Fare: {df.Fare_Zero.sum()} rows with 0 fare kept (crew / free passage), flagged in Fare_Zero")
df["Embarked_Port"] = df["Embarked"].map({"S": "Southampton", "C": "Cherbourg", "Q": "Queenstown"})
df["Fare"] = df["Fare"].round(2)
df["FamilySize"] = df["SibSp"] + df["Parch"] + 1

# ---------------------------------------------------- 6. DATA TYPES
df = df.astype({
    "PassengerId": "int32",
    "Survived": "int8",
    "SibSp": "int8",
    "Parch": "int8",
    "FamilySize": "int8",
    "Name": "string", "Ticket": "string", "Cabin": "string",
    "Sex": "category", "Embarked": "category", "Embarked_Port": "category",
    "Title": "category", "Deck": "category",
})
df["Pclass"] = pd.Categorical(df["Pclass"], categories=[1, 2, 3], ordered=True)
for c in ["Age_Imputed", "Has_Cabin", "Fare_Zero"]:
    df[c] = df[c].astype(bool)
note("Dtypes fixed: Survived int8, Pclass ordered category, Sex/Embarked/Title/Deck category, text cols string")

# ---------------------------------------------------- 7. VALIDATION
assert df["PassengerId"].is_unique
assert df.drop(columns=["Cabin"]).isna().sum().sum() == 0
assert df["Survived"].isin([0, 1]).all()
assert df["Age"].between(0, 100).all()
assert (df["Fare"] >= 0).all()

cols = ["PassengerId", "Survived", "Pclass", "Name", "Title", "Sex", "Age", "Age_Imputed",
        "SibSp", "Parch", "FamilySize", "Ticket", "Fare", "Fare_Zero",
        "Cabin", "Has_Cabin", "Deck", "Embarked", "Embarked_Port"]
df = df[cols]
df.to_csv(CLEAN, index=False)

note("\n=== AFTER CLEANING ===")
note(f"Shape: {df.shape}")
note("Missing values (excluding Cabin placeholder): " + str(int(df.drop(columns=['Cabin']).isna().sum().sum())))
note("Dtypes:\n" + df.dtypes.astype(str).to_string())

with open(REPORT, "w") as f:
    f.write("\n".join(log))
