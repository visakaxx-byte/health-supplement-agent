# Health Supplement Customer Support Agent

Multi-agent customer support system for NutriWell Health Supplements, built with LangGraph and DeepSeek API.

## 🎯 Project Overview

This is a portfolio project demonstrating a production-ready multi-agent architecture for e-commerce customer support. The system uses LangGraph for agent orchestration and DeepSeek API for language model capabilities.

### Key Features

- **Multi-Agent Architecture**: Primary assistant routing to 4 specialized sub-agents
- **Product Search & Recommendations**: Semantic search using Qdrant vector database
- **Order Management**: Check status, modify, and cancel orders
- **Compliance Verification**: Verify health claims and regulatory compliance
- **Membership Management**: Handle loyalty programs and benefits
- **RAG (Retrieval-Augmented Generation)**: FAQ and policy lookup
- **Human-in-the-Loop**: Sensitive operations require approval


## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Primary Assistant                        │
│  (Routes to specialized assistants based on user intent)    │
└────────┬────────────┬────────────┬────────────┬─────────────┘
         │            │            │            │
    ┌────▼───┐   ┌───▼────┐  ┌────▼────┐  ┌────▼─────┐
    │Product │   │ Order  │  │Complian-│  │Membership│
    │Assist. │   │Assist. │  │ce Assist│  │ Assist.  │
    └────────┘   └────────┘  └─────────┘  └──────────┘
```

### Agent Responsibilities

1. **Primary Assistant**: Entry point, routes to specialized assistants
2. **Product Assistant**: Product search, recommendations, details
3. **Order Assistant**: Order status, modifications, cancellations
4. **Compliance Assistant**: Health claim verification, regulatory checks
5. **Membership Assistant**: Loyalty points, benefits, tier management

## 🛠️ Tech Stack

- **LangGraph**: Agent orchestration and state management
- **DeepSeek API**: Language model (OpenAI-compatible)
- **Qdrant**: Vector database for semantic search
- **SQLite**: Structured data storage
- **LangChain**: Tool integration and message handling
- **Docker**: Containerized deployment


## 📦 Installation

### Prerequisites

- Python 3.9+
- Docker & Docker Compose
- DeepSeek API key

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd health-supplement-agent
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .dev.env.example .dev.env
# Edit .dev.env with your DeepSeek API key
```

4. Start services:
```bash
docker-compose up -d
```

5. Check Qdrant service:
```bash
# Quick check
bash scripts/check_qdrant.sh

# Or detailed check
python3 scripts/check_qdrant.py
```

6. Initialize database:
```bash
python scripts/init_db.py
```

7. Initialize vector database:
```bash
python vectorizer/app/main.py
```

## 🚀 Usage

### Launch Web UI (Recommended)

**Option 1: Streamlit (Recommended for local development)**

```bash
# Install Streamlit
pip3 install streamlit

# Launch UI
python3 -m streamlit run app_streamlit.py --server.headless=true
```

Access at: http://localhost:8501

**Option 2: Gradio (For server deployment)**

```bash
# Install Gradio
pip3 install gradio

# Launch with share link
GRADIO_SHARE=true python3 app.py
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for server deployment instructions.

### Run Tests

```bash
# Debug test (step-by-step execution)
python test_debug.py

# Full workflow tests
python test_full_workflow.py
```

### Example Queries

**Product Search:**
```
User: "I need supplements for better sleep quality"
→ Routes to Product Assistant
→ Searches products
→ Returns Magnesium Glycinate with details
```

**FAQ Query:**
```
User: "What is your return policy?"
→ Primary Assistant uses search_faq
→ Returns 30-day money-back guarantee details
```

**Order Status:**
```
User: "Check my order status for order #12345"
→ Routes to Order Assistant
→ Queries database
→ Returns order details
```

## 🔧 Key Implementation Details

### CompleteOrEscalate Pattern

Sub-agents use `CompleteOrEscalate` to return control to the primary assistant:

```python
class CompleteOrEscalate(BaseModel):
    """Signal that sub-agent has completed its task."""
    cancel: bool = True
    reason: str
```

### Tool Call Limiting

Product assistant has built-in loop prevention:

```python
class ProductAssistant(Assistant):
    def __call__(self, state: State, config: Optional[RunnableConfig] = None):
        tool_call_count = count_tool_calls(state)
        if tool_call_count >= 4:
            return force_complete()
        return super().__call__(state, config)
```

### DeepSeek API Compatibility

Fixed message validation by ensuring every tool_call has a corresponding ToolMessage:

```python
def handle_product_complete(state: State) -> dict:
    """Create ToolMessage for CompleteOrEscalate."""
    tool_calls = state["messages"][-1].tool_calls
    complete_call = next(tc for tc in tool_calls
                        if tc["name"] == CompleteOrEscalate.__name__)
    return {
        "messages": [
            ToolMessage(
                content="Product assistant has completed the task.",
                tool_call_id=complete_call["id"],
            )
        ]
    }
```

## 📊 Database Schema

### Products Table
```sql
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    ingredients TEXT NOT NULL,
    benefits TEXT NOT NULL,
    dosage TEXT,
    warnings TEXT,
    price REAL NOT NULL,
    stock_status TEXT NOT NULL,
    description TEXT NOT NULL
)
```

### Orders Table
```sql
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    status TEXT NOT NULL,
    order_date TEXT NOT NULL,
    total_amount REAL NOT NULL
)
```

## 🐛 Troubleshooting

### Common Issues

**1. Qdrant connection failed**
```bash
# Check if Qdrant is running
docker ps | grep qdrant

# Restart Qdrant
docker-compose restart qdrant
```

**2. Database not found**
```bash
# Reinitialize database
python scripts/init_db.py
```

**3. Agent infinite loop**
- Tool call limiting is implemented in ProductAssistant
- Max 4 tool calls before forced completion

## 📝 Development Notes

### Key Fixes Applied

1. **Database path mismatch**: Updated settings.py to use correct database
2. **Missing schema fields**: Added dosage and warnings to products table
3. **Agent infinite loop**: Implemented tool call counting and forced completion
4. **DeepSeek API validation**: Added CompleteOrEscalate handler nodes
5. **Temperature tuning**: Lowered from 1.0 to 0.3 for deterministic behavior

### Testing Strategy

- `test_debug.py`: Step-by-step execution trace
- `test_full_workflow.py`: End-to-end integration tests
- Manual testing with various query types

## 🔧 Troubleshooting

### Qdrant Service Issues

If you encounter Qdrant connection errors:

1. **Check service status**:
```bash
bash scripts/check_qdrant.sh
```

2. **Restart Qdrant**:
```bash
docker-compose restart qdrant
```

3. **View logs**:
```bash
docker-compose logs qdrant --tail 50
```

4. **Common issues**:
   - **Container not running**: `docker-compose up -d qdrant`
   - **Port conflict**: Check if port 6333 is already in use
   - **Data corruption**: Remove volume and reinitialize: `docker-compose down -v && docker-compose up -d`

### LangSmith Warnings

LangSmith tracing is optional. To disable warnings, comment out in `.dev.env`:
```bash
# LANGCHAIN_TRACING_V2="true"
```

### OpenSSL Warnings

Non-blocking warning about LibreSSL vs OpenSSL. Can be safely ignored or fix by upgrading Python/urllib3.

## 🔮 Future Enhancements

- [ ] Add streaming responses
- [ ] Implement conversation memory
- [ ] Add more product categories
- [ ] Integrate payment processing
- [ ] Add email notifications
- [ ] Implement A/B testing framework
- [ ] Add analytics dashboard

## 📄 License

MIT License

## 👤 Author

Portfolio project for AI Agent Engineer position application.

---

**Note**: This is a demonstration project. DeepSeek API key and production credentials should be properly secured in a real deployment.
