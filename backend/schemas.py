from typing import Literal
from pydantic import BaseModel, Field

CEFRLevel = Literal["A1", "A2", "B1", "B2", "C1", "C2"]

class GenerateTextRequest(BaseModel):
    text: str = Field(min_length=1)
    target_level: CEFRLevel
    

class GenerateTextResponse(BaseModel):
    modified_text: str


class GenerateEvaluationRequest(BaseModel):
    text: str = Field(min_length=1)
    
    
class GenerateEvaluationResponse(BaseModel):
    evaluated_text: CEFRLevel
    
class GenerateTextPackageRequest(BaseModel):
    text: str = Field(min_length=1)
    target_levels: list[CEFRLevel] = Field(min_items=1)
    
# Lisää tänne kuvat, kysymykset yms.
class GenerateTextPackageResponse(BaseModel):
    modified_texts: dict[CEFRLevel, str]