from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression


def train_static_logistic_regression(X_train, y_train) -> LogisticRegression:
    model = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
    return model.fit(X_train, y_train)


def train_static_random_forest(X_train, y_train) -> RandomForestClassifier:
    model = RandomForestClassifier(n_estimators=100, class_weight="balanced", random_state=42)
    return model.fit(X_train, y_train)


def build_static_graph_models() -> dict[str, object]:
    return {
        "static_logistic_regression": train_static_logistic_regression,
        "static_random_forest": train_static_random_forest,
    }
