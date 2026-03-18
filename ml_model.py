import numpy as np
from sklearn.linear_model import LinearRegression

def predict_savings(savings_dict):
    months = list(range(len(savings_dict)))
    values = list(savings_dict.values())

    if len(values) < 2:
        return "Not enough data"

    X = np.array(months).reshape(-1, 1)
    y = np.array(values)

    model = LinearRegression()
    model.fit(X, y)

    next_month = np.array([[len(months)]])
    prediction = model.predict(next_month)

    return round(prediction[0], 2)