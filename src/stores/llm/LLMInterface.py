# to build interface 
from abc import ABC, abstractmethod

# build the structure of the llm classes not logic
class LLMInterface(ABC):
    # embedding, generation
    # to force anyone use this class to build this funciton
    @abstractmethod 
    def set_generation_model(self,model_id:str):
        pass
    @abstractmethod
    def set_embedding_model(self, model_id:str, embedding_size:int):
        pass
    #  it vary based on the providers parameters
    @abstractmethod
    def generate_text(self, prompt:str, chat_history:list=[], max_output_tokens:int=None, temp:float=None):
        pass
    # document_type: text or user query 
    @abstractmethod
    def embed_text(self, text:str, document_type:str): 
        pass
    @abstractmethod
    def construct_prompt(self, prompt:str, role:str):
        pass


