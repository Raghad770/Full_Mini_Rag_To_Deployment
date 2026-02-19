from pydantic_settings import BaseSettings
from VectorDBEnums import VectorDBEnums
from providers import QdrantDBProvider
from ...controllers import BaseController

class VectorDBProviderFactory:
    def __init__(self, config:BaseSettings):
        self.config = config
        self.base_controller = BaseController()

    def create(self, provider:str):
        if provider == VectorDBEnums.QDRANT.value:
            db_path = self.base_controller.get_db_path(self.config.value)

            return QdrantDBProvider(db_path=db_path,
                                     distance_method=self.config.value)
        return None

    
        