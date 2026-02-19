from ..VectorDBInterface import VectorDBInterface
import logging
from ..VectorDBEnums import VectorDBEnums, DistanceMethodEnums
from qdrant_client import models, QdrantClient


class QdrantDBProvider(VectorDBInterface):
    def __init__(self,db_path, distance_method):
        
        self.logger = logging.getLogger(__name__)
        self.client = None
        self.db_path = db_path

        if distance_method == DistanceMethodEnums.COSINE.value:
            self.distance_method = models.Distance.COSINE
        elif distance_method == DistanceMethodEnums.DOT.value:
            self.distance_method =models.Distance.DOT
    
    def connect(self):
        self.clientclient = QdrantClient(self.db_path)
    
    def disconnect(self):
        self.client = None

    def is_collection_existed(self, collection_name: str) -> bool:
        return self.client.collection_exists(collection_name="{collection_name}")
        
    def list_all_collections(self, collection_name:str):
       return self.client.get_collections()

    def get_collection_info(self, collection_name:str)->dict:
        return self.client.get_collection(collection_name="{collection_name}")

    def delete_collection(self, collection_name:str):
        _ = self.client.delete_collection(collection_name="{collection_name}")
        return True
    
    def create_collection(self, collection_name:str, embedding_size:int, do_reset:bool = False):
        if do_reset:
            self.delete_collection(collection_name=collection_name)
        if not self.is_collection_existed(collection_name=collection_name):
            self.client.create_collection(
            collection_name="{collection_name}",
            vectors_config=models.VectorParams(size=embedding_size, distance=self.distance_method),
            )
            return True
        return False
    
    def insert_one(self, collection_name:str, text:str, vector:list, metadata:dict = None, record_id:int=None):
        if not self.is_collection_existed(collection_name):
            self.logger.error(f"Can not insert new record to non-existed collection: {collection_name}")
            return False
        
        try:
            _ = self.client.upload_records(
                collection_name=collection_name,
                records=[
                    models.Record(
                        vector=vector,
                        payload={
                            "text": text, "metadata": metadata
                        }
                    )
                ]
            )
        except Exception as e:
            self.logger.error(f"Error while inserting batch: {e}")
            return False

        return True
    
    
    def insert_many(self, collection_name:str, text:list, vectors:list, metadata:list=None, record_ids:list=None, batch_size:int =50):
        if not self.is_collection_existed(collection_name):
            self.logger.error(f"Can not insert new record to non-existed collection: {collection_name}")
            return False
        if metadata == None:
            metadata=[None]*len(vectors)
 
        for i in range(0,len(vectors),batch_size):
            batch_end = i+batch_size
            batch_vectors = vectors[i:batch_end]
            batch_texts = text[i:batch_end]
            batch_metadata = metadata[i:batch_end]

            try:
                _ = self.client.upload_records(
                    collection_name=collection_name,
                    records=[
                        models.Record(
                            vector=batch_vectors[x],
                            payload={
                                "text": batch_texts[x], "metadata": batch_metadata[x]
                            }
                        )

                        for x in range(len(batch_vectors))
                    ]
                )

            except Exception as e:
                self.logger.error(f"Error while inserting batch: {e}")
                return False
        
        return True
    
    def search_by_vector(self, collection_name:str, vector:list, limit:int):

        return self.client.search(
            collection_name=collection_name,
            query_vector=vector,
            limit=limit
        )




        

