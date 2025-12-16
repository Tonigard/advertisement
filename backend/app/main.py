from fastapi import FastAPI, Depends, HTTPException, status, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from datetime import timedelta

from app import models, schemas, auth
from app.database import get_db, settings
from app.ml_services import perform_clustering, perform_classification
import pandas as pd

app = FastAPI(title="Advertisement Agency Service", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Аутентификация
@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = auth.authenticate_user(db, username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/users/", response_model=schemas.User)
async def create_user(
    user: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_admin)
):
    # Проверка существования пользователя
    db_user = auth.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Создание пользователя
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        hashed_password=hashed_password,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.get("/users/me", response_model=schemas.User)
async def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user


# Клиенты (для аналитиков и админов)
@app.post("/clients/", response_model=schemas.Client)
async def create_client(
    client: schemas.ClientCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_analyst_or_admin)
):
    db_client = models.Client(**client.dict())
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client


@app.get("/clients/", response_model=List[schemas.Client])
async def read_clients(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_analyst_or_admin)
):
    clients = db.query(models.Client).offset(skip).limit(limit).all()
    return clients


@app.get("/clients/{client_id}", response_model=schemas.Client)
async def read_client(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_analyst_or_admin)
):
    db_client = db.query(models.Client).filter(models.Client.client_id == client_id).first()
    if db_client is None:
        raise HTTPException(status_code=404, detail="Client not found")
    return db_client


# Датасеты (для аналитиков и админов)
@app.post("/datasets/", response_model=schemas.DatasetInfo)
async def create_dataset(
    dataset: schemas.DatasetInfoCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_analyst_or_admin)
):
    # Проверка существования клиента
    client = db.query(models.Client).filter(models.Client.client_id == dataset.client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    # Определение следующего dataset_id для клиента
    existing_datasets = db.query(models.DatasetInfo).filter(
        models.DatasetInfo.client_id == dataset.client_id
    ).all()
    next_dataset_id = max([d.dataset_id for d in existing_datasets], default=0) + 1
    
    db_dataset = models.DatasetInfo(
        client_id=dataset.client_id,
        dataset_id=next_dataset_id,
        dataset=dataset.dataset
    )
    db.add(db_dataset)
    db.commit()
    db.refresh(db_dataset)
    return db_dataset


@app.get("/datasets/", response_model=List[schemas.DatasetInfo])
async def read_datasets(
    client_id: int = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_analyst_or_admin)
):
    query = db.query(models.DatasetInfo)
    if client_id:
        query = query.filter(models.DatasetInfo.client_id == client_id)
    datasets = query.offset(skip).limit(limit).all()
    return datasets


@app.get("/datasets/{client_id}/{dataset_id}", response_model=schemas.DatasetInfo)
async def read_dataset(
    client_id: int,
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_analyst_or_admin)
):
    db_dataset = db.query(models.DatasetInfo).filter(
        models.DatasetInfo.client_id == client_id,
        models.DatasetInfo.dataset_id == dataset_id
    ).first()
    if db_dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return db_dataset


# Кластеризация (для админов и аналитиков)
@app.post("/clustering/", response_model=schemas.ClusteringResponse)
async def perform_clustering_endpoint(
    request: schemas.ClusteringRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_analyst_or_admin)
):
    # Получение датасета
    dataset = db.query(models.DatasetInfo).filter(
        models.DatasetInfo.client_id == request.client_id,
        models.DatasetInfo.dataset_id == request.dataset_id
    ).first()
    
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    # Конвертация JSON в DataFrame
    try:
        df = pd.DataFrame(dataset.dataset)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid dataset format: {str(e)}")
    
    # Выполнение кластеризации
    try:
        labels, metrics, visualization_data = perform_clustering(
            df, n_clusters=request.n_clusters
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Clustering failed: {str(e)}")
    
    # Сохранение метрик в БД
    db_metrics = models.ClusterMetrics(
        experiment=request.experiment_name,
        dataset_id=request.dataset_id,
        client_id=request.client_id,
        silhouette=metrics["silhouette"],
        davies_bouldin=metrics["davies_bouldin"]
    )
    db.add(db_metrics)
    db.commit()
    db.refresh(db_metrics)
    
    return schemas.ClusteringResponse(
        experiment=request.experiment_name,
        metrics=schemas.ClusterMetrics(
            experiment=request.experiment_name,
            dataset_id=request.dataset_id,
            client_id=request.client_id,
            silhouette=metrics["silhouette"],
            davies_bouldin=metrics["davies_bouldin"]
        ),
        visualization_data=visualization_data
    )


@app.get("/clustering/metrics/", response_model=List[schemas.ClusterMetrics])
async def get_clustering_metrics(
    client_id: int = None,
    dataset_id: int = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_analyst_or_admin)
):
    query = db.query(models.ClusterMetrics)
    if client_id:
        query = query.filter(models.ClusterMetrics.client_id == client_id)
    if dataset_id:
        query = query.filter(models.ClusterMetrics.dataset_id == dataset_id)
    metrics = query.all()
    return metrics


# Классификация (для админов и аналитиков)
@app.post("/classification/", response_model=schemas.ClassificationResponse)
async def perform_classification_endpoint(
    request: schemas.ClassificationRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_analyst_or_admin)
):
    # Получение датасета
    dataset = db.query(models.DatasetInfo).filter(
        models.DatasetInfo.client_id == request.client_id,
        models.DatasetInfo.dataset_id == request.dataset_id
    ).first()
    
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    # Конвертация JSON в DataFrame
    try:
        df = pd.DataFrame(dataset.dataset)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid dataset format: {str(e)}")
    
    # Выполнение классификации
    try:
        metrics, predictions, visualization_data = perform_classification(
            df, target_column=request.target_column
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classification failed: {str(e)}")
    
    # Сохранение метрик в БД
    db_metrics = models.ClassificationMetrics(
        experiment=request.experiment_name,
        dataset_id=request.dataset_id,
        client_id=request.client_id,
        f1=metrics["f1"],
        roc_auc=metrics["roc_auc"]
    )
    db.add(db_metrics)
    db.commit()
    db.refresh(db_metrics)
    
    return schemas.ClassificationResponse(
        experiment=request.experiment_name,
        metrics=schemas.ClassificationMetrics(
            experiment=request.experiment_name,
            dataset_id=request.dataset_id,
            client_id=request.client_id,
            f1=metrics["f1"],
            roc_auc=metrics["roc_auc"]
        ),
        predictions=predictions
    )


@app.get("/classification/metrics/", response_model=List[schemas.ClassificationMetrics])
async def get_classification_metrics(
    client_id: int = None,
    dataset_id: int = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_analyst_or_admin)
):
    query = db.query(models.ClassificationMetrics)
    if client_id:
        query = query.filter(models.ClassificationMetrics.client_id == client_id)
    if dataset_id:
        query = query.filter(models.ClassificationMetrics.dataset_id == dataset_id)
    metrics = query.all()
    return metrics


@app.get("/")
async def root():
    return {"message": "Advertisement Agency Service API"}

