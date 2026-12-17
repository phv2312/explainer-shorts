import ast
import textwrap
from collections.abc import Sequence

from pydantic import BaseModel, field_validator


class SceneCode(BaseModel):
    code: str

    @field_validator("code")
    @classmethod
    def _unindent(cls, code: str) -> str:
        return textwrap.dedent(code).strip("\n")

    def problems(self, method: str, beat_ids: Sequence[str]) -> list[str]:
        try:
            tree = ast.parse(self.code)
        except SyntaxError as error:
            return [f"syntax error at line {error.lineno}: {error.msg}"]
        match tree.body:
            case [ast.FunctionDef(name=name) as function] if name == method:
                pass
            case _:
                return [f"code must be exactly one method: def {method}(self)"]
        said = [
            node.args[0].value if isinstance(node.args[0], ast.Constant) else None
            for node in ast.walk(function)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "say"
            and node.args
        ]
        if said != list(beat_ids):
            return [f"self.say must be called with these literals, once each, in order: {beat_ids}"]
        return []
