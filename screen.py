"""Read the screen from the Android accessibility tree.

uiautomator dumps every visible element as XML with its text, content
description and bounds. That is how the agent finds what to tap without
guessing pixels: find the text, tap the centre of its bounds.
"""

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass


@dataclass
class Element:
    text: str
    desc: str
    bounds: tuple  # x1, y1, x2, y2
    clickable: bool
    class_name: str

    @property
    def centre(self):
        x1, y1, x2, y2 = self.bounds
        return (x1 + x2) // 2, (y1 + y2) // 2

    @property
    def label(self):
        return self.text or self.desc


_BOUNDS = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")


def parse_dump(xml_text):
    elements = []
    root = ET.fromstring(xml_text)
    for node in root.iter("node"):
        match = _BOUNDS.match(node.get("bounds", ""))
        if not match:
            continue
        elements.append(Element(
            text=node.get("text", ""),
            desc=node.get("content-desc", ""),
            bounds=tuple(int(v) for v in match.groups()),
            clickable=node.get("clickable") == "true",
            class_name=node.get("class", ""),
        ))
    return elements


def visible_text(elements):
    """Only elements a human could read: text or a content description."""
    return [e for e in elements if e.label]


def find_text(elements, query, exact=False):
    """First element whose label matches, case-insensitive."""
    query = query.lower()
    for element in elements:
        label = element.label.lower()
        if label == query if exact else query in label:
            return element
    return None
