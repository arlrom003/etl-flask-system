#Create Virtual Environment
python -m venv .venv

# Activate Windows (PowerShell)
.\.venv\Scripts\activate

#Install Dependencies
pip install -r requirements.txt

#Setup MySQL Database
CREATE DATABASE etl_db;
USE etl_db;

CREATE TABLE cleaned_data (
    id INT AUTO_INCREMENT PRIMARY KEY
);

#Configure Database Connection Inside app.py
engine = create_engine("mysql+pymysql://root:@localhost/etl_db")

Change if needed:

username
password
host
database name

#Run the Application
python app.py

#Open in Browser
http://127.0.0.1:5000/

How to Use the System
1.Open the homepage
2.Upload dataset (CSV / Excel / JSON)
3.You will be redirected to dashboard
4.Perform transformations:
    clean data
    sort/filter
    delete rows/columns
    replace values
5.Click Load to MySQL
6.Check phpMyAdmin → cleaned_data table

⚠️ Important Notes
Data is stored in server memory (not session cookies)
Restarting Flask resets uploaded dataset
Large files are supported (depends on RAM)
Make sure MySQL is running before loading data

Project Structure
ETL-DW/
│
├── app.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── dashboard.html
│
├── static/
│   └── style.css
│
├── uploads/