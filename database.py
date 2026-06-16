

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-b1003c9009824d6598c9f1cd3dce3d23-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE2MDQ4NDksInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjZmVjLThlMDEtN2RhOC05MjBkLTViYzljMjRiM2Y3ZSJdfSwicnciOnsibnMiOlsiMDE5ZWNmZWMtOGUwMS03ZGE4LTkyMGQtNWJjOWMyNGIzZjdlIl19fSwicmlkIjoiNjE3Njg1YmItZTk3Yy00YWI5LWFiNWYtOWU1ZGE2YTZiNGEyIn0.jBR6Ae_zlgSr-BZCDj7O0PQwEGDPsZGGCTxjFRjgr19LgkuVdw5CU8wEx-RSfb_QukhCqQU4YiUZfk4cRvF6Dw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

