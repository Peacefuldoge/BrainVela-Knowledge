"""Section-aware character-based chunking, preserving source page numbers and headings."""
from __future__ import annotations

import re
from dataclasses import dataclass

from brainvela_knowledge.ingestion.loaders import Page

_MD_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
_NUM_HEADING_RE = re.compile(
    r"^(\d+(?:\.\d+){0,3})\.?\s+([A-Z\u4e00-\u9fff][^\n]{1,78})$"
)
_CN_HEADING_RE = re.compile(
    r"^(?:第[一二三四五六七八九十百千万\d]+[章节部分篇]|[一二三四五六七八九十]+、)\s*([^\n]{1,70})$"
)
_STD_HEADING_SET = {
    "abstract",
    "introduction",
    "background",
    "methods",
    "materials and methods",
    "methodology",
    "experimental setup",
    "experiments",
    "data preprocessing",
    "preprocessing",
    "results",
    "discussion",
    "conclusion",
    "conclusions",
    "limitations",
    "references",
    "acknowledgements",
    "acknowledgments",
    "appendix",
    "keywords",
    "摘要",
    "引言",
    "背景",
    "方法",
    "材料与方法",
    "预处理",
    "实验",
    "结果",
    "讨论",
    "结论",
    "局限性",
    "参考文献",
    "附录",
}

MAX_SECTION_LEN = 120


@dataclass(frozen=True)
class Chunk:
    page: int
    index: int
    text: str
    section: str = ""


def normalize_text(text: str) -> str:
    text = text.replace("\x00", " ").replace("\r\n", "\n")
    return re.sub(r"[ \t]+", " ", text).strip()


def _clean_heading(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip(" :-–—\t")
    cleaned = re.sub(r"[`*]+", "", cleaned).strip()
    return cleaned[:MAX_SECTION_LEN]


def _detect_heading(line: str) -> tuple[int, str] | None:
    """Return (level, heading_text) for Markdown, numbered, or standard paper headings."""
    stripped = line.strip()
    if not stripped or len(stripped) > 100:
        return None
    md_match = _MD_HEADING_RE.match(stripped)
    if md_match:
        level = len(md_match.group(1))
        title = _clean_heading(md_match.group(2))
        return (level, title) if title else None

    if stripped.endswith((".", "。", ";", "；", ",", "，")):
        return None

    low = stripped.lower().rstrip(":")
    if low in _STD_HEADING_SET:
        return (1, _clean_heading(stripped))

    cn_match = _CN_HEADING_RE.match(stripped)
    if cn_match:
        return (1, _clean_heading(stripped))

    num_match = _NUM_HEADING_RE.match(stripped)
    if num_match:
        number = num_match.group(1)
        body = num_match.group(2).strip()
        # Filter out equations, table rows, or numeric citations.
        if "=" in body or body.count(" ") > 10:
            return None
        level = min(number.count(".") + 1, 4)
        return (level, _clean_heading(f"{number} {body}"))

    return None


def _format_breadcrumb(stack: list[tuple[int, str]]) -> str:
    if not stack:
        return ""
    joined = " > ".join(title for _, title in stack[-2:])
    return joined[:MAX_SECTION_LEN]


def _split_into_sections(
    text: str, stack: list[tuple[int, str]]
) -> tuple[list[tuple[str, str]], list[tuple[int, str]]]:
    """Split a page's normalized text into (section_breadcrumb, block_text) tuples."""
    blocks: list[tuple[str, str]] = []
    buffer: list[str] = []
    current = _format_breadcrumb(stack)
    in_fence = False

    def flush():
        nonlocal buffer
        body = "\n".join(buffer).strip()
        if body:
            blocks.append((current, body))
        buffer = []

    for line in text.split("\n"):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            buffer.append(line)
            continue
        if not in_fence:
            heading = _detect_heading(line)
            if heading is not None:
                flush()
                level, title = heading
                if re.match(r"^\d+\.\d+", title) and stack and not re.match(r"^\d+\b", stack[-1][1]):
                    # Avoid nesting numbered subsections (e.g. 2.1) under unnumbered headings like Abstract.
                    stack.clear()
                while stack and stack[-1][0] >= level:
                    stack.pop()
                stack.append((level, title))
                current = _format_breadcrumb(stack)
                buffer.append(line)
                continue
        buffer.append(line)
    flush()
    return blocks, stack


def chunk_pages(pages: list[Page], chunk_size: int, overlap: int) -> list[Chunk]:
    if not 0 <= overlap < chunk_size:
        raise ValueError("overlap must satisfy 0 <= overlap < chunk_size")
    chunks: list[Chunk] = []
    section_stack: list[tuple[int, str]] = []
    for page in pages:
        text = normalize_text(page.text)
        if not text:
            continue
        blocks, section_stack = _split_into_sections(text, section_stack)
        for section, block_text in blocks:
            start = 0
            while start < len(block_text):
                end = min(start + chunk_size, len(block_text))
                if end < len(block_text):
                    candidates = [
                        block_text.rfind(ch, start + chunk_size // 2, end)
                        for ch in ("\n", ". ", "。", "！", "？")
                    ]
                    split = max(candidates)
                    if split > start:
                        end = split + 1
                part = block_text[start:end].strip()
                if part:
                    chunks.append(
                        Chunk(
                            page=page.number,
                            index=len(chunks),
                            text=part,
                            section=section,
                        )
                    )
                if end >= len(block_text):
                    break
                start = max(start + 1, end - overlap)
    return chunks
