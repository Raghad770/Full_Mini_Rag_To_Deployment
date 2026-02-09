from .BaseController import BaseController
from .ProjectController import ProjectController
from langchain.document_loaders import PyMuPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from models.enums import ProcessingEnum
import os 
class ProcessController(BaseController):
    def __init__(self, project_id:str):
        super().__init__()
        self.project_id = project_id
        self.project_path = ProjectController.get_project_path(self, project_id=project_id) # replace with actual project_id when integrating
    # Add processing related methods here
    def get_file_extension(self,file_id:str):
        # return file_id.split(".")[-1].lower()
        return os.path.splitext(file_id)[-1]

    
    def get_file_loader(self,file_id:str):
        file_ext = self.get_file_extension(file_id)
        file_path = os.path.join(
            self.project_path,
            file_id
        )
        print("=============file_ext======================", file_ext)
        print("=============ProcessingEnum======================", ProcessingEnum.TXT.value)

        if file_ext == ProcessingEnum.PDF.value:
            return PyMuPDFLoader(file_path)
        elif file_ext == ProcessingEnum.TXT.value:
            return TextLoader(file_path)
        else:
            raise ValueError("Unsupported file type")

    def get_file_content(self, file_id:str):
        loader = self.get_file_loader(file_id)
        return loader.load()
    
    def process_file_content(self, file_id:str,file_content:list,chunck_size:int,overlap_size:int):
        # content = self.get_file_content(file_id)
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunck_size, chunk_overlap=overlap_size, length_function=len)
        file_content_text = [doc.page_content for doc in file_content]
        file_content_metadata = [doc.metadata for doc in file_content]
        chunks = text_splitter.create_documents(file_content_text, metadatas=file_content_metadata)
        # Add your processing logic here (e.g., text extraction, summarization, etc.)
        return chunks