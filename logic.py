import pandas as pd
import os

expense_file = "expenses.csv"
income_file = "income.csv"

if not os.path.exists(expense_file):
    pd.DataFrame(columns=["Date", "Category", "Payment_Mode", "Amount"]).to_csv(expense_file, index=False)

if not os.path.exists(income_file):
    pd.DataFrame(columns=["Month", "Income"]).to_csv(income_file, index=False)


def get_expenses():
    try:
        df = pd.read_csv(expense_file)
        if df.empty:
            return pd.DataFrame(columns=["Date", "Category", "Payment_Mode", "Amount"])
        return df
    except:
        return pd.DataFrame(columns=["Date", "Category", "Payment_Mode", "Amount"])


def get_income():
    try:
        df = pd.read_csv(income_file)
        if df.empty:
            return pd.DataFrame(columns=["Month", "Income"])
        return df
    except:
        return pd.DataFrame(columns=["Month", "Income"])


def add_expense(data):
    df = get_expenses()
    data["Date"] = str(data["Date"])
    data["Amount"] = float(data["Amount"])
    df = pd.concat([df, pd.DataFrame([data])], ignore_index=True)
    df.to_csv(expense_file, index=False)


def add_income(month, income):
    df = get_income()
    month = str(month)
    income = float(income)
    df = pd.concat([df, pd.DataFrame([{"Month": month, "Income": income}])], ignore_index=True)
    df.to_csv(income_file, index=False)


def delete_expense_by_index(index):
    df = get_expenses()
    if 0 <= index < len(df):
        df = df.drop(index=index).reset_index(drop=True)
        df.to_csv(expense_file, index=False)


def delete_income_by_index(index):
    df = get_income()
    if 0 <= index < len(df):
        df = df.drop(index=index).reset_index(drop=True)
        df.to_csv(income_file, index=False)


def calculate_savings():
    exp = get_expenses()
    inc = get_income()

    if exp.empty or inc.empty:
        return {}

    exp["Date"] = pd.to_datetime(exp["Date"], errors="coerce")
    exp = exp.dropna(subset=["Date"])
    exp["Month"] = exp["Date"].dt.to_period("M")
    exp["Amount"] = pd.to_numeric(exp["Amount"], errors="coerce")
    monthly_exp = exp.groupby("Month")["Amount"].sum()

    inc["Month"] = inc["Month"].astype(str)
    inc["Income"] = pd.to_numeric(inc["Income"], errors="coerce")

    savings = {}
    for m in monthly_exp.index:
        month_str = str(m)
        income_row = inc[inc["Month"] == month_str]
        if not income_row.empty:
            income_val = income_row["Income"].values[0]
            savings[month_str] = round(income_val - monthly_exp[m], 2)

    return savings