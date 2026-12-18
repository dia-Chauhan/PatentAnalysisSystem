from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime

from database import Base


# ============================================================
# USER TABLE
# ============================================================

class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    username = Column(
        String(50),
        unique=True,
        index=True,
        nullable=False
    )

    password_hash = Column(
        String(255),
        nullable=False
    )


# ============================================================
# PATENT HISTORY TABLE
# ============================================================

class PatentHistory(Base):

    __tablename__ = "patent_history"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    username = Column(
        String(50),
        index=True,
        nullable=False
    )

    query = Column(
        Text,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )