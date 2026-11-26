from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

CEFRLevel = Literal["A1", "A2", "B1", "B2", "C1", "C2"]

class GenerateTextRequest(BaseModel):
    text: str = Field(min_length=1)
    target_level: CEFRLevel

class GenerateTextResponse(BaseModel):
    modified_text: str


class NoticesResponse(BaseModel):
    disclaimer: str | None
    footer: str | None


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
    
class GenerateImageRequest(BaseModel):
    prompt: str = Field(min_length=1)
    steps: int = Field(default=2, ge=1, le=10)
    # SDXL works on multiples of 8
    width: int = Field(default=512, ge=256, le=1024, multiple_of=8)
    height: int = Field(default=512, ge=256, le=1024, multiple_of=8)

class GenerateEvaluationRequest(BaseModel):
    text: str = Field(min_length=1)
    
class GenerateEvaluationResponse(BaseModel):
    evaluated_text: CEFRLevel


class GenerateExercisesRequest(BaseModel):
    text: str = Field(min_length=1)  # the adapted text as the teacher left it, edits included
    level: CEFRLevel
    count: int = Field(default=6, ge=2, le=10)


class TrueFalseExercise(BaseModel):
    statement: str
    answer: bool  # True = the statement is correct according to the text
    evidence: str  # sentence(s) from the text that prove the answer, for the teacher


class GenerateExercisesResponse(BaseModel):
    level: CEFRLevel
    true_false: list[TrueFalseExercise]


# What the LLM is asked to return (sent to it as a JSON schema). Field order is the
# order the model writes them in: sentence -> key fact (-> replacement) -> statement, so it
# decides what the statement is about before writing it. The code then checks that true
# statements keep the key fact and false ones swap it for the replacement.
# extra="forbid" -> additionalProperties: false, which strict structured output requires.
class TrueStatementDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_sentence: str
    key_fact: str
    statement: str


class FalseStatementDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_sentence: str
    key_fact: str
    replacement: str
    statement: str


class TrueFalseDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    true_statements: list[TrueStatementDraft]
    false_statements: list[FalseStatementDraft]


# Open reading comprehension questions. B levels get these instead of true/false statements.
OpenQuestionLevel = Literal["B1", "B2"]
# cause_effect: why / what followed (stated in the text), inference: not stated but clearly
# deducible, viewpoint: whose opinion / how views differ / what the writer emphasises
QuestionType = Literal["cause_effect", "inference", "viewpoint"]


class GenerateOpenQuestionsRequest(BaseModel):
    text: str = Field(min_length=1)  # the adapted text as the teacher left it, edits included
    level: OpenQuestionLevel
    count: int = Field(default=5, ge=2, le=8)


class OpenQuestionExercise(BaseModel):
    question: str
    question_type: QuestionType
    model_answer: str  # for the teacher; the student answers in their own words
    evidence: str  # sentence(s) from the text the answer is based on, for the teacher


class GenerateOpenQuestionsResponse(BaseModel):
    level: OpenQuestionLevel
    open_questions: list[OpenQuestionExercise]


# Sent to the LLM as a JSON schema. The model picks the sentences and the type and writes the
# answer before the question, so every question it writes has an answer in the text.
class OpenQuestionDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_sentences: str
    question_type: QuestionType
    model_answer: str
    question: str


class OpenQuestionsDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    questions: list[OpenQuestionDraft]
