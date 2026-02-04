# convert normal functions to function i can call via API using FastAPI
from fastapi import FastAPI, UploadFile, File, APIRouter
import os
base_router = APIRouter(prefix="/api/v1", tags=["api_v1"])

#  decorator, to define the output and input of the function

@base_router.get("/")
def welcome():
    app_name = os.getenv("APP_NAME")
    app_version = os.getenv("APP_VERSION")
    return {"app_name": app_name, "app_version": app_version}
#  --reload for development so the server restarts on code changes
