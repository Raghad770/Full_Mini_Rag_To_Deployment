# convert normal functions to function i can call via API using FastAPI
from fastapi import FastAPI, UploadFile, File
from routes import base,data
from motor.motor_asyncio import AsyncIOMotorClient
from helpers.config import get_settings, settings
from .stores.llm import LLMProviderFactory


app = FastAPI()  

@app.on_event("startup")
async def startup_db_client():
    settings = get_settings()
    mongodb_client = AsyncIOMotorClient(settings.MONGODB_URL)[settings.MONGODB_DATABASE]
    app.state.mongodb_client = mongodb_client  # Global state
    llm_provider_factory = LLMProviderFactory(config=settings)
    # generation client
    app.generation_client = llm_provider_factory.create(provider=settings.GENERATION_BACKEND)
    app.generation_client.set_generation_model(model_id = settings.GENERATION_MODEL_ID)

    # embedding client
    app.embedding_client = llm_provider_factory.create(provider=settings.EMBEDDING_BACKEND)
    app.embedding_client.set_embedding_model(model_id=settings.EMBEDDING_MODEL_ID,
                                             embedding_size=settings.EMBEDDING_MODEL_SIZE)


    # app.mongodb_conn= AsyncIOMotorClient(settings.MONGODB_URL)
    # app.mongodb_client = app.mongodb_conn[settings.MONGODB_DATABASE]

@app.on_event("shutdown")
async def shutdown_db_client():
    app.mongodb_conn.close()

app.include_router(base.base_router)
app.include_router(data.data_router)
#  decorator, to define the output and input of the function
#  --reload for development so the server restarts on code changes
