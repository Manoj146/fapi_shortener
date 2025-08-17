from fastapi import FastAPI
from . import routes_users,routes_urls
from .database import Base,engine

Base.metadata.create_all(engine)

app= FastAPI(title="FastAPI URL Shortener")

app.include_router(routes_users.router)
app.include_router(routes_urls.router)





