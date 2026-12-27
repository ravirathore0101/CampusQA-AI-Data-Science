# CampusQA

An offline, page-cited assistant for NIELIT's 105-page B.Tech CSE AI/ML minor syllabus. It uses Qwen2.5-0.5B-Instruct (Q4_K_M GGUF) with llama.cpp and a lexical BM25-style retriever. Generation and retrieval run on the laptop. No API key or paid service is used.

## Run on Windows

1. Install Python 3.10+ and the Microsoft Visual C++ 2015-2022 x64 Redistributable if it is missing.
2. Open a terminal in this folder. Run `python setup.py` to download the public model and pinned Windows CPU runtime if absent. An internet connection is needed for these downloads only.
3. Run `python assistant.py`. Ask a syllabus question and type `exit` to stop. The answer is followed by the retrieved passages and PDF page numbers.
4. Run `python assistant.py --eval` to repeat both 25-question runs. Results are saved as JSON. The test uses the same questions, seed, temperature and model, changing only retrieval depth from 1 to 3.

Python uses only the standard library. The supplied pages.json is a page-by-page text extraction of syllabus.pdf. Page numbers are PDF page numbers, starting at 1. If the runtime needs a different location, pass `--server PATH` and `--model PATH`. Linux/macOS users can install llama.cpp separately and pass the server path.

## Sources and licences

- Public syllabus: https://www.nielit.ac.in/pdf/syllabus/2026/B.Tech%20-%20Computer%20Science%20and%20Engineering%20with%20minor%20-%20Artificial%20Intelligence%20and%20Machine%20Learning-2026-Approved.pdf
- Model: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF (Apache 2.0; consult upstream licence).
- Runtime: https://github.com/ggml-org/llama.cpp/releases/tag/b13729 (MIT; consult bundled licences).

The 0.5B model is small enough for CPU use but frequently confuses course codes, semester numbers and adjacent topics. The retrieved passage is always displayed, even when the model omits or misstates a citation. Verify answers against that passage. The assistant does not guarantee abstention on questions outside the document.

The evaluation is a small, manually authored diagnostic set. See the evaluation workbook for grading, measurement definitions and failures. Timing includes retrieval and generation after server startup. Results depend on hardware.
