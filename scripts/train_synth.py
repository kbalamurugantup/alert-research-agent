import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from joblib import dump
from pathlib import Path

np.random.seed(42)
N = 8000
amount = np.random.gamma(shape=2., scale=60., size=N)
is_new_device = np.random.binomial(1, 0.2, size=N)
velocity_5m = np.random.poisson(1.2, size=N)
mcc_risk = np.random.binomial(1, 0.1, size=N)
logit = 0.015*amount + 0.9*is_new_device + 0.35*velocity_5m + 1.2*mcc_risk - 2.0
p = 1/(1+np.exp(-logit))
y = (np.random.rand(N) < p).astype(int)

X = pd.DataFrame({
    "amount": amount,
    "is_new_device": is_new_device,
    "velocity_5m": velocity_5m,
    "mcc_risk": mcc_risk
})
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
pipe = Pipeline([("scaler", StandardScaler(with_mean=False)),
                 ("clf", LogisticRegression(max_iter=300))]).fit(Xtr, ytr)

Path("services/core").mkdir(parents=True, exist_ok=True)
dump(pipe, "services/core/model.joblib")
print("Saved model to services/core/model.joblib")
