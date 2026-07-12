from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

import streamlit as st

try:
    import jieba
except ImportError:  # pragma: no cover - fallback for ultra-minimal environments.
    jieba = None


STOPWORDS = {
    "一个",
    "一些",
    "以及",
    "但是",
    "不是",
    "不能",
    "并且",
    "不会",
    "这个",
    "这些",
    "那个",
    "那些",
    "我们",
    "你们",
    "他们",
    "进行",
    "通过",
    "如果",
    "因为",
    "所以",
    "可能",
    "已经",
    "需要",
    "可以",
    "没有",
    "为了",
    "关于",
    "还是",
    "或者",
    "同时",
    "其中",
    "目前",
    "相关",
    "the",
    "and",
    "for",
    "that",
    "this",
    "with",
    "from",
    "are",
    "was",
    "were",
    "will",
    "can",
    "could",
    "should",
    "into",
    "about",
}

TODO_TRIGGERS = {
    "todo",
    "action",
    "next step",
    "need to",
    "should",
    "must",
    "owner",
    "deadline",
    "待办",
    "下一步",
    "需要",
    "必须",
    "应该",
    "建议",
    "请",
    "负责",
    "完成",
    "确认",
    "推进",
    "跟进",
    "截止",
    "交付",
}

RISK_TRIGGERS = {
    "risk",
    "issue",
    "blocker",
    "concern",
    "delay",
    "fail",
    "missing",
    "风险",
    "问题",
    "隐患",
    "注意",
    "依赖",
    "延迟",
    "失败",
    "不足",
    "缺少",
    "无法",
    "不能",
    "争议",
    "瓶颈",
    "阻塞",
    "成本",
    "超期",
}


@dataclass(frozen=True)
class AnalysisResult:
    summary: list[str]
    keywords: list[tuple[str, int]]
    todos: list[str]
    risks: list[str]
    sentence_count: int
    character_count: int


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def split_sentences(text: str) -> list[str]:
    text = normalize_text(text)
    if not text:
        return []

    sentences: list[str] = []
    for block in re.split(r"\n+", text):
        block = block.strip(" -\t*•")
        if not block:
            continue
        parts = re.split(r"(?<=[。！？!?；;])\s*|(?<=[.!?])\s+", block)
        for part in parts:
            sentence = re.sub(r"\s+", " ", part).strip(" -\t*•")
            if sentence:
                sentences.extend(split_long_sentence(sentence))
    return sentences


def split_long_sentence(sentence: str, max_length: int = 180) -> list[str]:
    if len(sentence) <= max_length:
        return [sentence]

    chunks: list[str] = []
    current = ""
    for part in re.split(r"(?<=[，,、:：])\s*", sentence):
        if not part:
            continue
        if current and len(current) + len(part) > max_length:
            chunks.append(current.strip())
            current = part
        else:
            current += part
    if current.strip():
        chunks.append(current.strip())
    return chunks or [sentence]


def extract_tokens(text: str) -> list[str]:
    tokens: list[str] = []
    for raw in re.findall(r"[A-Za-z][A-Za-z0-9_/-]{2,}|[\u4e00-\u9fff]+|\d+(?:\.\d+)?%?", text):
        if re.fullmatch(r"[\u4e00-\u9fff]+", raw):
            tokens.extend(extract_chinese_tokens(raw))
            continue

        token = raw.lower()
        if len(token) >= 3 and token not in STOPWORDS:
            tokens.append(token)
    return tokens


def extract_chinese_tokens(text: str) -> list[str]:
    if jieba is None:
        return chinese_terms(text)

    terms: list[str] = []
    for term in jieba.lcut(text):
        term = term.strip()
        if len(term) >= 2 and term not in STOPWORDS and not term.isdigit():
            terms.append(term)
    return terms


def chinese_terms(text: str) -> list[str]:
    if len(text) < 2:
        return []
    if len(text) <= 6:
        return [text] if text not in STOPWORDS else []

    terms: list[str] = []
    for size in (2, 3, 4):
        for index in range(0, len(text) - size + 1):
            term = text[index : index + size]
            if term not in STOPWORDS and len(set(term)) > 1:
                terms.append(term)
    return terms


def select_keywords(text: str, limit: int) -> list[tuple[str, int]]:
    counts = Counter(extract_tokens(text))
    ranked = sorted(
        counts.items(),
        key=lambda item: (item[1], min(len(item[0]), 6), item[0]),
        reverse=True,
    )

    selected: list[tuple[str, int]] = []
    for minimum_count in (2, 1):
        for word, count in ranked:
            if count < minimum_count:
                continue
            if any(word == chosen for chosen, _ in selected):
                continue
            if any(is_near_duplicate(word, chosen) for chosen, _ in selected):
                continue
            selected.append((word, count))
            if len(selected) >= limit:
                return selected
    return selected


def is_near_duplicate(word: str, chosen: str) -> bool:
    if word == chosen:
        return True
    if len(word) <= 2 or len(chosen) <= 2:
        return False
    return word in chosen or chosen in word


def summarize(sentences: list[str], keyword_counts: Counter[str], limit: int) -> list[str]:
    if not sentences:
        return []
    if len(sentences) <= limit:
        return sentences

    scored: list[tuple[float, int, str]] = []
    for index, sentence in enumerate(sentences):
        tokens = extract_tokens(sentence)
        token_score = sum(keyword_counts.get(token, 0) for token in set(tokens))
        length_penalty = math.sqrt(max(len(sentence), 30))
        position_bonus = 1.25 if index == 0 else 1.0 if index < 3 else 0.0
        trigger_bonus = 0.75 if contains_trigger(sentence, TODO_TRIGGERS | RISK_TRIGGERS) else 0.0
        score = token_score / length_penalty + position_bonus + trigger_bonus
        scored.append((score, index, sentence))

    chosen = sorted(scored, key=lambda item: item[0], reverse=True)[:limit]
    return [sentence for _, _, sentence in sorted(chosen, key=lambda item: item[1])]


def contains_trigger(sentence: str, triggers: set[str]) -> bool:
    lower = sentence.lower()
    return any(trigger in lower for trigger in triggers)


def extract_items(sentences: list[str], triggers: set[str], limit: int = 8) -> list[str]:
    items: list[str] = []
    seen: set[str] = set()
    for sentence in sentences:
        if not contains_trigger(sentence, triggers):
            continue
        cleaned = re.sub(r"^[\s\-*•\d.、]+", "", sentence).strip()
        if cleaned and cleaned not in seen:
            items.append(cleaned)
            seen.add(cleaned)
        if len(items) >= limit:
            break
    return items


def analyze(text: str, summary_limit: int, keyword_limit: int) -> AnalysisResult:
    normalized = normalize_text(text)
    sentences = split_sentences(normalized)
    keyword_counts = Counter(extract_tokens(normalized))

    return AnalysisResult(
        summary=summarize(sentences, keyword_counts, summary_limit),
        keywords=select_keywords(normalized, keyword_limit),
        todos=extract_items(sentences, TODO_TRIGGERS),
        risks=extract_items(sentences, RISK_TRIGGERS),
        sentence_count=len(sentences),
        character_count=len(normalized),
    )


def as_markdown(result: AnalysisResult) -> str:
    lines = ["# 文档总结", "", "## 摘要"]
    lines.extend(f"- {item}" for item in result.summary or ["暂无摘要"])
    lines.extend(["", "## 关键词"])
    lines.extend(f"- {word} ({count})" for word, count in result.keywords or [("暂无关键词", 0)])
    lines.extend(["", "## 待办"])
    lines.extend(f"- {item}" for item in result.todos or ["未识别到明确待办"])
    lines.extend(["", "## 风险"])
    lines.extend(f"- {item}" for item in result.risks or ["未识别到明确风险"])
    return "\n".join(lines)


def render_list(items: list[str], empty_text: str) -> None:
    if not items:
        st.caption(empty_text)
        return
    for item in items:
        st.markdown(f"- {item}")


def main() -> None:
    st.set_page_config(page_title="文档总结助手", layout="wide")

    st.title("文档总结助手")

    with st.sidebar:
        summary_limit = st.slider("摘要句数", min_value=1, max_value=8, value=3)
        keyword_limit = st.slider("关键词数量", min_value=5, max_value=20, value=10)

    text = st.text_area(
        "输入文本",
        height=320,
        placeholder="粘贴会议纪要、需求文档、周报或长文本...",
    )

    if not text.strip():
        st.info("粘贴文本后会生成摘要、关键词、待办和风险。")
        return

    result = analyze(text, summary_limit=summary_limit, keyword_limit=keyword_limit)

    col1, col2, col3 = st.columns(3)
    col1.metric("字符数", result.character_count)
    col2.metric("句子数", result.sentence_count)
    col3.metric("关键词", len(result.keywords))

    summary_tab, keywords_tab, todos_tab, risks_tab, markdown_tab = st.tabs(
        ["摘要", "关键词", "待办", "风险", "Markdown"]
    )

    with summary_tab:
        render_list(result.summary, "暂无摘要")

    with keywords_tab:
        if result.keywords:
            for word, count in result.keywords:
                st.markdown(f"- **{word}** `{count}`")
        else:
            st.caption("暂无关键词")

    with todos_tab:
        render_list(result.todos, "未识别到明确待办")

    with risks_tab:
        render_list(result.risks, "未识别到明确风险")

    with markdown_tab:
        markdown = as_markdown(result)
        st.code(markdown, language="markdown")
        st.download_button(
            "下载 Markdown",
            data=markdown,
            file_name="document_summary.md",
            mime="text/markdown",
        )


if __name__ == "__main__":
    main()
