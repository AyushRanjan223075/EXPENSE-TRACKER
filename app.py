from flask import Flask, render_template, request, redirect, jsonify
from logic import *
from ml_model import predict_savings

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def dashboard():
    if request.method == "POST":
        if "expense" in request.form:
            add_expense({
                "Date": request.form["date"],
                "Category": request.form["category"],
                "Payment_Mode": request.form["payment"],
                "Amount": float(request.form["amount"])
            })
        elif "income" in request.form:
            add_income(request.form["month"], float(request.form["income"]))
        return redirect("/")

    expenses = get_expenses()
    income_df = get_income()
    savings = calculate_savings()
    prediction = predict_savings(savings)

    total_expense = expenses["Amount"].sum() if not expenses.empty else 0

    # Cumulative total savings across all months
    total_savings = round(sum(savings.values()), 2) if savings else 0

    # Latest month stats
    latest_month = None
    latest_income = 0
    latest_saving = 0
    if savings:
        latest_month = max(savings.keys())
        latest_saving = savings[latest_month]
        inc_row = income_df[income_df["Month"] == latest_month]
        if not inc_row.empty:
            latest_income = inc_row["Income"].values[0]

    # Last 4 months income
    income_records = income_df.tail(4).reset_index().rename(columns={"index":"orig_index"}).to_dict(orient="records") if not income_df.empty else []

    # Category breakdown
    cat_data = {}
    payment_data = {}
    monthly_trend = {}
    if not expenses.empty:
        expenses["Amount"] = expenses["Amount"].astype(float)
        cat_data = expenses.groupby("Category")["Amount"].sum().to_dict()
        payment_data = expenses.groupby("Payment_Mode")["Amount"].sum().to_dict()

        import pandas as pd
        expenses["Date"] = pd.to_datetime(expenses["Date"], errors="coerce")
        expenses["Month"] = expenses["Date"].dt.to_period("M").astype(str)
        monthly_trend = expenses.groupby("Month")["Amount"].sum().to_dict()

    expenses_list = expenses.reset_index().rename(columns={"index":"orig_index"}).to_dict(orient="records") if not expenses.empty else []

    # Latest month expense — use already-built monthly_trend
    latest_month_expense = round(monthly_trend.get(latest_month, 0), 2) if latest_month else 0

    return render_template("dashboard.html",
                           expenses=expenses_list,
                           total=round(total_expense, 2),
                           savings=savings,
                           prediction=prediction,
                           total_savings=total_savings,
                           latest_month=latest_month,
                           latest_income=round(latest_income, 2),
                           latest_saving=round(latest_saving, 2),
                           latest_month_expense=latest_month_expense,
                           income_records=income_records,
                           cat_data=cat_data,
                           payment_data=payment_data,
                           monthly_trend=monthly_trend)


@app.route("/delete_expense/<int:index>", methods=["POST"])
def delete_expense(index):
    delete_expense_by_index(index)
    return redirect("/")


@app.route("/delete_income/<int:index>", methods=["POST"])
def delete_income(index):
    delete_income_by_index(index)
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)