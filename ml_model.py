import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

def prepare_and_train(data, target):

    # ✅ Separate target FIRST
    y = data[target]
    X = data.drop(columns=[target])

    # ✅ Handle missing values
    for col in X.columns:
        if pd.api.types.is_numeric_dtype(X[col]):
            X[col] = X[col].fillna(X[col].median())
        else:
            X[col] = X[col].fillna(X[col].mode()[0])

    # Handle target missing values (if any)
    if not pd.api.types.is_numeric_dtype(y):
        y = y.fillna(y.mode()[0])
    else:
        y = y.fillna(y.median())

    # ✅ Encode ONLY features (not target)
    X = pd.get_dummies(X)

    # (Optional) Encode target if it's categorical
    if not pd.api.types.is_numeric_dtype(y):
        y = pd.factorize(y)[0]

    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

    # Train
    model = RandomForestClassifier()
    model.fit(X_train, y_train)

    # Evaluate
    preds = model.predict(X_test)
    accuracy = accuracy_score(y_test, preds)

    return accuracy