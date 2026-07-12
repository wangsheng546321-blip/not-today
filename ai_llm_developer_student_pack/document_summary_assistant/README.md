# 文档总结助手

一个最小可运行的 Streamlit 应用，用于把粘贴文本整理成摘要、关键词、待办和风险。

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

打开终端提示的本地地址即可使用。

## Streamlit Cloud 部署

在 Streamlit Community Cloud 创建应用时使用以下配置：

- Repository: `wangsheng546321-blip/not-today`
- Branch: `master`
- Main file path: `ai_llm_developer_student_pack/document_summary_assistant/app.py`
- Python version: 默认 `3.12`
- Secrets: 无需配置

依赖由同目录的 `requirements.txt` 安装。

## 功能

- 粘贴会议纪要、需求文档、周报等长文本
- 自动生成摘要
- 提取关键词
- 识别待办事项
- 识别潜在风险
- 导出 Markdown 总结

## 说明

当前版本是无外部 API 依赖的本地规则版，便于教学演示和快速运行。后续可以替换 `analyze()` 中的逻辑，接入真实 LLM 服务。
