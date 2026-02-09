import os
import re
from .BaseController import BaseController
from models.enums import ResponseSignal
from fastapi import UploadFile
from .ProjectController import ProjectController

class DataController(BaseController):
    def __init__(self):
        super().__init__()
        self.size_scale=1048576 # 1MB
        self.project_controller = ProjectController()

    def validate_file_size(self,file:UploadFile) :
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False, ResponseSignal.FILE_TYPE_NOT_SUPPORTED.value

        if file.size > self.app_settings.FILE_MAX_SIZE * self.size_scale:
            return False, ResponseSignal.FILE_SIZE_EXCEEDED.value

        return True, ResponseSignal.FILE_VALIDATED_SUCCESS.value
    
    def generate_unique_filepath(self,project_id:str,filename:str):
        random_key=self.generate_random_string(12)
        project_path = self.project_controller.get_project_path(project_id)
        cleaned_filename = self.clean_filename(filename)
        unique_filename = f"{random_key}_{cleaned_filename}"
        while os.path.exists(os.path.join(project_path, unique_filename)):
            random_key=self.generate_random_string(12)
            unique_filename = f"{random_key}_{cleaned_filename}"
        return unique_filename, os.path.join(project_path, unique_filename)
    
    def clean_filename(self,filename:str):
        # remove any special characters, except underscore and .
        cleaned_file_name = re.sub(r'[^\w.]', '', filename.strip())

        # replace spaces with underscore
        cleaned_file_name = cleaned_file_name.replace(" ", "_")

        return cleaned_file_name