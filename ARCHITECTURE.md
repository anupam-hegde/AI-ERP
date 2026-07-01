# 🏗️ AI School ERP Assistant - System Architecture

This document provides a detailed technical overview of the system architecture, data flow patterns, agentic reasoning loops, and design decisions behind the **AI School ERP Assistant v2.0**.

---

## 📌 System Topology

The microservice is built using a clean, layered architecture that decouples API routing, agentic decision-making, tools execution, database access, and cross-cutting utility functions.

```mermaid
graph TD
    User([👤 User / Front-end]) -->|POST /chat| API[🌐 FastAPI Endpoint Layer]
    API -->|Log Transaction| MW[📝 Logging Middleware / app.log]
    API -->|Forward Payload| Agent[🤖 ERPAgent]
    
    subgraph Agentic Reasoning Loop
        Agent <-->|Context & Turn History| Mem[(🧠 Conversation Memory)]
        Agent <-->|Tool Definitions & Choice| LLM{🌩️ LLM Provider<br/>Gemini / Groq / OpenAI / Ollama}
        LLM -.->|No Key / API Error Fallback| FB[🛡️ Offline Fallback Router]
        Agent <-->|Execute Selected Tool| Tools[🛠️ ERP Tools Layer]
    end

    subgraph Clean Service Layer
        Tools <-->|Validate Student & Helper Utils| Utils[🔧 app.utils.helpers]
        Tools <-->|Decoupled SQL Queries| Service[📦 app.services.erp_service]
    end

    Service <-->|Read / Write| DB[(💾 SQLite Database<br/>mock_data/school_erp.db)]
    Service -.->|Sync JSON Exports| JSON[📁 JSON Data Files]
```

---

## 🔄 End-to-End Sequence Flow

The diagram below illustrates the lifecycle of a user transaction, showing how the system determines whether to run a tool, how it queries the database, and how memory is persisted across turns.

```mermaid
sequenceDiagram
    autonumber
    actor User as User / API Client
    participant API as FastAPI Router (endpoints.py)
    participant Agent as ERPAgent (erp_agent.py)
    participant LLM as LLM Provider / Fallback Engine
    participant Tools as ERP Tools (erp_tools.py)
    participant DB as SQLite DB (school_erp.db)
    participant Mem as Memory (conversation_memory.py)

    User->>API: POST /chat { message, student_id }
    API->>Mem: Fetch recent turn history
    Mem-->>API: List of previous messages
    API->>Agent: Execute reasoning loop
    Note over Agent: Add user query to plan
    
    rect rgb(240, 243, 255)
        Note over Agent, LLM: Tool-Calling Reasoning Loop (Max 5 Iterations)
        Agent->>LLM: Send system prompt + history + tools schema
        LLM-->>Agent: Suggest Tool Call (e.g. get_attendance_summary)
        Agent->>Tools: Invoke Tool with student_id & args
        Tools->>DB: Execute SQL query
        DB-->>Tools: Raw SQLite data rows
        Tools-->>Agent: JSON-formatted Tool Output
    end
    
    Agent->>LLM: Send final output context
    LLM-->>Agent: Synthesize final Natural Language Response
    
    Agent->>Mem: Persist user & assistant turns
    Agent-->>API: Return ERPResponse (intent, response, status, plan)
    API->>DB: Log transaction to chat_history table
    API-->>User: HTTP 200 { intent, response, status, plan }
```

---

## 📁 Codebase Layering & Components

### 1. API Gateway & Middleware Layer
* **[app/main.py](file:///c:/Users/anupa/Desktop/AI%20ERP/app/main.py)**: The entry point of the FastAPI application. Includes global exception handlers (turning unhandled runtime errors into valid JSON schema errors) and a custom logging middleware that outputs structured JSON telemetry for every request to `logs/app.log`.
* **[app/api/endpoints.py](file:///c:/Users/anupa/Desktop/AI%20ERP/app/api/endpoints.py)**: Exposes standard routes (`POST /chat`, `GET /chat/history`) and handles database persistence of chat audit histories.

### 2. Agentic Reasoning Layer (`app/agents/`)
* **[app/agents/erp_agent.py](file:///c:/Users/anupa/Desktop/AI%20ERP/app/agents/erp_agent.py)**: Instantiates OpenAI-compatible async clients based on the active provider (`Gemini`, `Groq`, `OpenAI`, or `Ollama`). Manages the tool-execution loop (intercepting suggested function calls, executing them, and feeding outcomes back into the context window).

### 3. ERP Tools Layer (`app/tools/`)
* **[app/tools/erp_tools.py](file:///c:/Users/anupa/Desktop/AI%20ERP/app/tools/erp_tools.py)**: Declares the Python functions exposed as tools to the LLM. Performs input parameter conditioning and delegates DB actions to the service layer.

### 4. Service Layer (`app/services/`)
* **[app/services/erp_service.py](file:///c:/Users/anupa/Desktop/AI%20ERP/app/services/erp_service.py)**: Completely decouples SQL queries from the tools layer. Prepares and runs parameterized queries against the SQLite database, preventing SQL injection and formatting outcomes into standard Python dictionaries.

### 5. Utility Layer (`app/utils/`)
* **[app/utils/helpers.py](file:///c:/Users/anupa/Desktop/AI%20ERP/app/utils/helpers.py)**: Cross-cutting utilities including:
  * Student validation (raising clear exceptions for non-existent students).
  * Date/Time parser (resolving strings like *"today"* or *"tomorrow"* to correct weekday schedules).
  * Academic Health Indexes & Grading metrics.

---

## 🛡️ Critical Design Patterns

### 1. Intelligent Offline Fallback Engine
To prevent system downtime due to missing API keys, internet loss, or LLM rate limits, the agent implements an **Offline Fallback Semantic Router**:
* **Keyword Detection**: Inspects queries for specific trigger words (e.g., *"study plan"*, *"timetable"*, *"fee"*, *"marks"*).
* **Direct Execution**: Bypasses LLM completion entirely, executing matching Python tools directly with default args.
* **Structured Response Wrapping**: Re-constructs a valid response conforming exactly to the expected JSON schema (complete with a generated mock agentic `plan`).

### 2. Thread-Safe Conversation Memory
The memory component uses a thread-safe `deque` structure:
* Maintains a sliding window (limit 4 turns) of context.
* Formats history records explicitly into `user`/`assistant` roles to ensure correct LLM dialog ingestion.

### 3. Automatic JSON Synchronization
The database initialization script `mock_data/init_db.py` contains a post-initialization trigger that extracts all SQLite tables and dumps them to mirrored `.json` files. This ensures the project remains perfectly synced between relational SQL and flat-file formats.
