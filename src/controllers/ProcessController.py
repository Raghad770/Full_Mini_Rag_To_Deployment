from .BaseController import BaseController
from .ProjectController import ProjectController
from langchain.document_loaders import PyPDFLoader, TextLoader
from models import ProcessingEnum

class ProcessController(BaseController):
    def __init__(self,project_id:str):
        super().__init__()
        self.project_id = project_id
        self.file_path = ProjectController.get_project_path(project_id) # replace with actual project_id when integrating
    # Add processing related methods here
    def get_file_extension(self,file_id:str):
        return file_id.split(".")[-1].lower()
    
    def get_file_loader(self,file_id:str):
        file_ext = self.get_file_extension(file_id)
        if file_ext == ProcessingEnum.PDF.value:
            return PyPDFLoader(self.file_path)
        elif file_ext == ProcessingEnum.TXT.value:
            return TextLoader(self.file_path)
        else:
            raise ValueError("Unsupported file type")

    def get_file_content(self, file_id:str):
        loader = self.get_file_loader(file_id)
        return loader.load()
    
    def process_file_content(self, file_id:str):
        content = self.get_file_content(file_id)
        # Add your processing logic here (e.g., text extraction, summarization, etc.)
        return content