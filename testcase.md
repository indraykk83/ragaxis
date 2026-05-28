# RAGAxis Test Cases

## Overview
Complete test suite to validate RAGAxis functionality across rule-based, LLM, commands, and diagram generation.

---

## Setup
```bash
cd ragaxis
set OPENAI_API_KEY=gsk_your_key
set OPENAI_BASE_URL=https://api.groq.com/openai/v1
python chatbot.py
```

---

## Test Cases

### **Category 1: Rule-Based Answers (No LLM)**
These should return instant answers without calling Groq.

| # | Input | Expected Output | Status |
|---|---|---|---|
| 1.1 | `hello` | Greeting response | ☐ |
| 1.2 | `what is rag` | RAG explanation from rule engine | ☐ |
| 1.3 | `architecture pillars` | List all 6 pillars (Scalability, Performance, Security, Reliability, Operational Excellence, Cost) | ☐ |
| 1.4 | `chunking strategies` | Explain chunk sizes and when to use each | ☐ |
| 1.5 | `vector databases` | List FAISS, Chroma, Qdrant, Weaviate, Milvus, pgvector, Pinecone comparison | ☐ |
| 1.6 | `cost calculator` | Show token pricing and cost optimization strategies | ☐ |
| 1.7 | `security architecture` | PII scrubbing, prompt injection guards, on-prem requirements | ☐ |
| 1.8 | `orchestrators` | LangGraph, CrewAI, AutoGen, Haystack comparison | ☐ |
| 1.9 | `what happens with no answer` | 3-level cascade fallback explanation | ☐ |
| 1.10 | `help` | Full command list displayed | ☐ |

**Expected Behavior**: All should complete in **<500ms** with no LLM API call.

---

### **Category 2: LLM Fallback (Groq)**
These should call Groq for answers not covered by rule engine.

| # | Input | Expected Output | Status |
|---|---|---|---|
| 2.1 | `what is price elasticity` | LLM answer (not in rule engine) | ☐ |
| 2.2 | `explain machine learning` | LLM answer (not in rule engine) | ☐ |
| 2.3 | `what is quantum computing` | LLM answer (not in rule engine) | ☐ |
| 2.4 | `tell me a joke about AI` | LLM creative response | ☐ |

**Expected Behavior**: Response should show `[● Llama 3.1 (Groq)]` and take **1-3 seconds**.

---

### **Category 3: Commands**

#### `/axes`
| # | Command | Expected Output | Status |
|---|---|---|---|
| 3.1 | `/axes` | Show all 8 axes with options (intent, complexity, domain, etc.) | ☐ |

#### `/layers`
| # | Command | Expected Output | Status |
|---|---|---|---|
| 3.2 | `/layers` | Show L0-L7 with descriptions | ☐ |

#### `/llms`
| # | Command | Expected Output | Status |
|---|---|---|---|
| 3.3 | `/llms` | List free LLM options (Llama, Mistral, Gemma, etc.) | ☐ |

#### `/classify`
| # | Command | Expected Output | Status |
|---|---|---|---|
| 3.4 | `/classify` | Prompt for query, then show 8-axis classification | ☐ |
| 3.5 | `/classify` → `Analyze Q3 revenue by region` | Output classification + routing decision (should be Supervisor/Analysis) | ☐ |

#### `/blueprint`
| # | Command | Expected Output | Status |
|---|---|---|---|
| 3.6 | `/blueprint` | 5-question wizard starts | ☐ |
| 3.7 | Answer all 5 questions (AWS, Confidential, High scale, Enterprise budget) | `blueprint/projectname_blueprint.md` created in ~5-10 seconds | ☐ |
| 3.8 | Verify blueprint file | File exists with 7 layers (L0-L7) + code blocks | ☐ |

#### `/stack`
| # | Command | Expected Output | Status |
|---|---|---|---|
| 3.9 | `/stack` | 7-question technology advisor wizard starts | ☐ |
| 3.10 | Answer all 7 questions | Technology recommendations provided | ☐ |

#### `/debug`
| # | Command | Expected Output | Status |
|---|---|---|---|
| 3.11 | `/debug` | Toggle ON, then ask a question | 8-axis classification shown with answer | ☐ |
| 3.12 | `/debug` again | Toggle OFF, confirm no 8-axis shown | ☐ |

#### `/history`
| # | Command | Expected Output | Status |
|---|---|---|---|
| 3.13 | Ask 2-3 questions, then `/history` | All previous messages shown in order | ☐ |

#### `/clear`
| # | Command | Expected Output | Status |
|---|---|---|---|
| 3.14 | `/clear` | History cleared, confirmation message | ☐ |
| 3.15 | Ask question after clear | Works normally (no cached messages) | ☐ |

#### `/exit`
| # | Command | Expected Output | Status |
|---|---|---|---|
| 3.16 | `/exit` | Chatbot exits cleanly | ☐ |

---

### **Category 4: Diagram Generation**

#### Via `/classify`
| # | Input | Expected Output | Status |
|---|---|---|---|
| 4.1 | `/classify` → `What is price elasticity?` | `output/query_01.puml` file created | ☐ |
| 4.2 | Open generated .puml in VS Code | PlantUML preview shows colour-coded diagram | ☐ |
| 4.3 | Diagram shows correct routing (RAG for knowledge retrieval) | Cyan highlighting on RAG path | ☐ |

#### Via CLI (main.py)
| # | Command | Expected Output | Status |
|---|---|---|---|
| 4.4 | `python main.py "What is price elasticity?"` | `output/query_02.puml` created + terminal output | ☐ |
| 4.5 | `python main.py "Fix this Python error" "Analyze revenue trends"` | `query_03.puml` and `query_04.puml` created | ☐ |

---

### **Category 5: Multi-Turn Conversation**

| # | Conversation Flow | Expected Output | Status |
|---|---|---|---|
| 5.1 | Q1: `what is RAG?` | Rule engine answer | ☐ |
| 5.2 | Q2: `tell me more` | LLM uses context + rule engine answer | ☐ |
| 5.3 | `/history` | Both messages visible in order | ☐ |
| 5.4 | Q3: `how to implement it?` | LLM with conversation context | ☐ |

---

### **Category 6: Error Handling**

| # | Input | Expected Output | Status |
|---|---|---|---|
| 6.1 | Invalid command `/xyz` | "Unknown command" message | ☐ |
| 6.2 | Empty input (just Enter) | No crash, prompt for next input | ☐ |
| 6.3 | Very long query (500 chars) | Processes without error | ☐ |
| 6.4 | Special characters `@#$%` | No crash, processes normally | ☐ |

---

### **Category 7: Performance**

| # | Test | Expected Performance | Status |
|---|---|---|---|
| 7.1 | Rule engine answer | <500ms | ☐ |
| 7.2 | LLM answer (Groq) | 1-3 seconds | ☐ |
| 7.3 | `/blueprint` complete flow | 5-10 seconds | ☐ |
| 7.4 | Diagram generation (`/classify`) | <1 second | ☐ |

---

### **Category 8: Blueprint Quality**

After running `/blueprint` with these inputs:
- Project: TestProject
- Deployment: AWS
- Sensitivity: Confidential
- Scale: High
- Budget: Enterprise

| # | Check | Expected | Status |
|---|---|---|---|
| 8.1 | File created | `blueprint/testproject_blueprint.md` | ☐ |
| 8.2 | File size | > 15KB (comprehensive content) | ☐ |
| 8.3 | Contains all 7 layers | L0-L7 sections present | ☐ |
| 8.4 | Contains LLM recommendation | Groq + fallback specified | ☐ |
| 8.5 | Contains vector DB recommendation | FAISS or Qdrant for high scale | ☐ |
| 8.6 | Contains security guidance | PII scrubbing, guardrails, on-prem mention | ☐ |
| 8.7 | Contains code blocks | Implementation examples in L1-L7 | ☐ |

---

## Test Execution Log

### Run 1: [DATE/TIME]
```
Start: python chatbot.py
Tests: 1.1 - 3.16
Results:
  - Passed: ___/___
  - Failed: ___
  - Blocked: ___
Notes:
```

### Run 2: [DATE/TIME]
```
Tests: 4.1 - 7.4
Results:
  - Passed: ___/___
  - Failed: ___
Notes:
```

---

## Known Issues / Notes

| Issue | Status | Notes |
|---|---|---|
| Groq API 401 (old key) | ✓ Resolved | Updated to new API key |
| OLLAMA_MODEL undefined | ✓ Resolved | Re-added in chatbot.py |
| Wrong LLM model for Groq | ✓ Resolved | Dynamic model selection added |

---

## Sign-Off

- **Tester**: 
- **Date**: 
- **Overall Status**: ☐ PASS  ☐ FAIL  ☐ BLOCKED
- **Notes**: 
