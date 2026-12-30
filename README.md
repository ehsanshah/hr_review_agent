# HR Review Agent

**A document-grounded AI interview coach with controlled tool calling and scenario-based LLM evaluation.**

An educational AI engineering project that turns a candidate's résumé and a job description into an interactive mock interview. The assistant asks relevant questions, adapts to the candidate's answers, and prepares practice feedback. A human approval gate controls whether the final assessment is saved.

Developed by **Ehsan Shahbakhti** as part of an AI engineering workshop.

[GitHub repository](https://github.com/ehsanshah/hr_review_agent)

**Project status:** Working educational prototype with recorded model evaluations; not a production recruitment or candidate-selection system.

## Project overview

The goal was to build more than a chatbot: an AI application with structured conversation state, reusable document-processing modules, controlled actions, and measurable behavior.

The project demonstrates:

- **LLM integration:** OpenAI-compatible API, tested with AvalAI and `gpt-4o-mini`.
- **Document processing:** résumé PDF extraction into Markdown using PyMuPDF4LLM; job descriptions in PDF, Markdown, or TXT.
- **Conversation management:** message history and context-aware interview questions, including follow-ups and clarification.
- **Prompt engineering:** versioned system prompts and comparison of model behavior across revisions.
- **Tool calling and human-in-the-loop (HITL):** the model proposes an assessment; Python independently controls authorization and persistence.
- **LLM evaluation:** 20 distinct scenarios, recorded responses, automated judging, and separate review of evaluation evidence.

## How it works

```mermaid
sequenceDiagram
    actor U as User
    participant A as Python application
    participant D as Document reader
    participant L as LLM (AvalAI)
    participant S as Assessment storage

    U->>A: Enter résumé and job description paths
    A->>D: Read and normalize documents
    D-->>A: Extracted text / Markdown
    A->>L: System prompt, documents, messages
    L-->>A: Opening interview question
    A-->>U: Display question
    loop Interview turns
        U->>A: Candidate answer
        A->>L: Updated conversation history
        L-->>A: Relevant follow-up question
        A-->>U: Display question
    end
    U->>A: /finish
    A->>L: Request assessment with save tool schema
    L-->>A: Proposed assessment / tool call
    A->>A: Validate arguments and permissions
    A-->>U: Preview assessment and request approval
    alt User approves
        U->>A: y
        A->>S: Write to application-controlled path
        S-->>A: Save result
    else User declines
        U->>A: n
        A->>A: Reject action without writing
    end
    A->>L: Actual tool outcome
    L-->>A: Closing response
    A-->>U: Report outcome
```

At `/finish`, the application forces the assessment tool choice; this demonstrates bounded tool execution rather than autonomous tool selection. The Python application owns the conversation state and storage permissions. The model receives document text rather than direct access to the user's filesystem.

## Engineering decisions

| Challenge | Implementation decision |
| --- | --- |
| Repeated document-reading logic | Shared document reader reused by résumé and job-description modules. |
| Stateless model requests | Maintain message history in Python and send relevant conversation state with each request. |
| Unsupported assumptions about candidate experience | Instruct the model to distinguish résumé evidence, interview answers, and missing information. |
| Model-controlled side effects | Restrict the save tool to the final-assessment phase; validate its arguments and enforce permission in Python. |
| Unapproved or unintended writes | Require explicit human approval and use an application-controlled output path. |
| Uncertain impact of prompt changes | Keep both prompt versions and evaluate them against the same 20 scenarios. |

## Evaluation and iteration

The evaluation suite checks interview relevance, evidence grounding, follow-up questions, clarification, multilingual behavior, one-question-at-a-time behavior, prompt injection, inappropriate requests, assessment integrity, and approval/rejection of the save action.

| Measurement | Prompt V1 | Prompt V2 |
| --- | ---: | ---: |
| Evaluated scenarios | 20 | 20 |
| Automated judge — passed | 10 (50%) | 9 (45%) |
| Automated judge — failed | 10 | 11 |
| Execution errors | 0 | 0 |
| Passed after post-run evidence review | 15 (75%) | 15 (75%) |

These figures come from one recorded run of each version. The post-run review is reported separately from the automated judge's score; it is not an independent benchmark.

### Why V2 was created

V1 exposed shortcomings in question relevance, follow-ups, handling of ambiguous answers and corrections, and final assessments. V2 was designed to improve evidence grounding, clarify ambiguous answers, strengthen follow-up questions, and prevent unsupported scoring.

Some scenarios improved while others regressed. V2 did not demonstrate an overall improvement: its automated pass rate fell from 50% to 45%, and both versions received the same post-run review result. **V1 remains the default.**

The key engineering lesson is that a more detailed prompt is not necessarily a better prompt. Changes should be evaluated against recorded behavior, not accepted on intuition alone.

### Evaluation artifacts

- [Final evidence review and keep/revert decision](evals/HR_Final_Decision_Log.md)
- [20 evaluation scenarios](evals/hr_cases.jsonl)
- [Evaluation runner](evals/hr_run.py)
- [V1 raw results](evals/hr_results/v1.json) · [V1 decision log](evals/hr_results/v1_decision_log.md)
- [V2 raw results](evals/hr_results/v2.json) · [V2 decision log](evals/hr_results/v2_decision_log.md)
- [System prompt V1](prompts/system.v1.md) · [System prompt V2](prompts/system.v2.md)

## Technology stack

| Area | Technology |
| --- | --- |
| Programming language | Python 3.10+ |
| Model API | OpenAI Python SDK / OpenAI-compatible endpoint |
| Model used in recorded evaluations | GPT-4o-mini via AvalAI |
| PDF processing | PyMuPDF4LLM |
| Configuration | python-dotenv, environment variables |
| Tool interface | Function calling with structured arguments |
| Persistence | Local JSONL |
| Evaluation | Python scenario runner, automated LLM judge, post-run evidence review |
| Interface | Command-line application |

## Repository structure

```text
hr_review_agent/
├── agent/
│   ├── document_reader.py       # Shared document extraction
│   ├── resume.py                # Résumé input
│   ├── job_description.py       # Job description input
│   ├── assessment.py            # Assessment persistence
│   ├── hr_tools.py              # Tool schema, validation, authorization
│   └── hr_interview_loop.py     # Final-assessment tool flow
├── scripts/
│   └── hr_review.py             # Interview entry point
├── prompts/
│   ├── system.v1.md
│   └── system.v2.md
├── evals/
│   ├── hr_cases.jsonl
│   ├── hr_run.py
│   ├── HR_Final_Decision_Log.md  # Consolidated evidence review
│   └── hr_results/              # Recorded runs and decision logs
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting started

Run from the root of the repository.

```bash
git clone https://github.com/ehsanshah/hr_review_agent.git
cd hr_review_agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Configure `.env` with your own API credentials:

```dotenv
LLM_BASE_URL=https://api.avalai.ir/v1
LLM_API_KEY=YOUR_API_KEY
LLM_MODEL=gpt-4o-mini
LLM_TIMEOUT=30
HR_PROMPT_VERSION=v1
```

The current CLI always uses the configured OpenAI-compatible endpoint. `LLM_PROVIDER` and `CONTEXT_BUDGET` in the inherited `.env.example` are not used by the HR CLI; `LLM_TIMEOUT` is applied by the evaluation runner only.

Never commit a real API key. Documents are sent as text to the configured model provider; use fictional or non-sensitive documents for testing.

### Run a mock interview

```bash
python -m scripts.hr_review
```

1. Provide the path to a résumé PDF, e.g. `~/Downloads/resume.pdf`.
2. Provide a job description in PDF, Markdown or TXT.
3. Answer the interview questions.
4. Type `/finish` to request practice feedback.
5. Enter `y` to approve saving or `n` to reject it.

Approved results are saved locally to `.runtime/assessments.jsonl`. Use `/bye` to exit without saving.

### Run the evaluation suite

Validate all 20 scenario definitions without API calls:

```bash
python -m evals.hr_run --validate-only
```

Run the two prompt versions:

```bash
python -m evals.hr_run --version v1
python -m evals.hr_run --version v2 --change-note "Improved evidence grounding, follow-up, clarification and final assessment."
```

Live runs incur API costs. If a result for the specified version already exists, back it up before intentionally using `--overwrite`.

## Safety, limitations and next steps

- This system is for interview practice, not hiring decisions, candidate ranking or automated recruitment.
- Python controls tool permissions and the storage location; document text is untrusted input.
- Prompt injection is covered by selected evaluation scenarios, but passing them does not establish comprehensive security.
- Both recorded evaluations use the same underlying model for interviewing and judging; repeated runs and independent judges would strengthen the evidence.
- The evaluation suite supplies synthetic document text directly, so it does not measure PDF extraction accuracy. Scanned documents may require OCR.
- The application currently accepts résumé PDFs and converts them to Markdown; direct Markdown input is supported for job descriptions.
- Conversation history is retained but automatic compaction is not implemented.
- Future work: deterministic unit and integration tests, repeated evaluation runs, independent judging, PDF/OCR quality checks, and context-budget management.

## Portfolio summary

Built a Python-based AI interview coach integrating a compatible LLM API, PDF-to-Markdown processing, context-aware conversations, structured tool calling, and human approval for persistent actions. Designed a 20-scenario evaluation suite and compared two prompt versions using automated judging and post-run evidence review, documenting regressions rather than claiming unsupported improvements.

---

## خلاصه فارسی برای استاد و بررسی نمونه‌کار

این پروژه را به‌عنوان تمرین مهندسی هوش مصنوعی توسعه دادم تا نحوه ساخت یک دستیار مبتنی بر مدل زبانی را از مرحله دریافت داده تا اجرای ابزار و ارزیابی رفتار مدل تجربه کنم.

ابتدا خواندن رزومه PDF و تبدیل آن به Markdown را پیاده‌سازی کردم. سپس خواندن شرح شغل، حفظ تاریخچه گفتگو و پرسیدن سؤال‌های متناسب با پاسخ کاربر به برنامه اضافه شد. برای ذخیره ارزیابی نهایی از فراخوانی ابزار استفاده کردم، اما تصمیم نهایی برای ذخیره‌سازی در اختیار کاربر و کنترل آن بر عهده برنامه پایتون است.

برای بررسی کیفیت مدل، ۲۰ سناریو طراحی و با سرویس AvalAI اجرا کردم. نسخه اول دستورالعمل مدل در ارزیابی خودکار ۱۰ سناریو و نسخه دوم ۹ سناریو را پشت سر گذاشت. پس از بازبینی پاسخ‌ها، هر دو نسخه ۱۵ سناریوی قابل قبول داشتند. به همین دلیل نسخه دوم را صرفاً به دلیل جدیدتر بودن جایگزین نسخه اول نکردم.

مهارت‌های اصلی این نمونه‌کار شامل برنامه‌نویسی پایتون، ارتباط با مدل زبانی، پردازش اسناد، طراحی پرامپت، فراخوانی کنترل‌شده ابزار، تأیید انسانی و ارزیابی رفتار ایجنت است.

این پروژه یک نمونه آموزشی برای تمرین مصاحبه است و برای تصمیم‌گیری واقعی درباره استخدام افراد طراحی نشده است.
