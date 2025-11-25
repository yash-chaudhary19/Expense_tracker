from flask import Flask, render_template, request, send_file
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
CHART_FOLDER = "static/charts"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CHART_FOLDER, exist_ok=True)


def generate_charts(df):
    # Pie Chart: Expense by Category
    plt.figure(figsize=(5, 5))
    df.groupby("Category")["Amount"].sum().plot(kind="pie", autopct='%1.1f%%')
    category_chart = os.path.join(CHART_FOLDER, "category_pie.png")
    plt.savefig(category_chart)
    plt.close()

    # Bar Chart: Expense by Date
    plt.figure(figsize=(6, 4))
    df.groupby("Date")["Amount"].sum().plot(kind="bar")
    date_chart = os.path.join(CHART_FOLDER, "date_bar.png")
    plt.savefig(date_chart)
    plt.close()

    return category_chart, date_chart


@app.route("/", methods=["GET", "POST"])
def index():
    charts = None
    table = None
    excel_file = None

    if request.method == "POST":
        file = request.files["file"]

        if file.filename == "":
            return render_template("index.html", error="Please upload a CSV file.")

        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        df = pd.read_csv(filepath)

        # Clean Data
        df["Amount"] = df["Amount"].astype(float)
        df["Date"] = pd.to_datetime(df["Date"]).dt.date

        # Generate charts
        c1, c2 = generate_charts(df)

        # Save Excel Report
        excel_file = f"{UPLOAD_FOLDER}/expense_report.xlsx"
        df.to_excel(excel_file, index=False)

        table = df.to_html(classes="table table-bordered", index=False)
        charts = [c1, c2]

    return render_template("index.html", charts=charts, table=table, excel=excel_file)


@app.route("/download")
def download():
    filepath = "uploads/expense_report.xlsx"
    return send_file(filepath, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
