import json
import os
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv

from baseline import baseline_response
from graph_store import ContextGraph
from llm import generate_response
from vector_store import SimpleVectorStore

load_dotenv()


class BridgeItAssistant:
    """Application service shared by the CLI and web interfaces."""

    def __init__(self, data_dir: str = "data"):
        if not os.getenv("GOOGLE_API_KEY"):
            raise RuntimeError("GOOGLE_API_KEY is missing. Add it to .env before starting Bridge-It.")

        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.graph = ContextGraph()
        self.vector_store = SimpleVectorStore()
        self.knowledge_path = self.data_dir / "knowledge.json"
        self.graph_path = self.data_dir / "context_graph.json"
        self._load()

        if not self.vector_store.texts:
            self.add_knowledge(
                "Assignments require regression, classification, and evaluation.",
                persist=False,
            )
            self.add_knowledge(
                "Students should review lectures, datasets, and deadlines.",
                persist=False,
            )
            self._save_knowledge()

    def _load(self):
        if self.graph_path.exists():
            self.graph.load(str(self.graph_path))
        if self.knowledge_path.exists():
            with open(self.knowledge_path, encoding="utf-8") as file:
                self.vector_store.add_texts(json.load(file))

    def _save_graph(self):
        self.graph.save(str(self.graph_path))

    def _save_knowledge(self):
        with open(self.knowledge_path, "w", encoding="utf-8") as file:
            json.dump(self.vector_store.texts, file, ensure_ascii=False, indent=2)

    def add_knowledge(self, text: str, persist: bool = True):
        self.vector_store.add_text(text)
        if persist:
            self._save_knowledge()

    def create_user(self, user_id: str, name: str, role: str, goal: str, screen: str, course: str):
        user_id = user_id.strip()
        if not user_id:
            raise ValueError("User ID is required.")
        if self.graph.node_exists(user_id):
            self.graph.graph.nodes[user_id].update(name=name.strip())
            for _, target, edge_data in self.graph.graph.out_edges(user_id, data=True):
                relation = edge_data.get("relation")
                if relation == "HAS_ROLE":
                    self.graph.graph.nodes[target]["value"] = role.strip()
                elif relation == "WORKING_ON":
                    self.graph.graph.nodes[target]["title"] = goal.strip()
                elif relation == "CURRENT_SCREEN":
                    self.graph.graph.nodes[target]["name"] = screen.strip()
        else:
            self.graph.add_node(user_id, "User", name=name.strip())
            role_id = f"role_{uuid4()}"
            goal_id = f"goal_{uuid4()}"
            screen_id = f"screen_{uuid4()}"
            course_id = f"course_{uuid4()}"
            self.graph.add_node(role_id, "Role", value=role.strip())
            self.graph.add_node(goal_id, "Goal", title=goal.strip())
            self.graph.add_node(screen_id, "Screen", name=screen.strip())
            self.graph.add_node(course_id, "Course", name=course.strip())
            self.graph.add_edge(user_id, role_id, "HAS_ROLE")
            self.graph.add_edge(user_id, goal_id, "WORKING_ON")
            self.graph.add_edge(user_id, screen_id, "CURRENT_SCREEN")
            self.graph.add_edge(goal_id, course_id, "RELATED_TO")
        if self.graph.node_exists(user_id):
            for goal_node, course_node, edge_data in self.graph.graph.edges(data=True):
                if goal_node == user_id:
                    continue
                if edge_data.get("relation") == "RELATED_TO" and self.graph.graph.nodes[goal_node].get("type") == "Goal":
                    incoming = list(self.graph.graph.predecessors(goal_node))
                    if user_id in incoming:
                        self.graph.graph.nodes[course_node]["name"] = course.strip()
            self._save_graph()
        return user_id

    def has_user(self, user_id: str) -> bool:
        return bool(user_id and self.graph.node_exists(user_id.strip()))

    def get_user_profile(self, user_id: str):
        if not self.has_user(user_id):
            return None
        node = self.graph.graph.nodes[user_id.strip()]
        return {"user_id": user_id.strip(), **node}

    def ask(self, user_id: str, user_message: str, include_baseline: bool = True):
        context = self.graph.get_user_context_subgraph(user_id)
        retrieved_docs = self.vector_store.search(user_message)
        prompt = f"""
You are Bridge-It, a transparent contextual study companion.
Use the learner context and relevant knowledge to give a concise, actionable answer.
Do not invent facts that are not present in the knowledge or context.
Return only the final answer for the learner. Never mention prompts, models, tools,
retrieval, internal graphs, technical errors, or hidden reasoning. Use short paragraphs
and bullets when helpful. Do not return JSON unless the learner asks for it.

Learner context:
{context}

Relevant knowledge:
{retrieved_docs}

Learner question:
{user_message}
"""
        response = generate_response(prompt)
        message_id = f"message_{uuid4()}"
        response_id = f"response_{uuid4()}"
        self.graph.add_node(message_id, "Message", text=user_message)
        self.graph.add_node(response_id, "Response", text=response)
        self.graph.add_edge(user_id, message_id, "SENT")
        self.graph.add_edge(message_id, response_id, "GENERATED")
        self._save_graph()

        result = {
            "response": response,
            "context": context,
            "sources": retrieved_docs,
        }
        if include_baseline:
            result["baseline"] = baseline_response(user_message)
        return result
