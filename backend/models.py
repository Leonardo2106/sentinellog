from sqlalchemy import Column, Integer, String
from database import Base

class Logs(Base):
    __tablename__ = 'logs'

    id = Column(Integer, primary_key=True, index=True)
    event_id =  Column(String, index=True)
    timestamp = Column(String, index=True)
    event_type = Column(String, index=True)
    source = Column(String, index=True)
    target_url = Column(String, index=True)
    method = Column(String, index=True)
    target_host = Column(String, index=True)
    target_ip = Column(String, index=True)
    status_code = Column(Integer, index=True)
    elapsed_ms = Column(Integer, index=True)
    response_bytes = Column(Integer, index=True)
    message = Column(String, index=True)

class LogsError(Base):
    __tablename__ = 'logs_error'

    id = Column(Integer, primary_key=True, index=True)
    event_id =  Column(String, index=True)
    timestamp = Column(String, index=True)
    event_type = Column(String, index=True)
    source = Column(String, index=True)
    target_url = Column(String, index=True)
    method = Column(String, index=True)
    error = Column(String, index=True)