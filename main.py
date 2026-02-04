# convert normal functions to function i can call via API using FastAPI
from fastapi import FastAPI, UploadFile, File
app = FastAPI()  

#  decorator, to define the output and input of the function

@app.get("/welcome")
def welcome():
    return {"message": "Welcome to the RAG API"}
#  --reload for development so the server restarts on code changes
