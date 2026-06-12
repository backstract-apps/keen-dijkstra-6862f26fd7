

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-ae7ad71e81444a90a5ce55fde459b45d-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEyODEzOTgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWViY2E1LTEzMDEtNzQ0YS1iZjAyLTAyM2U0MTEzOTZiMyJdfSwicnciOnsibnMiOlsiMDE5ZWJjYTUtMTMwMS03NDRhLWJmMDItMDIzZTQxMTM5NmIzIl19fSwicmlkIjoiNzY3MTkzODQtYmNlNC00NTAwLThmMjUtN2M1NmNjMDdkY2Y2In0.7217JBtQMEcgWlksVm31WajXVvspSdedzhA0MWGErewmLWcE-UIQ5ZjDWWEvQ3V9BRv6suE7H5Aw2NkqRQe9CQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

