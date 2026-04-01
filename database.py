# Author: Felix Okello
# Email: felixokello78@gmail.com
# GitHub: https://github.com/felixokello

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base
import os

# Connects smoothly to a local SQLite database for portfolio demonstration.
# In production, this can be swapped to PostgreSQL with: 'postgresql://user:pass@localhost/dbname'
DB_PATH = os.path.join(os.path.dirname(__file__), 'scraper_data.db')
engine = create_engine(f'sqlite:///{DB_PATH}', echo=False)

# Session factory for inserting records
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """
    Creates all tables in the database if they don't already exist.
    """
    print("Initializing Database...")
    Base.metadata.create_all(bind=engine)
    print("Database tables initialized successfully.")

if __name__ == "__main__":
    init_db()
