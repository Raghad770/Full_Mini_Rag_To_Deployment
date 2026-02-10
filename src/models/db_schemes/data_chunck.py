from typing import List, Optional
from pydantic import BaseModel, Field
from bson import ObjectId

class DataChunk(BaseModel):
    id: Optional[ObjectId] = Field(None, alias="_id", description="Unique identifier for the data chunk")
    chunck_text: str = Field(..., min_length=1, description="The text content of the chunk")
    chunck_metadata:dict = Field({}, description="Metadata associated with the chunk, such as source file, position in the original file, etc.")    
    chunck_order: int = Field(..., gt=0, description="The order of the chunk in the original file")
    chunck_project_id: ObjectId = Field(..., description="ID of the project this chunk belongs to")
    chunck_asset_id :ObjectId
    

    class Config:
        arbitrary_types_allowed = True

    @classmethod
    def get_indexes(cls):
        return[{
            "key":[("chunck_project_id",1)]
            ,"name":"chunck_project_id_index_1"
            ,"unique":False
        }]