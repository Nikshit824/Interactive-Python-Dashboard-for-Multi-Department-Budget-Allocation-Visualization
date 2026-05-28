"""
data_loader.py — Data Ingestion & Processing Layer
===================================================
Handles reading, merging, and cleaning of multi-department CSV files.
Includes a fallback mock data generator if no CSVs are found.
"""

import os
import glob
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


# ---------------------------------------------------------------------------
# Path to the data/ directory (relative to this script)
# ---------------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


# ---------------------------------------------------------------------------
# Mock Data Generator — produces realistic budget data when CSVs are absent
# ---------------------------------------------------------------------------
def generate_mock_data() -> pd.DataFrame:
    """
    Create a realistic mock DataFrame simulating multi-department budget data
    across 12 months, 5 departments, and multiple projects per department.
    """
    np.random.seed(42)

    departments = {
        "Marketing":   ["Digital Marketing Campaign", "SEO & SEM Optimization",
                        "Content & Social Media", "Brand Repositioning",
                        "Influencer Partnership"],
        "Engineering": ["Cloud Infrastructure (AWS/Azure)", "API & Microservices",
                        "DevOps & CI/CD Pipeline", "Mobile App (Android/iOS)",
                        "Cybersecurity & Compliance"],
        "Sales":       ["CRM Implementation (Zoho/Salesforce)", "Lead Generation & Nurturing",
                        "Sales Training & Enablement", "Trade Shows & Exhibitions",
                        "Channel Partner Program"],
        "HR":          ["Talent Acquisition Drive", "Employee Wellness (POSH/EAP)",
                        "HRMS & Onboarding System", "DEI Programme",
                        "Performance & Appraisal Cycle"],
        "Finance":     ["ERP Upgrade (SAP/Tally)", "Statutory Audit Automation",
                        "GST & Tax Compliance", "MIS & Financial Reporting",
                        "Risk Assessment & SEBI Compliance"],
    }

    # Budget ranges per department in INR (min_alloc, max_alloc)
    budget_ranges = {
        "Marketing":   (8_00_000, 20_00_000),
        "Engineering": (18_00_000, 45_00_000),
        "Sales":       (9_00_000, 27_00_000),
        "HR":          (6_00_000, 16_00_000),
        "Finance":     (7_00_000, 21_00_000),
    }

    rows = []
    start_date = datetime(2025, 1, 1)

    for dept, projects in departments.items():
        lo, hi = budget_ranges[dept]
        for month in range(12):
            # Pick 2-3 projects per month
            selected = np.random.choice(projects, size=np.random.randint(2, 4), replace=False)
            for proj in selected:
                alloc = int(np.random.randint(lo, hi))
                # Spend between 70-98% of allocation
                spent = int(alloc * np.random.uniform(0.70, 0.98))
                date = start_date + timedelta(days=30 * month + np.random.randint(0, 28))
                rows.append({
                    "Department":      dept,
                    "Project":         proj,
                    "Allocated_Budget": alloc,
                    "Spent_Budget":    spent,
                    "Date":            date.strftime("%Y-%m-%d"),
                })

    df = pd.DataFrame(rows)
    return df


# ---------------------------------------------------------------------------
# CSV Reader — reads and concatenates all CSV files from data/
# ---------------------------------------------------------------------------
def load_csv_data() -> pd.DataFrame:
    """
    Scan the data/ directory for CSV files, read each one, and concatenate
    them into a single DataFrame. Standardises column names and types.
    """
    csv_files = glob.glob(os.path.join(DATA_DIR, "*.csv"))

    if not csv_files:
        return pd.DataFrame()  # empty → triggers fallback

    frames = []
    for fp in csv_files:
        try:
            df = pd.read_csv(fp)
            frames.append(df)
        except Exception as e:
            print(f"[WARN] Skipping {fp}: {e}")

    if not frames:
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)
    return combined


# ---------------------------------------------------------------------------
# Data Pipeline — the single entry point for the rest of the app
# ---------------------------------------------------------------------------
def get_data() -> pd.DataFrame:
    """
    Main entry point.  Attempts to load CSVs; falls back to mock data.
    Returns a clean, enriched DataFrame ready for visualisation.
    """
    df = load_csv_data()

    if df.empty:
        print("[INFO] No CSV files found in data/ -- generating mock data.")
        df = generate_mock_data()

    # --- Standardise column names (strip whitespace, title-case) ----------
    df.columns = df.columns.str.strip()

    # Ensure expected columns exist
    required = {"Department", "Project", "Allocated_Budget", "Spent_Budget", "Date"}
    if not required.issubset(set(df.columns)):
        raise ValueError(
            f"CSV data must contain columns: {required}. Found: {set(df.columns)}"
        )

    # --- Handle missing values --------------------------------------------
    df["Allocated_Budget"] = pd.to_numeric(df["Allocated_Budget"], errors="coerce").fillna(0)
    df["Spent_Budget"]     = pd.to_numeric(df["Spent_Budget"], errors="coerce").fillna(0)
    df["Department"]       = df["Department"].fillna("Unknown")
    df["Project"]          = df["Project"].fillna("Unnamed Project")
    df["Date"]             = pd.to_datetime(df["Date"], errors="coerce")
    df.dropna(subset=["Date"], inplace=True)

    # --- Derived columns ---------------------------------------------------
    df["Remaining_Budget"] = df["Allocated_Budget"] - df["Spent_Budget"]
    df["Year_Month"]       = df["Date"].dt.to_period("M").astype(str)
    df["Month_Name"]       = df["Date"].dt.strftime("%b %Y")

    # Sort by date
    df.sort_values("Date", inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


# ---------------------------------------------------------------------------
# Aggregation helpers used by callbacks
# ---------------------------------------------------------------------------
def aggregate_by_department(df: pd.DataFrame) -> pd.DataFrame:
    """Sum budgets per department."""
    return (
        df.groupby("Department", as_index=False)
        .agg(
            Allocated_Budget=("Allocated_Budget", "sum"),
            Spent_Budget=("Spent_Budget", "sum"),
            Remaining_Budget=("Remaining_Budget", "sum"),
        )
    )


def aggregate_monthly(df: pd.DataFrame) -> pd.DataFrame:
    """Sum spent budget per month for trend lines."""
    monthly = (
        df.groupby("Year_Month", as_index=False)
        .agg(
            Spent_Budget=("Spent_Budget", "sum"),
            Allocated_Budget=("Allocated_Budget", "sum"),
        )
    )
    monthly.sort_values("Year_Month", inplace=True)
    monthly["Cumulative_Spent"] = monthly["Spent_Budget"].cumsum()
    monthly["Cumulative_Allocated"] = monthly["Allocated_Budget"].cumsum()
    return monthly


# ---------------------------------------------------------------------------
# Indian Number Formatting (Lakhs / Crores)
# ---------------------------------------------------------------------------
def format_inr(amount: float, prefix: str = "") -> str:
    """
    Format a number in the Indian numbering system.
    Examples:
        format_inr(1234567)      -> '12,34,567'
        format_inr(1234567, '₹') -> '₹12,34,567'
    """
    amount = int(round(amount))
    is_negative = amount < 0
    amount = abs(amount)

    s = str(amount)
    if len(s) <= 3:
        result = s
    else:
        # Last 3 digits
        result = s[-3:]
        s = s[:-3]
        # Then groups of 2
        while s:
            result = s[-2:] + "," + result
            s = s[:-2]

    if is_negative:
        result = "-" + result
    return prefix + result


def format_inr_short(amount: float) -> str:
    """
    Format large INR amounts in short form: L (Lakhs) or Cr (Crores).
    Examples:
        format_inr_short(1500000) -> '15.0L'
        format_inr_short(25000000) -> '2.5Cr'
    """
    amount = abs(amount)
    if amount >= 1_00_00_000:
        return f"{amount / 1_00_00_000:.1f}Cr"
    elif amount >= 1_00_000:
        return f"{amount / 1_00_000:.1f}L"
    elif amount >= 1_000:
        return f"{amount / 1_000:.1f}K"
    else:
        return str(int(amount))

