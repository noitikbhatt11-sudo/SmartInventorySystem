import pandas as pd
from sklearn.linear_model import LinearRegression
import mysql.connector

def train_model():

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="NOITIK_@_9304",   # change this
        database="inventory_db"
    )

    df = pd.read_sql("SELECT month, sales FROM sales_data", conn)

    if df.empty:
        return None

    X = df[['month']]
    y = df['sales']

    model = LinearRegression()
    model.fit(X, y)

    return model
