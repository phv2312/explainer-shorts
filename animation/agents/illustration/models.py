import xml.etree.ElementTree as ET
from collections.abc import Sequence
from typing import ClassVar

from pydantic import BaseModel

SHAPES = ("rect", "circle", "ellipse", "line", "polyline", "polygon", "path")
ALLOWED = ("svg", "g", *SHAPES)
MAX_DRAWINGS = 3  # tries of one drawing run
FORBIDDEN_ATTRIBUTES = {"href", "style", "class", "filter", "mask"}


class WrittenDrawing(BaseModel):
    path: str


class Svg(BaseModel):
    MAX_BYTES: ClassVar[int] = 40_000  # the scene agent reads all of it

    svg: str

    def normalized(self) -> "Svg":
        """The parsed tree written out again, so HTML reads exactly what the XML check read."""
        ET.register_namespace("", "http://www.w3.org/2000/svg")
        return Svg(svg=ET.tostring(ET.fromstring(self.svg.encode()), encoding="unicode"))

    def problems(self, required: Sequence[str]) -> list[str]:
        data = self.svg.encode()
        if len(data) > self.MAX_BYTES or b"<!DOCTYPE" in data or b"<!ENTITY" in data:
            return ["file too large, or declares a DOCTYPE/ENTITY"]
        try:
            root = ET.fromstring(data)
        except ET.ParseError as error:
            return [f"not valid XML: {error}"]
        found, filled = [], set()
        for node in root.iter():
            tag = node.tag.split("}")[-1]
            if tag not in ALLOWED:
                found.append(f"<{tag}> is not allowed")
            for key, value in node.attrib.items():
                name = key.split("}")[-1].lower()
                if name in FORBIDDEN_ATTRIBUTES or name.startswith("on") or "url(" in value:
                    found.append(f"attribute {key} on <{tag}> is not allowed")
            if any(child.tag.split("}")[-1] in SHAPES for child in node.iter()):
                filled.add(node.get("id"))
        return found + [
            f"missing id or empty part: {name}" for name in required if name not in filled
        ]
