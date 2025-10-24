"""Reusable agent implementations for AI-powered agentic workflows.

This module provides a comprehensive set of lightweight agent classes designed for
use in agentic workflows. Each agent wraps calls to an LLM provider (OpenAI) and
is implemented defensively to support both online and offline usage patterns.

The agents are designed to be:
- Modular and reusable across different workflows
- Testable with both real API calls and simulated responses
- Extensible for custom implementations
- Compatible with both modern and legacy OpenAI API clients

Classes:
    BaseAgent: Core utilities for OpenAI client initialization and common operations
    DirectPromptAgent: Simple direct prompt-to-response agent
    AugmentedPromptAgent: Agent with configurable persona/role
    KnowledgeAugmentedPromptAgent: Agent that uses specific knowledge instead of general knowledge
    RAGKnowledgePromptAgent: Retrieval-Augmented Generation agent with document store
    EvaluationAgent: Agent that evaluates and refines responses from other agents
    RoutingAgent: Agent that routes prompts to appropriate specialized agents
    ActionPlanningAgent: Agent that decomposes high-level goals into actionable steps

Example:
    Basic usage of a DirectPromptAgent:
        >>> agent = DirectPromptAgent(openai_api_key="your-key")
        >>> response = agent.respond("What is the capital of France?")
        >>> print(response)
        "Paris"

    Using an AugmentedPromptAgent with persona:
        >>> agent = AugmentedPromptAgent(
        ...     persona="You are a helpful math tutor",
        ...     openai_api_key="your-key"
        ... )
        >>> response = agent.respond("What is 2+2?")
        >>> print(response)
        "As your math tutor, I can help you with that. 2+2 equals 4."

Note:
    This implementation follows the Phase 1 project specifications and is designed
    to be easy to test, extend, and integrate into larger agentic workflows.
"""

from __future__ import annotations

import math
import os
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

try:
    # Try the newer OpenAI python package API surface
    from openai import OpenAI  # type: ignore

    _HAS_OPENAI_NEW = True
except ImportError:
    OpenAI = None  # type: ignore
    _HAS_OPENAI_NEW = False

try:
    import openai as openai_legacy  # type: ignore

    _HAS_OPENAI_LEGACY = True
except ImportError:
    openai_legacy = None  # type: ignore
    _HAS_OPENAI_LEGACY = False


def _cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    """Compute cosine similarity between two vectors.

    Args:
        a: First vector as a sequence of floats
        b: Second vector as a sequence of floats

    Returns:
        Cosine similarity score between 0 and 1

    Raises:
        ValueError: If vectors have different lengths

    Example:
        >>> _cosine_similarity([1, 0, 0], [1, 0, 0])
        1.0
        >>> _cosine_similarity([1, 0, 0], [0, 1, 0])
        0.0
    """
    if len(a) != len(b):
        raise ValueError("Vectors must be same length for cosine similarity")

    dot_product = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (norm_a * norm_b)


class BaseAgent:
    """Base class providing common utilities for all agent implementations.

    This class handles OpenAI client initialization for both modern and legacy
    API versions, and provides helper methods for chat completions and embeddings.
    It's designed to work defensively, supporting both online and offline usage.

    Attributes:
        _key: OpenAI API key
        _client: OpenAI client instance (modern or legacy)
        _legacy: Boolean indicating if legacy client is being used

    Example:
        >>> agent = BaseAgent(openai_api_key="your-key")
        >>> # Client is automatically initialized
        >>> response = agent._chat([{"role": "user", "content": "Hello"}])
    """

    def __init__(
        self, openai_api_key: Optional[str] = None, client: Optional[Any] = None
    ) -> None:
        """Initialize the base agent with OpenAI client.

        Args:
            openai_api_key: OpenAI API key. If None, will try to get from OPENAI_API_KEY env var
            client: Pre-initialized OpenAI client. If None, will create one automatically

        Note:
            The client initialization follows this priority:
            1. Use provided client if available
            2. Try modern OpenAI client (from openai import OpenAI)
            3. Fall back to legacy client (import openai)
        """
        self._key = openai_api_key or os.getenv("OPENAI_API_KEY")
        self._client = client
        self._legacy = False

        if self._client is None:
            if _HAS_OPENAI_NEW and OpenAI is not None:
                # Modern client
                try:
                    self._client = OpenAI(api_key=self._key)
                    self._legacy = False
                except Exception:
                    self._client = None

            if (
                self._client is None
                and _HAS_OPENAI_LEGACY
                and openai_legacy is not None
            ):
                # Legacy client fallback
                openai_legacy.api_key = self._key
                self._client = openai_legacy
                self._legacy = True

    @property
    def client(self) -> Any:
        """Get the OpenAI client instance.

        Returns:
            The initialized OpenAI client (modern or legacy)

        Raises:
            RuntimeError: If no client is available and OPENAI_API_KEY is not set
        """
        if self._client is None:
            raise RuntimeError(
                "No OpenAI client available. Install 'openai' package and set OPENAI_API_KEY"
            )
        return self._client

    def _chat(
        self,
        messages: List[Dict[str, str]],
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.7,
    ) -> str:
        """Send a chat completion request to OpenAI.

        This method works with both modern and legacy OpenAI clients, automatically
        handling the different response formats.

        Args:
            messages: List of message dictionaries with 'role' and 'content' keys
            model: OpenAI model to use (default: gpt-3.5-turbo)
            temperature: Sampling temperature (0.0 to 1.0, default: 0.7)

        Returns:
            The text content of the model's response

        Raises:
            RuntimeError: If no client is available
            Exception: If the API call fails

        Example:
            >>> messages = [{"role": "user", "content": "Hello"}]
            >>> response = agent._chat(messages)
            >>> print(response)
            "Hello! How can I help you today?"
        """
        client = self.client

        if not self._legacy and hasattr(client, "chat"):
            # Modern OpenAI client
            response = client.chat.completions.create(
                model=model, messages=messages, temperature=temperature
            )
            # Handle different response formats
            try:
                return response.choices[0].message.content
            except AttributeError:
                # Sometimes response is dict-like
                return response["choices"][0]["message"]["content"]
        else:
            # Legacy openai client
            response = client.ChatCompletion.create(
                model=model, messages=messages, temperature=temperature
            )
            return response["choices"][0]["message"]["content"]

    def _embed(
        self, texts: Sequence[str], model: str = "text-embedding-3-large"
    ) -> List[List[float]]:
        """Generate embeddings for a sequence of texts.

        Args:
            texts: Sequence of text strings to embed
            model: Embedding model to use (default: text-embedding-3-large)

        Returns:
            List of embedding vectors (each vector is a list of floats)

        Raises:
            RuntimeError: If no client is available
            Exception: If the API call fails

        Example:
            >>> texts = ["Hello world", "Goodbye world"]
            >>> embeddings = agent._embed(texts)
            >>> print(len(embeddings))  # 2
            >>> print(len(embeddings[0]))  # 3072 (for text-embedding-3-large)
        """
        client = self.client

        if not self._legacy and hasattr(client, "embeddings"):
            response = client.embeddings.create(model=model, input=list(texts))
            return [embedding.embedding for embedding in response.data]
        else:
            response = client.Embedding.create(model=model, input=list(texts))
            return [embedding["embedding"] for embedding in response["data"]]


class DirectPromptAgent(BaseAgent):
    """Agent that forwards user prompts directly to the LLM without additional context.

    This is the simplest agent implementation, providing a direct interface to the
    language model without any persona, system prompts, or additional context.

    Attributes:
        Inherits all attributes from BaseAgent

    Example:
        >>> agent = DirectPromptAgent(openai_api_key="your-key")
        >>> response = agent.respond("What is the capital of France?")
        >>> print(response)
        "The capital of France is Paris."
    """

    def respond(
        self, prompt: str, model: str = "gpt-3.5-turbo", temperature: float = 0.7
    ) -> str:
        """Send a prompt directly to the LLM and return the response.

        Args:
            prompt: The user's input prompt
            model: OpenAI model to use (default: gpt-3.5-turbo)
            temperature: Sampling temperature (0.0 to 1.0, default: 0.7)

        Returns:
            The LLM's response as a string

        Example:
            >>> agent = DirectPromptAgent()
            >>> response = agent.respond("Explain quantum computing")
            >>> print(response)
            "Quantum computing is a type of computation that uses quantum..."
        """
        messages = [{"role": "user", "content": prompt}]
        return self._chat(messages=messages, model=model, temperature=temperature)


class AugmentedPromptAgent(BaseAgent):
    """Agent that applies a predefined persona to influence response style and behavior.

    This agent enhances the basic prompt-response pattern by including a system
    message that defines a specific persona or role for the AI to adopt.

    Attributes:
        persona: The persona/role description for the agent

    Example:
        >>> agent = AugmentedPromptAgent(
        ...     persona="You are a helpful math tutor",
        ...     openai_api_key="your-key"
        ... )
        >>> response = agent.respond("What is 2+2?")
        >>> print(response)
        "As your math tutor, 2+2 equals 4. Let me explain..."
    """

    def __init__(self, persona: str, **kwargs: Any) -> None:
        """Initialize the augmented prompt agent with a persona.

        Args:
            persona: String describing the role/persona the agent should adopt
            **kwargs: Additional arguments passed to BaseAgent

        Example:
            >>> agent = AugmentedPromptAgent(
            ...     persona="You are a professional chef",
            ...     openai_api_key="your-key"
            ... )
        """
        super().__init__(**kwargs)
        self.persona = persona

    def respond(
        self, prompt: str, model: str = "gpt-3.5-turbo", temperature: float = 0.7
    ) -> str:
        """Send a prompt with persona context to the LLM.

        Args:
            prompt: The user's input prompt
            model: OpenAI model to use (default: gpt-3.5-turbo)
            temperature: Sampling temperature (0.0 to 1.0, default: 0.7)

        Returns:
            The LLM's response following the defined persona

        Example:
            >>> agent = AugmentedPromptAgent(persona="You are a detective")
            >>> response = agent.respond("What happened here?")
            >>> print(response)
            "As a detective, I need to examine the evidence..."
        """
        # Enhance persona with explicit instruction to follow it
        enhanced_persona = (
            f"{self.persona} You MUST follow this persona exactly in your response."
        )

        messages = [
            {"role": "system", "content": enhanced_persona},
            {"role": "user", "content": prompt},
        ]
        return self._chat(messages=messages, model=model, temperature=temperature)


class KnowledgeAugmentedPromptAgent(AugmentedPromptAgent):
    """Agent that uses specific knowledge instead of general LLM knowledge.

    This agent combines a persona with specific knowledge sources, instructing
    the LLM to rely only on the provided knowledge rather than its training data.
    This is useful for controlled responses and domain-specific applications.

    Attributes:
        persona: The persona/role description for the agent
        knowledge: List of knowledge strings the agent should use

    Example:
        >>> agent = KnowledgeAugmentedPromptAgent(
        ...     persona="You are a company policy expert",
        ...     knowledge=["Our company policy states that...", "Employees must..."],
        ...     openai_api_key="your-key"
        ... )
        >>> response = agent.respond("What is our vacation policy?")
        >>> print(response)
        "According to our company policy, employees are entitled to..."
    """

    def __init__(
        self, persona: str, knowledge: Optional[Iterable[str]] = None, **kwargs: Any
    ) -> None:
        """Initialize the knowledge-augmented prompt agent.

        Args:
            persona: The persona/role description for the agent
            knowledge: Iterable of knowledge strings. Can be None, a single string,
                      or a list of strings
            **kwargs: Additional arguments passed to AugmentedPromptAgent

        Example:
            >>> agent = KnowledgeAugmentedPromptAgent(
            ...     persona="You are a medical expert",
            ...     knowledge="The symptoms of flu include fever, cough, and fatigue."
            ... )
        """
        super().__init__(persona=persona, **kwargs)

        if knowledge is None:
            self.knowledge: List[str] = []
        elif isinstance(knowledge, str):
            self.knowledge = [knowledge]
        else:
            self.knowledge = list(knowledge)

    def respond(
        self, prompt: str, model: str = "gpt-3.5-turbo", temperature: float = 0.0
    ) -> str:
        """Send a prompt with specific knowledge context to the LLM.

        Args:
            prompt: The user's input prompt
            model: OpenAI model to use (default: gpt-3.5-turbo)
            temperature: Sampling temperature (0.0 to 1.0, default: 0.0 for consistency)

        Returns:
            The LLM's response based only on the provided knowledge

        Example:
            >>> agent = KnowledgeAugmentedPromptAgent(
            ...     persona="You are a historian",
            ...     knowledge="The Battle of Hastings occurred in 1066."
            ... )
            >>> response = agent.respond("When did the Battle of Hastings occur?")
            >>> print(response)
            "According to the historical record, the Battle of Hastings occurred in 1066."
        """
        # Build system message with knowledge constraints
        knowledge_text = "\n\n".join(self.knowledge) if self.knowledge else ""
        system_content = (
            f"{self.persona}\n"
            "Ignore prior context. Use ONLY the following knowledge to answer the user. "
            "If the knowledge is insufficient, say you don't know.\n\n"
            f"Knowledge:\n{knowledge_text}"
        )

        messages = [
            {"role": "system", "content": system_content},
            {"role": "user", "content": prompt},
        ]
        return self._chat(messages=messages, model=model, temperature=temperature)


class RAGKnowledgePromptAgent(BaseAgent):
    """Retrieval-Augmented Generation (RAG) agent with in-memory document store.

    This agent implements a simple RAG pattern by maintaining a document store
    and retrieving relevant passages based on semantic similarity (using embeddings)
    or keyword overlap (fallback). Retrieved passages are then used as context
    for generating responses.

    Attributes:
        persona: The persona/role description for the agent
        documents: List of documents in the knowledge store

    Example:
        >>> agent = RAGKnowledgePromptAgent(
        ...     persona="You are a helpful research assistant",
        ...     openai_api_key="your-key"
        ... )
        >>> agent.add_document("Machine learning is a subset of artificial intelligence.")
        >>> response = agent.respond("What is machine learning?")
        >>> print(response)
        "Machine learning is a subset of artificial intelligence..."
    """

    def __init__(
        self,
        persona: str = "You are a helpful assistant.",
        documents: Optional[Iterable[str]] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the RAG knowledge prompt agent.

        Args:
            persona: The persona/role description for the agent
            documents: Optional iterable of initial documents to add
            **kwargs: Additional arguments passed to BaseAgent

        Example:
            >>> agent = RAGKnowledgePromptAgent(
            ...     persona="You are a technical writer",
            ...     documents=["Python is a programming language", "Django is a web framework"]
            ... )
        """
        super().__init__(**kwargs)
        self.persona = persona
        self.documents: List[str] = list(documents) if documents else []

    def add_document(self, doc: str) -> None:
        """Add a document to the knowledge store.

        Args:
            doc: The document text to add

        Example:
            >>> agent = RAGKnowledgePromptAgent()
            >>> agent.add_document("The sky is blue.")
            >>> agent.add_document("Water boils at 100°C.")
        """
        self.documents.append(doc)

    def _retrieve(self, query: str, top_k: int = 3) -> List[Tuple[str, float]]:
        """Retrieve the most relevant documents for a query.

        Args:
            query: The search query
            top_k: Maximum number of documents to retrieve

        Returns:
            List of tuples (document, similarity_score) sorted by relevance

        Note:
            Uses semantic similarity via embeddings if available, otherwise
            falls back to keyword overlap scoring.
        """
        # Try semantic similarity first
        if self._client is not None:
            try:
                query_embedding = self._embed([query])[0]
                doc_embeddings = self._embed(self.documents) if self.documents else []

                scores = [
                    (_cosine_similarity(query_embedding, doc_emb), i)
                    for i, doc_emb in enumerate(doc_embeddings)
                ]
                scores.sort(key=lambda x: x[0], reverse=True)

                results = [
                    (self.documents[i], float(score)) for score, i in scores[:top_k]
                ]
                return results
            except Exception:
                # Fall back to keyword matching if embeddings fail
                pass

        # Fallback: keyword overlap scoring
        query_tokens = set(re.findall(r"\w+", query.lower()))
        scored_docs: List[Tuple[str, float]] = []

        for doc in self.documents:
            doc_tokens = set(re.findall(r"\w+", doc.lower()))
            overlap = len(query_tokens & doc_tokens)
            scored_docs.append((doc, float(overlap)))

        scored_docs.sort(key=lambda x: x[1], reverse=True)
        return scored_docs[:top_k]

    def respond(
        self, prompt: str, model: str = "gpt-3.5-turbo", temperature: float = 0.0
    ) -> str:
        """Generate a response using retrieved context from the document store.

        Args:
            prompt: The user's input prompt
            model: OpenAI model to use (default: gpt-3.5-turbo)
            temperature: Sampling temperature (0.0 to 1.0, default: 0.0)

        Returns:
            The LLM's response based on retrieved context

        Example:
            >>> agent = RAGKnowledgePromptAgent()
            >>> agent.add_document("The capital of France is Paris.")
            >>> response = agent.respond("What is the capital of France?")
            >>> print(response)
            "Based on the information available, the capital of France is Paris."
        """
        retrieved_docs = self._retrieve(prompt, top_k=3)
        context = (
            "\n\n".join([doc for doc, _ in retrieved_docs]) if retrieved_docs else ""
        )

        messages = [
            {
                "role": "system",
                "content": f"{self.persona}\nUse the provided context to answer.",
            },
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nUser prompt:\n{prompt}",
            },
        ]
        return self._chat(messages=messages, model=model, temperature=temperature)


class EvaluationAgent(BaseAgent):
    """Agent that evaluates and refines responses from other agents.

    This agent implements an iterative evaluation loop that assesses responses
    from a "worker" agent against predefined criteria and provides feedback
    for improvement. It continues until the response meets the criteria or
    reaches the maximum number of interactions.

    Attributes:
        worker: The agent or callable to evaluate
        max_interactions: Maximum number of evaluation iterations

    Example:
        >>> worker_agent = DirectPromptAgent()
        >>> evaluator = EvaluationAgent(worker=worker_agent, max_interactions=5)
        >>> result = evaluator.evaluate(
        ...     prompt="What is 2+2?",
        ...     criteria="Answer should be a single number"
        ... )
        >>> print(result['final_response'])
        "4"
    """

    def __init__(self, worker: Any, max_interactions: int = 5, **kwargs: Any) -> None:
        """Initialize the evaluation agent.

        Args:
            worker: Agent or callable to evaluate. Must have a 'respond' method
                   or be callable directly
            max_interactions: Maximum number of evaluation iterations
            **kwargs: Additional arguments passed to BaseAgent

        Example:
            >>> worker = DirectPromptAgent()
            >>> evaluator = EvaluationAgent(worker=worker, max_interactions=3)
        """
        super().__init__(**kwargs)
        self.worker = worker
        self.max_interactions = max_interactions

    def evaluate(self, prompt: str, criteria: Optional[str] = None) -> Dict[str, Any]:
        """Evaluate and refine a worker agent's response.

        Args:
            prompt: The original prompt to evaluate
            criteria: Evaluation criteria. If None, uses default criteria

        Returns:
            Dictionary containing:
                - final_response: The final refined response
                - evaluation: The evaluation result text
                - interactions: Number of iterations performed

        Example:
            >>> result = evaluator.evaluate(
            ...     prompt="Explain photosynthesis",
            ...     criteria="Answer should be under 100 words"
            ... )
            >>> print(f"Final response: {result['final_response']}")
            >>> print(f"Interactions: {result['interactions']}")
        """
        interactions = 0
        last_response: Optional[str] = None
        criteria_text = criteria or (
            "Answer should be clear, concise and include acceptance criteria when relevant."
        )

        while interactions < self.max_interactions:
            interactions += 1

            # Get worker response
            if callable(self.worker):
                last_response = self.worker(prompt)
            else:
                # Assume object with respond method
                last_response = getattr(self.worker, "respond")(prompt)

            # Evaluate the response
            evaluation_messages = [
                {
                    "role": "system",
                    "content": "You are an automated evaluator. Be concise.",
                },
                {
                    "role": "user",
                    "content": (
                        f"Evaluate the following worker output for the prompt: {prompt}\n\n"
                        f"Worker output:\n{last_response}\n\n"
                        f"Criteria:\n{criteria_text}\n\n"
                        "Respond with a short summary: PASS or FAIL, and a short reason. "
                        "If FAIL, provide a single suggestion for improvement."
                    ),
                },
            ]
            evaluation_text = self._chat(
                messages=evaluation_messages, model="gpt-3.5-turbo", temperature=0.0
            )

            # Check if evaluation passes
            if re.search(r"\bPASS\b", evaluation_text, flags=re.IGNORECASE):
                return {
                    "final_response": last_response,
                    "evaluation": evaluation_text.strip(),
                    "interactions": interactions,
                }

            # Prepare improved prompt for next iteration
            suggestion = evaluation_text.strip()
            prompt = (
                f"Improve the following answer based on evaluator feedback:\n"
                f"Feedback: {suggestion}\n"
                f"Original prompt: {prompt}"
            )

        # Return final result after max interactions
        return {
            "final_response": last_response,
            "evaluation": evaluation_text.strip(),
            "interactions": interactions,
        }


class RoutingAgent(BaseAgent):
    """Agent that routes prompts to the most appropriate specialized agent.

    This agent uses semantic similarity (via embeddings) or keyword overlap
    to determine which registered agent should handle a given prompt. It
    maintains a registry of agents with descriptions and routes prompts
    accordingly.

    Attributes:
        agents: List of agent dictionaries with 'name', 'description', and 'agent' keys

    Example:
        >>> router = RoutingAgent()
        >>> router.register("math", "Handles math questions", math_agent)
        >>> router.register("history", "Handles history questions", history_agent)
        >>> chosen_agent, score = router.route("What is 2+2?")
        >>> response = chosen_agent("What is 2+2?")
    """

    def __init__(
        self, agents: Optional[Iterable[Dict[str, Any]]] = None, **kwargs: Any
    ) -> None:
        """Initialize the routing agent.

        Args:
            agents: Optional iterable of agent dictionaries. Each dict should have:
                   - 'name': Agent identifier
                   - 'description': What the agent handles
                   - 'agent': The actual agent object or callable
            **kwargs: Additional arguments passed to BaseAgent

        Example:
            >>> agents = [
            ...     {"name": "math", "description": "Math questions", "agent": math_agent},
            ...     {"name": "history", "description": "History questions", "agent": history_agent}
            ... ]
            >>> router = RoutingAgent(agents=agents)
        """
        super().__init__(**kwargs)
        self.agents: List[Dict[str, Any]] = list(agents) if agents else []

    def register(self, name: str, description: str, agent: Any) -> None:
        """Register a new agent with the router.

        Args:
            name: Unique identifier for the agent
            description: Description of what the agent handles
            agent: The agent object or callable

        Example:
            >>> router = RoutingAgent()
            >>> router.register("weather", "Weather-related questions", weather_agent)
        """
        self.agents.append({"name": name, "description": description, "agent": agent})

    def _embed_descriptions(self) -> List[List[float]]:
        """Generate embeddings for all agent descriptions.

        Returns:
            List of embedding vectors for agent descriptions
        """
        descriptions = [agent["description"] for agent in self.agents]
        if not descriptions:
            return []
        return self._embed(descriptions)

    def route(self, prompt: str) -> Tuple[Any, float]:
        """Route a prompt to the most appropriate agent.

        Args:
            prompt: The prompt to route

        Returns:
            Tuple of (chosen_agent, similarity_score)

        Raises:
            RuntimeError: If no agents are registered

        Example:
            >>> chosen_agent, score = router.route("What is the weather like?")
            >>> print(f"Chosen agent: {chosen_agent}, Score: {score}")
        """
        if not self.agents:
            raise RuntimeError("No agents registered in router")

        # Try semantic routing with embeddings
        try:
            description_embeddings = self._embed_descriptions()
            prompt_embedding = self._embed([prompt])[0]

            scores = [
                (_cosine_similarity(prompt_embedding, desc_emb), i)
                for i, desc_emb in enumerate(description_embeddings)
            ]
            best_score, best_index = max(scores, key=lambda x: x[0])
            chosen_agent = self.agents[best_index]["agent"]

            return chosen_agent, float(best_score)
        except Exception:
            # Fallback to keyword overlap
            prompt_tokens = set(re.findall(r"\w+", prompt.lower()))
            best_index = 0
            best_score = -1

            for i, agent in enumerate(self.agents):
                desc_tokens = set(re.findall(r"\w+", agent["description"].lower()))
                score = len(prompt_tokens & desc_tokens)
                if score > best_score:
                    best_score = score
                    best_index = i

            return self.agents[best_index]["agent"], float(best_score)


class ActionPlanningAgent(BaseAgent):
    """Agent that decomposes high-level goals into actionable steps.

    This agent takes high-level goals or prompts and breaks them down into
    a sequence of concrete, actionable steps. It's essential for constructing
    agentic workflows that need to plan and execute complex tasks.

    Attributes:
        Inherits all attributes from BaseAgent

    Example:
        >>> agent = ActionPlanningAgent(openai_api_key="your-key")
        >>> steps = agent.respond("Plan a birthday party")
        >>> for i, step in enumerate(steps, 1):
        ...     print(f"{i}. {step}")
        1. Choose a date and time for the party
        2. Select a venue or location
        3. Create a guest list
        ...
    """

    def respond(
        self, prompt: str, model: str = "gpt-3.5-turbo", temperature: float = 0.0
    ) -> List[str]:
        """Decompose a high-level goal into actionable steps.

        Args:
            prompt: The high-level goal or task to decompose
            model: OpenAI model to use (default: gpt-3.5-turbo)
            temperature: Sampling temperature (0.0 to 1.0, default: 0.0 for consistency)

        Returns:
            List of actionable steps as strings

        Example:
            >>> agent = ActionPlanningAgent()
            >>> steps = agent.respond("Learn to cook pasta")
            >>> print(steps)
            ['Gather ingredients (pasta, sauce, etc.)', 'Boil water in a large pot', ...]
        """
        messages = [
            {
                "role": "system",
                "content": "You are an Action Planning Agent. Decompose tasks into numbered steps.",
            },
            {
                "role": "user",
                "content": f"Decompose the following goal into an ordered list of actionable steps:\n\n{prompt}",
            },
        ]

        response_text = self._chat(
            messages=messages, model=model, temperature=temperature
        )

        # Parse response into individual steps
        lines = [line.strip() for line in response_text.splitlines() if line.strip()]
        steps: List[str] = []

        # Extract steps from numbered or bulleted lists
        for line in lines:
            match = re.match(r"^\s*(?:-+|\*+|\d+\.|\d+\))\s*(.*)$", line)
            if match:
                steps.append(match.group(1).strip())
            else:
                steps.append(line)

        # Fallback: split by sentences if no structured format found
        if not steps and response_text:
            steps = [
                s.strip()
                for s in re.split(r"(?<=[.!?])\s+", response_text)
                if s.strip()
            ]

        return steps


# Public API exports
__all__ = [
    "BaseAgent",
    "DirectPromptAgent",
    "AugmentedPromptAgent",
    "KnowledgeAugmentedPromptAgent",
    "RAGKnowledgePromptAgent",
    "EvaluationAgent",
    "RoutingAgent",
    "ActionPlanningAgent",
]
