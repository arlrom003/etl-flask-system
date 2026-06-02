from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import pandas as pd
import os
from werkzeug.utils import secure_filename
from sqlalchemy import create_engine

app = Flask(__name__)
app.secret_key = "etl_secret_key"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# =========================
# MYSQL CONFIGURATION
# =========================
engine = create_engine("mysql+pymysql://root:@localhost/etl_db")

# =========================
# SERVER-SIDE DATA STORAGE
# (FIX: avoids session cookie limit)
# =========================

df_storage = None


def get_df():
    global df_storage
    return df_storage


def save_df(df):
    global df_storage
    df_storage = df

# =========================
# HOME PAGE
# =========================


@app.route("/")
def index():
    return render_template("index.html")

# =========================
# UPLOAD FILE
# =========================


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["file"]

    if file.filename == "":
        return "No file selected"

    filename = secure_filename(file.filename)
    path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(path)

    # Detect file type
    if filename.endswith(".csv"):
        df = pd.read_csv(path)
    elif filename.endswith(".xlsx"):
        df = pd.read_excel(path)
    elif filename.endswith(".json"):
        df = pd.read_json(path)
    else:
        return "Unsupported file format"

    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# DASHBOARD
# =========================


@app.route("/dashboard")
def dashboard():
    df = get_df()

    if df is None:
        return redirect(url_for("index"))

    return render_template(
        "dashboard.html",
        columns=df.columns,
        rows=df.to_dict(orient="records"),
        shape=df.shape,
        dtypes=df.dtypes.astype(str).to_dict(),
        missing=df.isnull().sum().to_dict(),
        duplicates=df.duplicated().sum()
    )

# =========================
# REMOVE DUPLICATES
# =========================


@app.route("/remove_duplicates", methods=["POST"])
def remove_duplicates():
    df = get_df()
    df.drop_duplicates(inplace=True)
    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# DROP NULLS
# =========================


@app.route("/drop_nulls", methods=["POST"])
def drop_nulls():
    df = get_df()
    df.dropna(inplace=True)
    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# FILL NULLS
# =========================


@app.route("/fill_nulls", methods=["POST"])
def fill_nulls():
    df = get_df()
    df.fillna(df.mean(numeric_only=True), inplace=True)
    df.fillna("Unknown", inplace=True)
    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# DELETE ROWS
# =========================


@app.route("/delete_rows", methods=["POST"])
def delete_rows():
    df = get_df()
    rows = request.form.getlist("rows")  # list of indexes

    df.drop(index=[int(i) for i in rows], inplace=True, errors="ignore")
    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# DELETE COLUMNS
# =========================


@app.route("/delete_columns", methods=["POST"])
def delete_columns():
    df = get_df()
    cols = request.form.getlist("columns")

    df.drop(columns=cols, inplace=True, errors="ignore")
    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# REPLACE VALUES
# =========================


@app.route("/replace", methods=["POST"])
def replace():
    df = get_df()

    old = request.form["old"]
    new = request.form["new"]

    df.replace(old, new, inplace=True)
    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# SORT
# =========================


@app.route("/sort", methods=["POST"])
def sort():
    df = get_df()

    column = request.form["column"]
    order = request.form["order"]

    df.sort_values(column, ascending=(order == "asc"), inplace=True)
    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# FILTER
# =========================


@app.route("/filter", methods=["POST"])
def filter_data():
    df = get_df()

    column = request.form["column"]
    operator = request.form["operator"]
    value = request.form["value"]

    try:
        if operator == ">":
            df = df[df[column] > float(value)]
        elif operator == "<":
            df = df[df[column] < float(value)]
        elif operator == "=":
            df = df[df[column] == value]
    except:
        pass

    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# TEXT FORMATTING
# =========================


@app.route("/format", methods=["POST"])
def format_text():
    df = get_df()

    column = request.form["column"]
    action = request.form["action"]

    if action == "upper":
        df[column] = df[column].astype(str).str.upper()
    elif action == "lower":
        df[column] = df[column].astype(str).str.lower()
    elif action == "strip":
        df[column] = df[column].astype(str).str.strip()

    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# TYPE CONVERSION
# =========================


@app.route("/convert", methods=["POST"])
def convert():
    df = get_df()

    column = request.form["column"]
    dtype = request.form["dtype"]

    try:
        if dtype == "int":
            df[column] = df[column].astype(int)
        elif dtype == "float":
            df[column] = df[column].astype(float)
        elif dtype == "str":
            df[column] = df[column].astype(str)
    except:
        pass

    save_df(df)
    return redirect(url_for("dashboard"))

# =========================
# LOAD TO MYSQL
# =========================


@app.route("/load", methods=["POST"])
def load():
    df = get_df()

    df.to_sql("cleaned_data", engine, if_exists="replace", index=False)

    return "Data successfully loaded to MySQL!"

# =========================
# API (optional for JS table updates)
# =========================


@app.route("/api/data")
def api_data():
    df = get_df()
    return jsonify(df.to_dict(orient="records"))


# =========================
if __name__ == "__main__":
    app.run(debug=True)
