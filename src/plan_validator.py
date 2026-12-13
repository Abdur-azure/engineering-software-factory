"""
LLM Plan Validator and AST Diff Checker module.
Parses markdown plans into task checklists, inspects Python code for AST syntax validity
and error patterns, and simulates diff/patch execution against test suites.
"""

import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Optional


class ASTPatternVisitor(ast.NodeVisitor):
    """
    AST Visitor to identify bad practices, code smells, and security risks in Python code.
    """

    def __init__(self) -> None:
        self.issues: List[Dict[str, Any]] = []

    def visit_Call(self, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name):
            if node.func.id in ("eval", "exec"):
                self.issues.append({
                    "line": getattr(node, "lineno", 1),
                    "rule": "dangerous_builtin",
                    "severity": "ERROR",
                    "message": f"Use of dangerous built-in '{node.func.id}()' detected."
                })

        if isinstance(node.func, ast.Attribute):
            if node.func.attr in ("run", "Popen", "call", "check_output"):
                for kw in node.keywords:
                    if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                        self.issues.append({
                            "line": getattr(node, "lineno", 1),
                            "rule": "insecure_subprocess_shell",
                            "severity": "WARNING",
                            "message": f"Insecure subprocess call with shell=True in '{node.func.attr}'."
                        })
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.type is None:
            self.issues.append({
                "line": getattr(node, "lineno", 1),
                "rule": "bare_except",
                "severity": "WARNING",
                "message": "Bare 'except:' block detected. Use 'except Exception:' to avoid catching system exit signals."
            })
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        for alias in node.names:
            if alias.name == "*":
                self.issues.append({
                    "line": getattr(node, "lineno", 1),
                    "rule": "wildcard_import",
                    "severity": "WARNING",
                    "message": f"Wildcard import 'from {node.module or ''} import *' pollutes global namespace."
                })
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        for target in node.targets:
            if isinstance(target, ast.Name):
                var_name = target.id.lower()
                if any(k in var_name for k in ("secret", "api_key", "password", "token")):
                    if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                        val = node.value.value
                        if len(val) > 8 and not val.startswith("ENV_") and not val.startswith("YOUR_"):
                            self.issues.append({
                                "line": getattr(node, "lineno", 1),
                                "rule": "hardcoded_secret",
                                "severity": "WARNING",
                                "message": f"Possible hardcoded secret or token assigned to '{target.id}'."
                            })
        self.generic_visit(node)


def parse_markdown_plan(markdown_text: str) -> Dict[str, Any]:
    """
    Parses unstructured LLM text or markdown plans into a structured task checklist
    and execution steps.
    """
    lines = markdown_text.strip().splitlines()
    title = "LLM Execution Plan"
    tasks: List[Dict[str, Any]] = []
    sections: List[str] = []

    current_section = "General Tasks"
    task_counter = 1

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        if stripped.startswith("#"):
            header_text = re.sub(r"^#+\s*", "", stripped).strip()
            if title == "LLM Execution Plan" and stripped.startswith("# "):
                title = header_text
            current_section = header_text
            if current_section not in sections:
                sections.append(current_section)
            continue

        checkbox_match = re.match(r"^[-*]\s*\[([ xX])\]\s*(.+)$", stripped)
        if checkbox_match:
            is_completed = checkbox_match.group(1).lower() == "x"
            desc = checkbox_match.group(2).strip()
            tasks.append({
                "id": task_counter,
                "description": desc,
                "completed": is_completed,
                "section": current_section
            })
            task_counter += 1
            continue

        list_match = re.match(r"^(\d+\.|\*|-)\s+(.+)$", stripped)
        if list_match:
            desc = list_match.group(2).strip()
            tasks.append({
                "id": task_counter,
                "description": desc,
                "completed": False,
                "section": current_section
            })
            task_counter += 1

    completed_count = sum(1 for t in tasks if t["completed"])
    if not sections:
        sections = ["General Tasks"]

    return {
        "title": title,
        "sections": sections,
        "tasks": tasks,
        "total_tasks": len(tasks),
        "completed_tasks": completed_count,
        "is_complete": (len(tasks) > 0 and completed_count == len(tasks))
    }


def inspect_ast_code(code_str: str, filename: str = "<string>") -> Dict[str, Any]:
    """
    Inspects proposed Python code for syntax validity and flags error patterns or bad practices.
    """
    try:
        parsed_ast = ast.parse(code_str, filename=filename)
    except SyntaxError as exc:
        return {
            "valid_syntax": False,
            "syntax_error": f"SyntaxError at line {exc.lineno}, col {exc.offset}: {exc.msg}",
            "line_number": exc.lineno,
            "issues": [{
                "line": exc.lineno or 1,
                "rule": "syntax_error",
                "severity": "CRITICAL",
                "message": f"Syntax error: {exc.msg}"
            }]
        }

    visitor = ASTPatternVisitor()
    visitor.visit(parsed_ast)

    return {
        "valid_syntax": True,
        "syntax_error": None,
        "line_number": None,
        "issues": visitor.issues
    }


def simulate_diff_execution(
    code_changes: Dict[str, str],
    base_dir: Optional[str] = None,
    test_command: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Simulates patch execution against local test suites prior to approval.
    """
    source_root = base_dir or os.getcwd()
    applied_files: List[str] = []

    with tempfile.TemporaryDirectory() as temp_dir:
        for item in os.listdir(source_root):
            if item.startswith(".") or item in ("venv", "__pycache__", "build", "dist"):
                continue
            s_item = os.path.join(source_root, item)
            d_item = os.path.join(temp_dir, item)
            if os.path.isdir(s_item):
                shutil.copytree(s_item, d_item, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"))
            elif os.path.isfile(s_item):
                shutil.copy2(s_item, d_item)

        for rel_path, content in code_changes.items():
            target_path = os.path.join(temp_dir, rel_path)
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            with open(target_path, "w", encoding="utf-8") as f:
                f.write(content)
            applied_files.append(rel_path)

        cmd = test_command or [sys.executable, "-m", "pytest", "-v"]

        try:
            result = subprocess.run(
                cmd,
                cwd=temp_dir,
                capture_output=True,
                text=True,
                timeout=30
            )
            success = (result.returncode == 0)
            output = (result.stdout + "\n" + result.stderr).strip()
            return {
                "success": success,
                "output": output,
                "applied_files": applied_files,
                "error": None if success else f"Test execution returned non-zero exit code {result.returncode}"
            }
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "applied_files": applied_files,
                "error": str(e)
            }
