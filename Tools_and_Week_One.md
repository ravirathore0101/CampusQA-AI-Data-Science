# CampusQA project note

## What was built

CampusQA answers questions about NIELIT's public 105-page B.Tech CSE AI/ML minor syllabus. It retrieves page-labelled text with a BM25-style lexical score and passes it to a local Qwen2.5-0.5B-Instruct model through llama.cpp. The command-line interface displays retrieved passages and page numbers. No paid model API is used.

## Tools and time

OpenAI Codex assisted with implementation, research organisation, spreadsheet generation and draft presentation material. Python, pypdf, openpyxl, Qwen2.5 and llama.cpp were used for extraction, workbooks and local inference. The evaluation workbook records measured per-question latency. Total personal work time was not independently tracked. Add your own time spent before submitting.

## Week one

Day 1: agree on one department, a public or approved document and 50 representative questions. Day 2: add structured extraction for course tables. Day 3: test answerability and citation validation. Day 4: compare results against the baseline and review failures with a faculty reviewer. Day 5: demonstrate the changes and document deployment requirements.

## Boundaries

The university scores are preliminary prospecting judgments based on public pages. Verify institutional status, buyer needs and current evidence before any outreach. The local model can give wrong answers. Human verification remains necessary.
