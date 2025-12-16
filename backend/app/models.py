from sqlalchemy import Column, Integer, String, DateTime, JSON, Float, ForeignKey, PrimaryKeyConstraint, ForeignKeyConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False)  # "admin" or "analyst"


class Client(Base):
    __tablename__ = "clients"

    client_id = Column(Integer, primary_key=True, index=True)
    registered = Column(DateTime(timezone=True), server_default=func.now())
    description = Column(String)

    datasets = relationship("DatasetInfo", back_populates="client")


class DatasetInfo(Base):
    __tablename__ = "dataset_info"

    client_id = Column(Integer, ForeignKey("clients.client_id"), primary_key=True)
    dataset_id = Column(Integer, primary_key=True)
    time_upload = Column(DateTime(timezone=True), server_default=func.now())
    dataset = Column(JSON)

    client = relationship("Client", back_populates="datasets")
    classification_metrics = relationship("ClassificationMetrics", back_populates="dataset")
    cluster_metrics = relationship("ClusterMetrics", back_populates="dataset")


class ClassificationMetrics(Base):
    __tablename__ = "classification_metrics"

    experiment = Column(String)
    dataset_id = Column(Integer)
    client_id = Column(Integer)
    f1 = Column(Float)
    roc_auc = Column(Float)

    __table_args__ = (
        PrimaryKeyConstraint('experiment', 'dataset_id', 'client_id'),
        ForeignKeyConstraint(
            ['client_id', 'dataset_id'],
            ['dataset_info.client_id', 'dataset_info.dataset_id']
        ),
    )

    dataset = relationship("DatasetInfo", back_populates="classification_metrics")


class ClusterMetrics(Base):
    __tablename__ = "cluster_metrics"

    experiment = Column(String)
    dataset_id = Column(Integer)
    client_id = Column(Integer)
    silhouette = Column(Float)
    davies_bouldin = Column(Float)

    __table_args__ = (
        PrimaryKeyConstraint('experiment', 'dataset_id', 'client_id'),
        ForeignKeyConstraint(
            ['client_id', 'dataset_id'],
            ['dataset_info.client_id', 'dataset_info.dataset_id']
        ),
    )

    dataset = relationship("DatasetInfo", back_populates="cluster_metrics")

