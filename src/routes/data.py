from fastapi import FastAPI, UploadFile, File, APIRouter, Depends, status
from fastapi.responses import JSONResponse 
from helpers.config import get_settings,settings
from controllers import DataController, ProjectController,ProcessController
import os
import aiofiles
from models import ResponseSignal
import logging
from .schemes import ProcessRequest  

logger = logging.getLogger("uvicorn.error")

data_router = APIRouter(prefix="/api/v1/data", tags=["api_v1","data"])

#  decorator, to define the output and input of the function
@data_router.post("/upload/{project_id}")
async def upload_data(project_id: str, file: UploadFile,
                      app_settings: settings = Depends(get_settings)):
                      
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
            return JSONResponse(status_code=status.HTTP_200_OK, content={"signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value, "project_id": project_id, "filename": unique_file_name})
        
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"signal": ResponseSignal.FILE_UPLOAD_FAILED.value})    

@data_router.post("/process/{project_id}")
async def process_data(project_id: str, request: ProcessRequest):
    Process_Controller = ProcessController(project_id = project_id)
    file_id = request.file_id
    chunck_size = request.chunk_size 
    overlap_size = request.overlap_size
    
    file_content = Process_Controller.get_file_content(file_id=file_id)
    chuncks = Process_Controller.process_file_content(file_id, file_content, chunck_size, overlap_size)

    if chuncks is None or len(chuncks) == 0:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"signal": ResponseSignal.FILE_PROCESSING_FAILED.value})
    
    return chuncks

