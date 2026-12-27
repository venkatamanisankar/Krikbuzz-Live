
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.sql import func

from app.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    match_id = Column(
        String(50),
        default="demo",
        nullable=False
    )

    match_cycle = Column(
        Integer,
        default=1,
        nullable=False,
        index=True
    )

    innings = Column(Integer, default=1, nullable=False)
    over_number = Column(Integer, nullable=False)
    bucket = Column(String(10), nullable=False)

    points = Column(Integer, default=0, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "match_id",
            "match_cycle",
            "innings",
            "over_number",
            name="one_prediction_per_user_per_over"
        ),
    )
