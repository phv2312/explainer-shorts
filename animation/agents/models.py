from pydantic import BaseModel


class Usage(BaseModel):
    stage: str
    model: str
    input_tokens: int
    output_tokens: int
    seconds: float


class ProblemReport(BaseModel):
    """What a checking or saving tool returns: an empty list means nothing to fix."""

    problems: list[str]
