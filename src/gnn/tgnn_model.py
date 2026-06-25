from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression


def train_tgnn_logistic_regression(X_train, y_train) -> LogisticRegression:
    model = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
    return model.fit(X_train, y_train)


def train_tgnn_random_forest(X_train, y_train) -> RandomForestClassifier:
    model = RandomForestClassifier(n_estimators=120, class_weight="balanced", random_state=42)
    return model.fit(X_train, y_train)


def build_tgnn_models() -> dict[str, object]:
    return {
        "tgnn_memory_logistic_regression": train_tgnn_logistic_regression,
        "tgnn_memory_random_forest": train_tgnn_random_forest,
    }
