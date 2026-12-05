from sqlalchemy import Column, Integer, String
from app.database import Base


class IssueCategory(Base):
    __tablename__ = "issue_categories"

    category_id = Column(Integer, primary_key=True, index=True)
    category_name = Column(String(100), unique=True, nullable=False)
    description = Column(String(300), nullable=True)
    recommended_service = Column(String(150), nullable=False)

    def __repr__(self):
        return f"<IssueCategory(name='{self.category_name}')>"