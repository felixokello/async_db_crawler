# Author: Felix Okello
# Email: felixokello78@gmail.com
# GitHub: https://github.com/felixokello

from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import declarative_base

# Define the base class for our models
Base = declarative_base()

class Book(Base):
    """
    SQLAlchemy Model representing a scraped book.
    This demonstrates mapping extracted data to a relational database schema.
    """
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)
    stock_status = Column(String(50), nullable=True)
    rating = Column(String(50), nullable=True)
    url = Column(String(500), unique=True, nullable=False)

    def __repr__(self):
        return f"<Book(title='{self.title}', price={self.price})>"
