from models.db_schemes import DataChunk
from .BaseDataModel import BaseDataModel
from models.enums import DataBaseEnum
from pymongo import InsertOne

class ChunkModel(BaseDataModel):
    def __init__(self, db_client):
        super().__init__(db_client)
        self.collection = self.db_client[DataBaseEnum.Collection_Data_Chuncks_Name.value]

    @classmethod
    async def create_instance(cls,db_client:object):
        instance = cls(db_client)
        await instance.init_collection()
        return instance


    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.Collection_Data_Chuncks_Name.value not in all_collections:
                self.collection = self.db_client[DataBaseEnum.Collection_Data_Chuncks_Name.value]
                indexes = DataChunk.get_indexes()
               
                for index in indexes:
                    await self.collection.create_index(
                        index["key"],
                        name=index["name"],
                        unique=index["unique"]
                    )

    async def create_chunk(self, chunk: DataChunk):  
        result = await self.collection.insert_one(chunk.dict())
        chunk.id = str(result.inserted_id)
        return chunk
    async def get_chunk(self,chunck_id:str):
        record = await self.collection.find_one({"id": chunck_id})
        if record is None:
            return None
        return DataChunk(**record)
    
    async def insert_many_chunks(self, chunks: list,chunck_size:int=100):

        for i in range(0, len(chunks), chunck_size):
            chunck_batch = chunks[i:i + chunck_size]
        operations = [InsertOne(chunk.dict()) for chunk in chunck_batch]
        await self.collection.bulk_write(operations)
        return len(chunks)

    async def delete_chunks_by_project_id(self, project_id: str):
        result = await self.collection.delete_many({"chunck_project_id": project_id})
        return result.deleted_count
        