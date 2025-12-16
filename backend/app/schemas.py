from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any, List


class ClientBase(BaseModel):
    description: Optional[str] = None


class ClientCreate(ClientBase):
    pass


class Client(ClientBase):
    client_id: int
    registered: datetime

    class Config:
        from_attributes = True


class DatasetInfoBase(BaseModel):
    dataset: Dict[str, Any]


class DatasetInfoCreate(DatasetInfoBase):
    client_id: int


class DatasetInfo(DatasetInfoBase):
    client_id: int
    dataset_id: int
    time_upload: datetime

    class Config:
        from_attributes = True


class ClassificationMetricsBase(BaseModel):
    f1: float
    roc_auc: float


class ClassificationMetricsCreate(ClassificationMetricsBase):
    experiment: str
    dataset_id: int
    client_id: int


class ClassificationMetrics(ClassificationMetricsBase):
    experiment: str
    dataset_id: int
    client_id: int

    class Config:
        from_attributes = True


class ClusterMetricsBase(BaseModel):
    silhouette: float
    davies_bouldin: float


class ClusterMetricsCreate(ClusterMetricsBase):
    experiment: str
    dataset_id: int
    client_id: int


class ClusterMetrics(ClusterMetricsBase):
    experiment: str
    dataset_id: int
    client_id: int

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    username: str
    role: str  # "admin" or "analyst"


class UserCreate(UserBase):
    password: str


class User(UserBase):
    id: int

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class ClusteringRequest(BaseModel):
    dataset_id: int
    client_id: int
    n_clusters: Optional[int] = None
    experiment_name: str


class ClusteringResponse(BaseModel):
    experiment: str
    metrics: ClusterMetrics
    visualization_data: Dict[str, Any]


class ClassificationRequest(BaseModel):
    dataset_id: int
    client_id: int
    experiment_name: str
    target_column: str


class ClassificationResponse(BaseModel):
    experiment: str
    metrics: ClassificationMetrics
    predictions: List[Dict[str, Any]]

