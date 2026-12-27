from app.database import Base, engine
from app.models import User
from app.ball_model import Ball
from app.prediction_model import Prediction
from app.chat_model import ChatMessage

try:
    Base.metadata.create_all(bind=engine)
    print("All database tables created successfully!")
except Exception as error:
    print("Table creation failed!")
    print(error)