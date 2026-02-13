from enum import Enum

class LLMEnum(Enum):
    # list all providers i will support

    OPENAI="OPENAI"
    COHERE="COHERE"

class OpenAIEnums(Enum):
    SYSTEM="system"
    USER="user"
    ASSISTANT="assistant"