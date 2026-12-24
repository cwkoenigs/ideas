"""Show a list that follows a line of text as a list, the way GitHub does.

Without this, Python-Markdown runs such a list into the paragraph above it.
"""

import re

from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor

ITEM = re.compile(r"([-*+]|1[.)])\s+\S")


class Lists(Preprocessor):
    def run(self, lines):
        out, inside = [], False  # inside: the current block already started as a list
        for line in lines:
            starts = ITEM.match(line)
            if starts and out and out[-1].strip() and not inside:
                out.append("")
            inside = bool(starts) or (inside and bool(line.strip()))
            out.append(line)
        return out


class ListExtension(Extension):
    def extendMarkdown(self, md):  # noqa: N802
        # After fenced code (25) has been put aside, so code is never touched.
        md.preprocessors.register(Lists(md), "ideas_lists", 20)


def makeExtension(**options):  # noqa: N802
    return ListExtension(**options)
