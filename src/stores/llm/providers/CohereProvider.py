from ..LLMInterface import LLMInterface
from ..LLMEnums import CohereEnums, DocumentTypeEnum
import cohere
import logging

class CohereProvider(LLMInterface):
    def __init__(self, api_key:str, 
                 defualt_input_max_characters:int=1000, default_generation_max_output_tokens:int=1000,
                 default_generation_temperature:float=0.1):
        # u can use openai package to use diff provider as ollama with the 
        # format and functios but u need to add the url of the provider to route the requests or data to this provider(ollama).

        # defualt_input_max_characters to limit the input token for safety
        # visit OPENAI documentation for more info about diff generation and embedding models 

        self.api_key=api_key
        self.defualt_input_max_characters=defualt_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature=default_generation_temperature

        self.embedding_model_id = None
        self.embedding_size = None

        self.generation_model_id = None

        self.client = cohere.Client(api_key=self.api_key)
        
        # initiate logger instance to use later for printing any error or message
        self.logger = logging.getLogger(__name__)
    
    def set_generation_model(self, model_id:str):
        self.generation_model_id = model_id
    
    def set_embedding_model(self, model_id:str, embedding_size:int):
        self.embedding_model_id=model_id
        self.embedding_size = embedding_size

    def process_text(self,text:str):
        return text[:self.defualt_input_max_characters].strip()
    

    def generate_text(self, prompt,chat_history:list=[], max_output_tokens:int=None, temp:float=None):
        if not self.client:
            self.logger.error("Cohere client was not set")
            return None
        if not self.generation_model_id:
            self.logger.error("generation model for Cohere was not set")
            return None
        
        max_output_tokens = max_output_tokens if max_output_tokens else self.default_generation_max_output_tokens
        temp = temp if temp else self.default_generation_temperature

        response = self.client.chat(
            model = self.generation_model_id,
            chat_history = chat_history,
            message=self.process_text(prompt,CohereEnums.USER.value),
            temperature = temp,
            max_tokens = max_output_tokens  
        )
        if not response or not response.text:
            self.logger.error("Error while generating text with Cohere")
            return None
        return response.text
    
    
    # third party: treate with provider via api
    def embed_text(self, text:str, document_type:str=None):
        if not self.client:
            self.logger.error("Cohere client was not set")
        if not self.embedding_model_id:
            self.logger.error("Embedding model for Cohere was not set")
        
        input_type = CohereEnums.DOCUMENT.value
        if document_type == DocumentTypeEnum.QUERY.value:
            input_type = CohereEnums.QUERY.value

        response = self.client.embed(texts=[text], 
                                     model=self.embedding_model_id,
                                     input_type=input_type,
                                     embedding_types=["float"]
                                     )
        if not response or not response.embeddings or not response.embeddings.float:
            self.logger.error("Error while embedding text with Cohere")
            return None
        
        return response.embeddings.float[0]
    
    def construct_prompt(self, prompt:str, role:str):
        return {"role":role,
                "text":self.process_text(text=prompt)}
    

    