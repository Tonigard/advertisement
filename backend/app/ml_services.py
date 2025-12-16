import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, davies_bouldin_score
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import f1_score, roc_auc_score, classification_report
from sklearn.preprocessing import LabelEncoder
import json
from typing import Dict, Any, Tuple, List
import base64
import io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns


def perform_clustering(
    data: pd.DataFrame,
    n_clusters: int = None,
    method: str = "kmeans"
) -> Tuple[np.ndarray, Dict[str, float], Dict[str, Any]]:
    """
    Выполняет кластеризацию данных
    
    Args:
        data: DataFrame с данными
        n_clusters: Количество кластеров (если None, определяется автоматически)
        method: Метод кластеризации ("kmeans" или "dbscan")
    
    Returns:
        labels: Метки кластеров
        metrics: Словарь с метриками
        visualization_data: Данные для визуализации
    """
    # Удаляем нечисловые колонки и колонки с ID
    numeric_cols = data.select_dtypes(include=[np.number]).columns.tolist()
    # Исключаем ID колонки
    numeric_cols = [col for col in numeric_cols if 'id' not in col.lower()]
    
    if len(numeric_cols) == 0:
        raise ValueError("Нет числовых признаков для кластеризации")
    
    X = data[numeric_cols].fillna(0)
    
    # Стандартизация
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Определение количества кластеров
    if n_clusters is None:
        # Используем метод локтя
        inertias = []
        K_range = range(2, min(11, len(X) // 2))
        for k in K_range:
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            kmeans.fit(X_scaled)
            inertias.append(kmeans.inertia_)
        
        # Простой метод определения оптимального k
        if len(inertias) > 1:
            # Находим точку максимального изгиба
            diffs = np.diff(inertias)
            second_diffs = np.diff(diffs)
            if len(second_diffs) > 0:
                n_clusters = np.argmax(second_diffs) + 2
            else:
                n_clusters = 3
        else:
            n_clusters = 3
    
    # Кластеризация
    if method == "kmeans":
        clusterer = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = clusterer.fit_predict(X_scaled)
    else:
        # DBSCAN
        clusterer = DBSCAN(eps=0.5, min_samples=5)
        labels = clusterer.fit_predict(X_scaled)
        n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    
    # Вычисление метрик
    if len(set(labels)) > 1:
        silhouette = silhouette_score(X_scaled, labels)
        davies_bouldin = davies_bouldin_score(X_scaled, labels)
    else:
        silhouette = 0.0
        davies_bouldin = 0.0
    
    metrics = {
        "silhouette": float(silhouette),
        "davies_bouldin": float(davies_bouldin),
        "n_clusters": int(n_clusters)
    }
    
    # Создание визуализации
    visualization_data = create_clustering_visualization(
        X_scaled, labels, numeric_cols, n_clusters
    )
    
    return labels, metrics, visualization_data


def create_clustering_visualization(
    X_scaled: np.ndarray,
    labels: np.ndarray,
    feature_names: List[str],
    n_clusters: int
) -> Dict[str, Any]:
    """
    Создает данные для визуализации кластеризации
    """
    # PCA для 2D визуализации
    from sklearn.decomposition import PCA
    
    if X_scaled.shape[1] > 2:
        pca = PCA(n_components=2)
        X_2d = pca.fit_transform(X_scaled)
    else:
        X_2d = X_scaled
        pca = None
    
    # Создание графика
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    
    # График кластеров
    scatter = axes[0].scatter(
        X_2d[:, 0], X_2d[:, 1],
        c=labels, cmap='viridis', alpha=0.6, s=50
    )
    axes[0].set_title('Кластеризация данных (PCA проекция)')
    axes[0].set_xlabel('Первая главная компонента')
    axes[0].set_ylabel('Вторая главная компонента')
    plt.colorbar(scatter, ax=axes[0])
    
    # Распределение по кластерам
    unique, counts = np.unique(labels, return_counts=True)
    axes[1].bar(unique, counts, color=plt.cm.viridis(unique / max(unique)))
    axes[1].set_title('Распределение объектов по кластерам')
    axes[1].set_xlabel('Номер кластера')
    axes[1].set_ylabel('Количество объектов')
    
    plt.tight_layout()
    
    # Конвертация в base64
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
    img_buffer.seek(0)
    img_base64 = base64.b64encode(img_buffer.read()).decode('utf-8')
    plt.close()
    
    return {
        "image": f"data:image/png;base64,{img_base64}",
        "cluster_distribution": {int(k): int(v) for k, v in zip(unique, counts)},
        "n_clusters": int(n_clusters)
    }


def perform_classification(
    data: pd.DataFrame,
    target_column: str,
    test_size: float = 0.2
) -> Tuple[Dict[str, float], List[Dict[str, Any]], Dict[str, Any]]:
    """
    Выполняет классификацию для сегментации клиентов
    
    Args:
        data: DataFrame с данными
        target_column: Название целевой колонки (интересы)
        test_size: Доля тестовой выборки
    
    Returns:
        metrics: Словарь с метриками (f1, roc_auc)
        predictions: Предсказания для всех объектов
        visualization_data: Данные для визуализации
    """
    if target_column not in data.columns:
        raise ValueError(f"Колонка {target_column} не найдена в данных")
    
    # Подготовка данных
    X = data.drop(columns=[target_column])
    y = data[target_column]
    
    # Удаляем нечисловые колонки из X
    numeric_cols = X.select_dtypes(include=[np.number]).columns.tolist()
    X = X[numeric_cols].fillna(0)
    
    # Кодирование целевой переменной если нужно
    if y.dtype == 'object':
        le = LabelEncoder()
        y_encoded = le.fit_transform(y)
        label_mapping = {i: label for i, label in enumerate(le.classes_)}
    else:
        y_encoded = y
        label_mapping = None
    
    # Разделение на train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=test_size, random_state=42, stratify=y_encoded if len(set(y_encoded)) > 1 else None
    )
    
    # Стандартизация
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Обучение модели (пробуем несколько алгоритмов)
    models_to_try = {
        "RandomForest": RandomForestClassifier(n_estimators=100, random_state=42),
        "GradientBoosting": GradientBoostingClassifier(n_estimators=100, random_state=42)
    }
    
    best_model = None
    best_score = -1
    best_name = None
    
    for name, model in models_to_try.items():
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
        score = f1_score(y_test, y_pred, average='weighted')
        if score > best_score:
            best_score = score
            best_model = model
            best_name = name
    
    # Предсказания на всех данных
    X_all_scaled = scaler.transform(X)
    y_pred_all = best_model.predict(X_all_scaled)
    y_proba_all = best_model.predict_proba(X_all_scaled)
    
    # Метрики
    f1 = f1_score(y_test, best_model.predict(X_test_scaled), average='weighted')
    
    # ROC AUC (только для бинарной классификации или многоклассовой)
    try:
        if len(set(y_encoded)) == 2:
            roc_auc = roc_auc_score(y_test, best_model.predict_proba(X_test_scaled)[:, 1])
        else:
            roc_auc = roc_auc_score(y_test, best_model.predict_proba(X_test_scaled), multi_class='ovr')
    except:
        roc_auc = 0.0
    
    metrics = {
        "f1": float(f1),
        "roc_auc": float(roc_auc),
        "model_type": best_name
    }
    
    # Предсказания
    predictions = []
    for idx, (pred, proba) in enumerate(zip(y_pred_all, y_proba_all)):
        pred_dict = {
            "index": int(idx),
            "predicted_class": int(pred) if label_mapping is None else label_mapping[pred],
            "confidence": float(max(proba))
        }
        if label_mapping:
            pred_dict["class_name"] = label_mapping[pred]
        predictions.append(pred_dict)
    
    # Визуализация
    visualization_data = create_classification_visualization(
        y_test, best_model.predict(X_test_scaled), best_name
    )
    
    return metrics, predictions, visualization_data


def create_classification_visualization(
    y_test: np.ndarray,
    y_pred: np.ndarray,
    model_name: str
) -> Dict[str, Any]:
    """
    Создает данные для визуализации классификации
    """
    from sklearn.metrics import confusion_matrix
    
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[0])
    axes[0].set_title('Матрица ошибок')
    axes[0].set_ylabel('Реальные значения')
    axes[0].set_xlabel('Предсказанные значения')
    
    # Распределение предсказаний
    unique, counts = np.unique(y_pred, return_counts=True)
    axes[1].bar(unique, counts, color='steelblue')
    axes[1].set_title('Распределение предсказанных классов')
    axes[1].set_xlabel('Класс')
    axes[1].set_ylabel('Количество')
    
    plt.tight_layout()
    
    # Конвертация в base64
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
    img_buffer.seek(0)
    img_base64 = base64.b64encode(img_buffer.read()).decode('utf-8')
    plt.close()
    
    return {
        "image": f"data:image/png;base64,{img_base64}",
        "model_name": model_name
    }

