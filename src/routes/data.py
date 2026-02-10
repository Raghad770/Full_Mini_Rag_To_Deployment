from fastapi import FastAPI, UploadFile, File, APIRouter, Depends, status,Request 
from fastapi.responses import JSONResponse 
from helpers.config import get_settings,settings
from controllers import DataController, ProjectController,ProcessController
import os
import aiofiles
from models.enums import ResponseSignal,AssetTypeEnum
from models import ProjectModel,ChunkModel,AssetModel
import logging
from .schemes import ProcessRequest  
from models.db_schemes import DataChunk,Asset
from bson import ObjectId

logger = logging.getLogger("uvicorn.error")

data_router = APIRouter(prefix="/api/v1/data", tags=["api_v1","data"])

#  decorator, to define the output and input of the function
@data_router.post("/upload/{project_id}")
async def upload_data(request: Request, project_id: str, file: UploadFile,
                      app_settings: settings = Depends(get_settings)):
    
    mongodb_client = request.app.state.mongodb_client
    project_model = await ProjectModel.create_instance(db_client=mongodb_client)

    project = await project_model.get_project_or_create_one(project_id=project_id)
    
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
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"signal": ResponseSignal.FILE_UPLOAD_FAILED.value})  

        asset_model = await AssetModel.create_instance(mongodb_client)
        asset_resource=Asset(
                  asset_project_id=project.id,
                  asset_type=AssetTypeEnum.FILE.value,
                  asset_name=unique_file_name,
                  asset_size=os.path.getsize(file_path))
            
        asset_record = await asset_model.create_asset(asset_resource)  
        
        return JSONResponse(status_code=status.HTTP_200_OK, content={"signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value, "project_id": project_id, "project_object_id": str(project.id), "filename": unique_file_name,"asset_file_id":str(asset_record.id)})

        


@data_router.post("/process/{project_id}")
async def process_data(request: Request, project_id: str, request_data: ProcessRequest):
    # file_id = request_data.file_id
    chunk_size = request_data.chunk_size
    overlap_size = request_data.overlap_size
    do_reset = request_data.do_reset
    project_files_ids = {}


    db_client = request.app.state.mongodb_client
    chunk_model = await ChunkModel.create_instance(db_client=db_client)

    project_model = await ProjectModel.create_instance(db_client=db_client)
    project = await project_model.get_project_or_create_one(project_id=project_id)

    Process_Controller = ProcessController(project_id = project_id)
    asset_model = await AssetModel.create_instance(db_client)
  

    if do_reset == 1:
        await chunk_model.delete_chunks_by_project_id(project_id = str(project.id))

    if request_data.file_id:
        asset = await asset_model.get_asset_record(project.id,request_data.file_id)
        if asset is None:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal": ResponseSignal.FILE_ID_ERROR.value,
                }
            )
        project_files_ids = {asset.asset_name:asset.id}

    else: 
        project_files = await asset_model.get_all_project_assets(asset_project_id=project.id,asset_type=AssetTypeEnum.FILE.value)
        project_files_ids={
                file.asset_name:file.id
                for file in project_files
        }
                
    no_records = 0
    no_processed_files = 0
    for file_id, asset_id in project_files_ids.items():

        file_content = Process_Controller.get_file_content(file_id=file_id)
        if file_content is None:
            logger.error(f"Error while processing file: {file_id}")
            continue

        chuncks = Process_Controller.process_file_content(file_id, file_content, chunk_size, overlap_size)

        if chuncks is None or len(chuncks) == 0:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal": ResponseSignal.PROCESSING_FAILED.value
                }
            )
        file_chunks_records = [
            DataChunk(
                chunck_text=chunk.page_content,
                chunck_metadata=chunk.metadata,
                chunck_order=i+1,
                chunck_project_id=project.id,
                chunck_asset_id=asset_id
            )
            for i, chunk in enumerate(chuncks)
        ]
        

        no_records += await chunk_model.insert_many_chunks(file_chunks_records)
        no_processed_files +=1

        if chuncks is None or len(chuncks) == 0:
            return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"signal": ResponseSignal.FILE_PROCESSING_FAILED.value})
    
    return JSONResponse(
        content={
            "signal": ResponseSignal.FILE_PROCESSING_SUCCESS.value,
            "inserted_chunks": no_records,
            "no_processed_files":no_processed_files
        }
    )
