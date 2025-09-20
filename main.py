from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
import shutil
import models, auth
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import status
from database import SessionLocal, engine, get_db
import schemas, crud
from sqlalchemy.orm import Session

models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.post("/token", response_model=schemas.Token)
def login_for_access_token(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)



@app.get("/issues/", response_model=list[schemas.Issue])
def read_issues(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    issues = crud.get_issues(db, skip=skip, limit=limit)
    return issues



@app.post("/issues/", response_model=schemas.Issue)
def create_issue(
    issue: schemas.IssueCreate,
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(auth.get_current_user),
    photo: UploadFile = File(...)
):
    file_path = f"static/images/{photo.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(photo.file, buffer)

    return crud.create_issue(db=db, issue=issue, user_id=current_user.id)




@app.put("/issues/{issue_id}/status", response_model=schemas.Issue)
def update_issue_status(
    issue_id: int, 
    status: str, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_official_user) 
):
    db_issue = crud.update_issue_status(db=db, issue_id=issue_id, status=status)
    if db_issue is None:
        raise HTTPException(status_code=404, detail="Issue not found")
    return db_issue