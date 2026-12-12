from pydantic import BaseModel, Field

class FeatureSpec(BaseModel):
    task_type: str = Field(description="'bug_fix' or 'new_feature'")
    title: str = Field(description="Short title for the Pull Request")
    rationale: str = Field(description="Why this bug fix or new feature adds value")
    target_file: str = Field(description="Exact relative path of the file to create or modify (e.g., 'app.py')")
    requirements: list[str] = Field(description="Concrete technical requirements to implement")

class CodeOutput(BaseModel):
    file_path: str
    updated_code: str = Field(description="The complete, runnable Python file content")
    test_code: str = Field(description="Complete, runnable pytest unit tests for tests/test_app.py")
    summary_of_changes: str

class ReviewResult(BaseModel):
    approved: bool
    feedback: str = Field(description="Specific bugs or improvements needed if approved is False")
