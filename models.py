import os
from abc import ABC,abstractmethod
from groq import Groq
from dotenv import load_dotenv
from ollama import chat
load_dotenv()

class ModelError(Exception):
    pass


class BaseModel(ABC):

    @abstractmethod
    def ask(self,messages):
        pass 


class GroqModel(BaseModel):

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ModelError("GROQ_API_KEY is missing")
        self.client = Groq(api_key=api_key)
    

    def ask(self,messages):
        try:
            completion = self.client.chat.completions.create(
                    model="qwen/qwen3.8-27b",
                    messages=messages,
                    temperature=0.6,
                    max_completion_tokens=2048,
                    top_p=0.95,
                    reasoning_effort="default",
                    stream=False,
                    stop=None
                )
            print("finish:", completion.choices[0].finish_reason)
            return completion.choices[0].message.content
        except Exception as e : 
            raise ModelError(str(e)) from e


class OllamaModel(BaseModel):

    def __init__(self,model_name ="qwen3:4b-instruct-2507-q4_K_M"):
        self.model_name = model_name
    
    def ask(self,messages):
        try:
            response = chat(
                model=self.model_name,
                messages=messages,
                think=False
            )
            return response.message.content
        
        except Exception as e : 
            raise ModelError(str(e)) from e 
