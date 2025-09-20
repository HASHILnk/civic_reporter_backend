from sqlalchemy.orm import Session
import models, schemas, auth


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()



def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(email=user.email, full_name=user.full_name, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user



def get_issues(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Issue).offset(skip).limit(limit).all()


def create_issue(db: Session, issue: schemas.IssueCreate, user_id: int):
    db_issue = models.Issue(**issue.dict(), owner_id=user_id)
    db.add(db_issue)
    db.commit()
    db.refresh(db_issue)
    return db_issue



def update_issue_status(db: Session, issue_id: int, status: str):
    db_issue = db.query(models.Issue).filter(models.Issue.id == issue_id).first()
    if db_issue:
        db_issue.status = status
        db.commit()
        db.refresh(db_issue)
    return db_issue