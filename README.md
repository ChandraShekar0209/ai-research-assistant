# 🧠 AI Research Assistant

> **4 AI agents debate any research paper and deliver a structured verdict in under 2 minutes.**

Built with Microsoft AutoGen — agents don't just summarise, they challenge each other, find weaknesses, write implementation code, and converge on a final verdict through genuine multi-agent collaboration.

---

## 🎬 What happens when you send a paper

```
You send: arxiv_id = "1706.03762"  (Attention Is All You Need)

Agent 1 — Reader speaks first:
"The paper introduces the Transformer architecture based solely 
on attention mechanisms. Key claims: 28.4 BLEU on WMT 2014 
English-German, 1000x training speedup over RNNs..."

Agent 2 — Critic responds:
"I challenge the superiority claim. Evaluation limited to 2 
translation tasks — no evidence of generalisability. The BLEU 
comparison baseline is suspiciously weak. Credibility: 7/10"

Agent 3 — Implementer joins:
"Setting aside the debate — here is a PyTorch skeleton:
class MultiHeadAttention(nn.Module):
    def __init__(self, d_model, num_heads):..."

Agent 4 — Summariser reads everything and concludes:
VERDICT: Significant advancement, broader validation needed
CREDIBILITY: 7/10
WORTH IMPLEMENTING: Yes — use HuggingFace, not scratch
TIME TO READ: 1-2 hours
DIFFICULTY: Intermediate
```

**Total time: 65 seconds.**

---

## 💡 Why I built this

Every AI Engineer needs to read research papers. The field produces 500+ new papers weekly on ArXiv alone. Nobody can keep up.

Reading one paper properly takes 6-9 hours:
- Reading and re-reading: 2-3 hours
- Understanding methodology deeply: 2 hours  
- Finding the weaknesses: 1 hour
- Figuring out how to implement it: 2 hours
- Writing a summary for your team: 1 hour

**With this tool: 65 seconds.**

I built this because I needed it myself — and because it is a genuinely hard problem that requires multiple perspectives to solve well. One LLM call gives one opinion. Four agents in debate give something closer to truth.

The tool also taught me the most important lesson in multi-agent design: **use AutoGen when agents need to respond to each other, not just when you need multiple outputs.** The Critic's response changes based on what the Reader said. The Implementer refines based on the debate. That emergent collaboration is what makes this different from just calling GPT-4 four times.

---

## 🤖 The 4 agents

| Agent | Role | Personality |
|---|---|---|
| **Reader** | Extracts methodology, results, contributions | Accurate, comprehensive, non-evaluative |
| **Critic** | Challenges claims, scores credibility | Rigorous, skeptical, fair — cites exact sections |
| **Implementer** | Writes Python code skeleton | Practical senior engineer — always writes actual code |
| **Summariser** | Reads full debate, gives final verdict | Synthesiser — speaks last, combines all perspectives |

**Why this order matters:**
The Critic responds to the Reader — not to the paper alone. The Implementer refines based on the Critic's weaknesses. The Summariser reads the full conversation — not just the paper. This chain of responses is what AutoGen enables that sequential LLM calls cannot.

---

## 🔌 API endpoints

| Method | Endpoint | Input | Description |
|---|---|---|---|
| `GET` | `/health` | — | Check API and agent status |
| `GET` | `/info` | — | Agent descriptions and examples |
| `POST` | `/analyse` | ArXiv ID, URL, or text | Full multi-agent analysis |
| `POST` | `/analyse-pdf` | PDF file upload | Analyse uploaded paper |

---

## 📦 Response structure

```json
{
  "status": "success",
  "analysis": {
    "summary": {
      "what_reader_found": "...",
      "credibility_score": 7.0,
      "verdict": "...",
      "key_takeaway": "..."
    },
    "critique": {
      "critic_analysis": "...",
      "credibility": "7/10 — ...",
      "worth_implementing": "Yes — ..."
    },
    "implementation": {
      "implementer_notes": "...",
      "difficulty": "Intermediate",
      "time_to_read": "1-2 hours"
    },
    "final_verdict": {
      "verdict": "...",
      "credibility": "...",
      "worth_implementing": "...",
      "key_takeaway": "...",
      "summary": "..."
    }
  },
  "agent_conversation": [
    {"agent": "Reader", "message": "..."},
    {"agent": "Critic", "message": "..."},
    {"agent": "Implementer", "message": "..."},
    {"agent": "Summariser", "message": "..."}
  ],
  "metadata": {
    "total_messages": 4,
    "processing_time_seconds": 65.77,
    "paper_length_chars": 8036,
    "agents_used": ["Reader", "Critic", "Implementer", "Summariser"]
  }
}
```

---

## 🛠️ Tech stack

| Tool | Purpose | Why this choice |
|---|---|---|
| **AutoGen (Microsoft)** | Multi-agent group chat | Agents respond to each other — not just sequential calls |
| **GPT-4o-mini** | LLM for all agents | Fast, cheap, smart enough for analysis |
| **FastAPI** | REST API framework | Production grade, auto Swagger docs |
| **PyPDF** | PDF text extraction | Lightweight, handles research paper formatting |
| **arxiv library** | Fetch papers by ID | One line to download any ArXiv paper |
| **Python logging** | Agent conversation logs | Every debate saved permanently to file |

---

## ⚙️ Setup

### 1. Clone the repo

```bash
git clone https://github.com/ChandraShekar0209/ai-research-assistant.git
cd ai-research-assistant
```

### 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add API keys

```bash
cp .env.example .env
```

Edit `.env`:

```
OPENAI_API_KEY=your_openai_key_here
```

### 5. Run the API

```bash
python3 -m uvicorn main:app --reload
```

Open interactive docs at **http://localhost:8000/docs**

---

## 🧪 Example API calls

### Analyse by ArXiv ID (easiest)

```bash
curl -X POST "http://localhost:8000/analyse" \
  -H "Content-Type: application/json" \
  -d '{"arxiv_id": "1706.03762"}'
```

### Analyse by URL

```bash
curl -X POST "http://localhost:8000/analyse" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://arxiv.org/pdf/1706.03762.pdf"}'
```

### Analyse pasted text

```bash
curl -X POST "http://localhost:8000/analyse" \
  -H "Content-Type: application/json" \
  -d '{"raw_text": "paste your paper text here..."}'
```

### Analyse PDF upload

```bash
curl -X POST "http://localhost:8000/analyse-pdf" \
  -F "pdf=@my_paper.pdf"
```

---

## 📁 Project structure

```
ai-research-assistant/
├── src/
│   ├── __init__.py
│   ├── agents.py      — define all 4 AutoGen agents with system prompts
│   ├── chat.py        — group chat orchestration and conversation capture
│   ├── parser.py      — extract text from PDF, URL, ArXiv, or raw text
│   └── formatter.py   — structure raw conversation into clean JSON
├── main.py            — FastAPI REST API with all endpoints
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🧠 Architecture

```
Input (PDF / ArXiv ID / URL / text)
         │
         ▼
src/parser.py — extract and truncate text to 8000 chars
         │
         ▼
src/agents.py — create Reader, Critic, Implementer, Summariser
         │
         ▼
src/chat.py — AutoGen GroupChat
  ┌────────────────────────────────┐
  │  Reader speaks                 │
  │     ↓                          │
  │  Critic responds to Reader     │
  │     ↓                          │
  │  Implementer refines on debate │
  │     ↓                          │
  │  Summariser reads everything   │
  └────────────────────────────────┘
         │
         ▼
src/formatter.py — parse verdict, extract scores, structure output
         │
         ▼
FastAPI — return clean JSON response
```

---

## 💡 Design decisions

**Why AutoGen over LangGraph?**
LangGraph is great for predetermined workflows. This problem needs emergent collaboration — the Critic's response must change based on what the Reader said. AutoGen's GroupChat enables this naturally.

**Why GPT-4o-mini over GPT-4?**
Paper analysis at 8000 chars per run. GPT-4o-mini is 15x cheaper and fast enough for this task. The quality difference is negligible for structured analysis.

**Why truncate to 8000 chars?**
Research papers average 40,000+ characters. Sending the full paper in every agent's context window would cost ~$0.15 per analysis and slow responses significantly. 8000 chars captures abstract, methodology, and results — the most important sections.

**Why 4 agents specifically?**
Reader + Critic + Implementer covers the three things you need from any paper: what it says, whether to trust it, and whether to build it. Summariser synthesises without adding new information. More agents would add noise without adding value.

---

## 👤 Built by

**Chandrashekar Garigapati**

MS Data Science — SUNY Albany,

BS Computer Science — SRM University

[![GitHub](https://img.shields.io/badge/GitHub-ChandraShekar0209-181717?style=flat&logo=github)](https://github.com/ChandraShekar0209)
