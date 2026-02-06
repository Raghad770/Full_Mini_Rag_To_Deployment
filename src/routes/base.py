# convert normal functions to function i can call via API using FastAPI
from fastapi import FastAPI, UploadFile, File, APIRouter
from helpers.config import get_settings, settings
# Pydantic is a Python library for data validation and settings management using type hints. 
# It defines models that automatically parse, validate, and serialize data (like API inputs, configs) while providing clear error messages

base_router = APIRouter(prefix="/api/v1", tags=["api_v1"])

#  decorator, to define the output and input of the function
# MVC Pattern - Model View Controller
# seperate the logic of the application from the routing and the data handling
@base_router.get("/")
def welcome(get_settings:settings = get_settings()):
    app_name = get_settings.APP_NAME
    app_version = get_settings.APP_VERSION
    return {"app_name": app_name, "app_version": app_version}
#  --reload for development so the server restarts on code changes
