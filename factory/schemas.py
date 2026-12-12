from pydantic import BaseModel, Field


class FeatureSpec(BaseModel):
    task_type: str = Field(description="'bug_fix', 'new_feature', or 'refactor'")
    title: str = Field(description="Short title for the Pull Request")
    rationale: str = Field(description="Why this bug fix or new feature adds value")
    target_files: list[str] = Field(description="List of relative file paths to create or modify (e.g., ['src/tracker.py', 'app.py'])")
    requirements: list[str] = Field(description="Concrete technical requirements to implement")

class FileChange(BaseModel):
    file_path: str = Field(description="Relative path (e.g., 'src/tracker.py', 'src/cli.py', or 'app.py')")
    updated_code: str = Field(description="The complete, runnable Python file content")

class CodeOutput(BaseModel):
    changes: list[FileChange] = Field(description="All modified or newly created Python files")
    test_code: str = Field(description="Complete, runnable pytest unit tests for tests/test_app.py")
    summary_of_changes: str

class ReviewResult(BaseModel):
    approved: bool
    feedback: str = Field(description="Specific bugs or improvements needed if approved is False")
