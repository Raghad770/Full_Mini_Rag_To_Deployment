# convert normal functions to function i can call via API using FastAPI
from fastapi import FastAPI, UploadFile, File
from dotenv import load_dotenv  # Correct import
load_dotenv(".env")

from routes import base

app = FastAPI()  
app.include_router(base.base_router)

#  decorator, to define the output and input of the function
#  --reload for development so the server restarts on code changes
