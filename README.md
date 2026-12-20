# Bridge-It — Contextual Study Companion

Bridge-It is a context-aware AI study companion that connects a learner's profile, goals, and course material to every answer. It is designed to make educational AI more personal, explainable, and useful than a generic chatbot.

## What it does

- Creates a learner profile with role, goal, current screen, and course.
- Remembers learner context locally between sessions.
- Retrieves relevant course knowledge using semantic search.
- Accepts `.txt`, `.md`, and `.pdf` course material.
- Produces concise, learner-facing answers without exposing internal model metadata.
- Shows the course-material snippets used for an answer when requested.
- Includes a terminal interface and a Streamlit web application.

## Product identity

**Name:** Bridge-It  
**Descriptor:** Contextual Study Companion  
**Tagline:** *Connect your goals to clearer learning.*

Bridge-It “bridges” the gap between a student's current context and the next useful learning action. The context graph stores structured learner information, while the vector store finds relevant unstructured course knowledge.

## How it works

1. A learner creates or resumes a profile.
2. Bridge-It retrieves the learner's relevant context.
3. Course material is searched for useful knowledge.
4. The language model generates a concise answer grounded in both sources.
5. The conversation is saved locally for continuity.

## Architecture

| File | Responsibility |
| --- | --- |
| `bridge_it_web.py` | Streamlit onboarding, profile management, document upload, and chat UI |
| `bridge_it_core.py` | Shared application service and orchestration |
| `graph_store.py` | Context graph and local JSON persistence |
| `vector_store.py` | Gemini embeddings and FAISS semantic search |
| `llm.py` | Gemini response generation and response cleaning |
| `app.py` | Original terminal interface |
| `baseline.py` | Optional generic-answer comparison |

## Run locally

### 1. Configure the API key

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Start the web application

```bash
streamlit run bridge_it_web.py
```

Open [http://localhost:8501](http://localhost:8501).

### 4. Use the application

1. Create or resume a learner profile in the sidebar.
2. Upload optional course material.
3. Ask a question in the chat.
4. Open **Course material used** to see the relevant source snippets.

The original terminal version is still available:

```bash
python app.py
```

## Local storage

The web demo stores graph and knowledge snapshots in the local `data/` directory. This is appropriate for a prototype and single-user demo. Production deployment should use a database, authentication, tenant isolation, and a managed vector store.

## Roadmap

- Add source filenames and page-level citations.
- Add persistent user authentication and multi-user isolation.
- Add evaluation metrics for answer quality and retrieval accuracy.
- Add progress tracking, study plans, and learning recommendations.
- Add a production API and hosted database.

## License

MIT
