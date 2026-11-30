# Titanic Dataset – Data Cleaning

Cleaning of the Titanic passenger dataset (891 rows, 12 columns) using **Python (pandas)**.

## Repository structure
```
├── clean_titanic.py                 # full cleaning script (reproducible)
├── data/
│   ├── Titanic-Dataset-raw.csv      # original data
│   ├── Titanic-Dataset-cleaned.csv  # cleaned output (891 rows, 19 columns)
│   └── data_quality_report.txt      # before / after log
└── README.md
```
Run: `pip install pandas` then `python clean_titanic.py`

## Issues found

| Check | Finding |
|---|---|
| Missing values | `Age` 177 (19.9%), `Cabin` 687 (77.1%), `Embarked` 2 |
| Duplicate records | 0 full-row duplicates, 0 duplicate `PassengerId`, 0 duplicate `Name`. (210 repeated `Ticket` values are valid – families/groups share tickets) |
| Incorrect data types | `Survived` and `Pclass` are numeric but are categories; `Sex`, `Embarked` stored as plain text; `Age` float is correct (infants have fractional ages e.g. 0.42) |
| Inconsistent values | Trailing spaces in `Name` (PassengerId 16, 858); inconsistent titles in `Name` (Mlle, Mme, Ms, Lady, Countess, Jonkheer...); 15 rows with `Fare = 0`; `Cabin` holds multiple cabins in one cell (e.g. `C23 C25 C27`) |

## Cleaning steps (in order)

1. **Audit** – counted nulls, duplicates, dtypes, value counts for every categorical column.
2. **Trim whitespace** – stripped leading/trailing/double spaces in text columns; made `Sex` lowercase and `Embarked` uppercase.
3. **Standardise titles** – extracted `Title` from `Name`; merged `Mlle`/`Ms` → `Miss`, `Mme` → `Mrs`; grouped rare titles (Dr, Rev, Col, Major, Capt, Sir, Lady, Don, Countess, Jonkheer) into `Rare`.
4. **Embarked (2 missing)** – filled with the mode `S` (Southampton).
5. **Age (177 missing)** – filled with the **median Age of the same Pclass + Sex + Title group** (more accurate than one global mean). Added `Age_Imputed` flag so imputed rows are traceable.
6. **Cabin (687 missing)** – too sparse to impute, so not guessed. Filled with `Unknown`; created `Has_Cabin` and `Deck` (first letter of cabin) as usable features.
7. **Fare = 0 (15 rows)** – kept (crew / free passage, not errors); added `Fare_Zero` flag. Fare rounded to 2 decimals. High fares (up to 512.33, first class) are genuine, not removed.
8. **Duplicates** – checked; nothing to remove, so row count stays 891.
9. **Data types** – `Survived`, `SibSp`, `Parch` → small ints; `Pclass` → ordered category (1<2<3); `Sex`, `Embarked`, `Title`, `Deck` → category; `Name`, `Ticket`, `Cabin` → string.
10. **New helper columns** – `FamilySize` (= SibSp + Parch + 1), `Embarked_Port` (S/C/Q → full port name).
11. **Validation** – asserts that `PassengerId` is unique, no nulls remain (except the `Cabin` placeholder), `Survived` ∈ {0,1}, Age in 0–100, Fare ≥ 0.

## Before vs after

| | Before | After |
|---|---|---|
| Rows | 891 | 891 |
| Columns | 12 | 19 |
| Missing values | 866 | 0 |
| Duplicates | 0 | 0 |
