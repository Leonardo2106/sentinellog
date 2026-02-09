from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import Annotated
import models
from database import SessionLocal
from sqlalchemy.orm import Session

app = FastAPI()

@app.get('/health/')
def get_health():
    return {"healthy": True}

class LogBase(BaseModel):
    event_id:str
    timestamp:str
    event_type:str
    source:str
    target_url:str
    method:str
    target_host:str
    target_ip:str
    status_code:int
    elapsed_ms:int
    response_bytes:int
    message:str

class LogErrorBase(BaseModel):
    event_id:str
    timestamp:str
    event_type:str
    source:str
    target_url:str
    method:str
    error:str

def get_db():
    db = SessionLocal()
    
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@app.get('/logs/{log_id}')
async def get_log(log_id:int, db:db_dependency):
    result = db.query(models.Logs).filter(models.Logs.id == log_id).first()
    if not result:
        raise HTTPException(status_code=404, detail='Log is not found.')
    return result

@app.post('/logs/')
async def post_log(log:LogBase, db:db_dependency):
    db_log = models.Logs(
        event_id=log.event_id,
        timestamp=log.timestamp,
        event_type=log.event_type,
        source=log.source,
        target_url=log.target_url,
        method=log.method,
        target_host=log.target_host,
        target_ip=log.target_ip,
        status_code=log.status_code,
        elapsed_ms=log.elapsed_ms,
        response_bytes=log.response_bytes,
        message=log.message
    )

    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return {"id": db_log.id, "ok": True}

@app.post('/logs/error/')
async def post_logs_error(log:LogErrorBase, db:db_dependency):
    db_log = models.LogsError(
        event_id=log.event_id,
        timestamp=log.timestamp,
        event_type=log.event_type,
        source=log.source,
        target_url=log.target_url,
        method=log.method,
        error=log.error
    )

    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return {"id": db_log.id, "ok": True}