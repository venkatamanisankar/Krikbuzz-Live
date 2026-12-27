
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    UniqueConstraint
)
from sqlalchemy.sql import func

from app.database import Base


class Ball(Base):
    __tablename__ = "balls"

    id = Column(Integer, primary_key=True, index=True)

    match_id = Column(
        String(50),
        default="demo",
        nullable=False,
        index=True
    )

    # Identifies each repeated demo match
    match_cycle = Column(
        Integer,
        default=1,
        nullable=False,
        index=True
    )

    seq = Column(Integer, nullable=False)
    innings = Column(Integer, default=1, nullable=False)
    over_number = Column(Integer, nullable=False)
    ball_number = Column(Integer, nullable=False)

    batsman_runs = Column(Integer, default=0)
    extras = Column(Integer, default=0)
    total_runs = Column(Integer, default=0)

    is_legal = Column(Boolean, default=True)
    is_wicket = Column(Boolean, default=False)
    wicket_type = Column(String(50), nullable=True)

    # AI-generated commentary for this delivery
    commentary = Column(String(500), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "match_id",
            "seq",
            name="unique_match_sequence"
        ),
    )
