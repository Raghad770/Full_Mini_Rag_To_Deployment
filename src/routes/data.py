from fastapi import FastAPI, UploadFile, File, APIRouter, Depends, status,Request 
from fastapi.responses import JSONResponse 
from helpers.config import get_settings,settings
from controllers import DataController, ProjectController,ProcessController
import os
import aiofiles
from models.enums import ResponseSignal
from models import ProjectModel,ChunkModel
import logging
from .schemes import ProcessRequest  
from models.db_schemes import DataChunk

logger = logging.getLogger("uvicorn.error")

data_router = APIRouter(prefix="/api/v1/data", tags=["api_v1","data"])

#  decorator, to define the output and input of the function
@data_router.post("/upload/{project_id}")
async def upload_data(request: Request, project_id: str, file: UploadFile,
                      app_settings: settings = Depends(get_settings)):
    
    mongodb_client = request.app.state.mongodb_client
    project_model = await ProjectModel.create_instance(db_client=mongodb_client)

    project = await project_model.get_project_or_create_one(project_id=project_id)
    # project.id = project.i

    data_controller = DataController()
    data_controller.app_settings = app_settings
    is_valid, validation_signal = data_controller.validate_file_size(file)
    
    if not is_valid:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"signal": validation_signal}) 
    if is_valid:
        # Here you can add the logic to save the file and process it as needed
        # return JSONResponse(status_code=status.HTTP_200_OK, content={"signal": validation_signal, "project_id": project_id, "filename": file.filename})

        unique_file_name ,file_path = data_controller.generate_unique_filepath(project_id, file.filename)

        try:

            async with aiofiles.open(file_path, "wb") as f:
                while chunck :=await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
                    await f.write(chunck)
            return JSONResponse(status_code=status.HTTP_200_OK, content={"signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value, "project_id": project_id, "project_object_id": str(project.id), "filename": unique_file_name})
        
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"signal": ResponseSignal.FILE_UPLOAD_FAILED.value})    
        


@data_router.post("/process/{project_id}")
async def process_data(request: Request, project_id: str, request_data: ProcessRequest):
    file_id = request_data.file_id
    chunk_size = request_data.chunk_size
    overlap_size = request_data.overlap_size
    do_reset = request_data.do_reset


    db_client = request.app.state.mongodb_client
    chunk_model = await ChunkModel.create_instance(db_client=db_client)

    project_model = await ProjectModel.create_instance(db_client=db_client)
    project = await project_model.get_project_or_create_one(project_id=project_id)

    Process_Controller = ProcessController(project_id = project_id)
    file_content = Process_Controller.get_file_content(file_id=file_id)
    chuncks = Process_Controller.process_file_content(file_id, file_content, chunk_size, overlap_size)

    if chuncks is None or len(chuncks) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.PROCESSING_FAILED.value
            }
        )
    
    chunk = chuncks[0]
    print("+================chunk_project_id================",project.id)
    print("+================chunchunk_metadatak_order================",chunk.metadata)
    print("+================chunchunk_content================",chunk.page_content)

    
    
    file_chunks_records = [
        DataChunk(
            chunck_text=chunk.page_content,
            chunck_metadata=chunk.metadata,
            chunck_order=i+1,
            chunck_project_id=project.id,
        )
        for i, chunk in enumerate(chuncks)
    ]
    if do_reset == 1:
        await chunk_model.delete_chunks_by_project_id(project_id = str(project.id))

    no_records = await chunk_model.insert_many_chunks(file_chunks_records)

    if chuncks is None or len(chuncks) == 0:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"signal": ResponseSignal.FILE_PROCESSING_FAILED.value})
    
    return JSONResponse(
        content={
            "signal": ResponseSignal.FILE_PROCESSING_SUCCESS.value,
            "inserted_chunks": no_records
        }
    )
