# convert normal functions to function i can call via API using FastAPI
from fastapi import FastAPI, UploadFile, File

from routes import base,data


app = FastAPI()  
app.include_router(base.base_router)
app.include_router(data.data_router)
#  decorator, to define the output and input of the function
#  --reload for development so the server restarts on code changes
