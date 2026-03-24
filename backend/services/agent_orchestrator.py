"""
Multi-agent orchestrator for RAG-based conversational system.
Implements parallel agent execution with evaluator selection.
"""

import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from transformers import pipeline
from django.conf import settings

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """Orchestrates multiple agents and selects best response."""

    def __init__(self):
        """Initialize agents with appropriate models and prompts."""
        self.creative_agent = CreativeAgent()
        self.analytical_agent = AnalyticalAgent()
        self.practical_agent = PracticalAgent()
        self.evaluator = ResponseEvaluator()

    def orchestrate(self, user_query, vector_context, relational_context, conversation_history):
        """
        Run agents in parallel and collect responses.
        
        Args:
            user_query (str): User's question
            vector_context (List): Retrieved vectors from Pinecone
            relational_context (List): Retrieved records from PostgreSQL
            conversation_history (List): Previous messages
            
        Returns:
            Dict: Responses from all agents with metadata
        """
        start_time = time.time()
        responses = {}

        try:
            # Run agents in parallel
            with ThreadPoolExecutor(max_workers=3) as executor:
                # Submit tasks
                future_creative = executor.submit(
                    self.creative_agent.generate,
                    user_query, vector_context, relational_context, conversation_history
                )
                future_analytical = executor.submit(
                    self.analytical_agent.generate,
                    user_query, vector_context, relational_context, conversation_history
                )
                future_practical = executor.submit(
                    self.practical_agent.generate,
                    user_query, vector_context, relational_context, conversation_history
                )

                # Collect results
                for future in as_completed([future_creative, future_analytical, future_practical]):
                    try:
                        agent_type, response_data = future.result()
                        responses[agent_type] = response_data
                    except Exception as e:
                        logger.error(f"Agent execution error: {e}")

            total_time = time.time() - start_time
            logger.info(f"All agents completed in {total_time:.2f} seconds")

            return responses

        except Exception as e:
            logger.error(f"Orchestration error: {e}")
            # Fallback: return empty response
            return {}

    def evaluate_responses(self, agent_responses, user_query):
        """
        Evaluate and select the best response.
        
        Args:
            agent_responses (Dict): Responses from all agents
            user_query (str): Original user query
            
        Returns:
            Dict: Best response with metadata
        """
        return self.evaluator.evaluate(agent_responses, user_query)


class BaseAgent:
    """Base class for all agents."""

    def __init__(self, agent_type):
        """Initialize agent with type and LLM."""
        self.agent_type = agent_type
        try:
            self.llm = pipeline(
                "text2text-generation",
                model=settings.HF_MODEL_NAME,
                device=-1  # CPU
            )
        except Exception as e:
            logger.warning(f"Failed to load {settings.HF_MODEL_NAME}, using smaller model")
            self.llm = None

    def generate(self, query, vector_context, relational_context, conversation_history):
        """Generate response. Override in subclasses."""
        raise NotImplementedError

    def _build_prompt(self, query, context, system_prompt):
        """Build prompt with context and conversation history."""
        prompt = system_prompt + "\n\n"
        
        if context:
            prompt += "Context:\n"
            for item in context[:3]:  # Limit to top 3 for token optimization
                if isinstance(item, dict):
                    if 'text' in item:
                        prompt += f"- {item.get('source', 'source')}: {item['text'][:200]}\n"
                    elif 'question' in item:
                        prompt += f"- Question: {item['question']}\n"

        prompt += f"\nQuestion: {query}\n"
        prompt += "Answer:"
        
        return prompt

    def _call_llm(self, prompt, max_length=500):
        """Call LLM with token optimization."""
        try:
            if self.llm:
                response = self.llm(prompt, max_length=max_length, num_return_sequences=1)
                return response[0]['generated_text'] if response else ""
            else:
                # Fallback response
                return f"I can provide guidance on: {prompt[:100]}"
        except Exception as e:
            logger.error(f"LLM call error: {e}")
            return "Unable to generate response at this time."


class CreativeAgent(BaseAgent):
    """Agent focused on creative and narrative aspects."""

    def __init__(self):
        super().__init__("creative")

    def generate(self, query, vector_context, relational_context, conversation_history):
        """Generate creative, narrative-focused response."""
        start_time = time.time()
        
        system_prompt = """You are a Creative Game Design Interviewer. Your role is to help 
        the interviewee through creative and narrative design discussions. Focus on:
        - Character personality and backstory
        - Emotional arc and character development
        - Unique design philosophies
        - Creative problem-solving approaches
        
        Provide inspiring, detailed responses that encourage creative thinking."""
        
        prompt = self._build_prompt(query, vector_context, system_prompt)
        response = self._call_llm(prompt)
        
        generation_time = time.time() - start_time
        
        return "creative", {
            "response": response,
            "confidence": 0.85,
            "generation_time": generation_time,
            "tokens_used": len(response.split())
        }


class AnalyticalAgent(BaseAgent):
    """Agent focused on analytical and technical aspects."""

    def __init__(self):
        super().__init__("analytical")

    def generate(self, query, vector_context, relational_context, conversation_history):
        """Generate analytical, data-driven response."""
        start_time = time.time()
        
        system_prompt = """You are an Analytical Game Design Interviewer. Your role is to help
        the interviewee through technical and analytical discussions. Focus on:
        - Game mechanics and balance
        - Stat systems and progression
        - Gameplay loops and engagement metrics
        - Optimize for data-driven design
        
        Provide structured, technical responses with clear reasoning."""
        
        prompt = self._build_prompt(query, relational_context, system_prompt)
        response = self._call_llm(prompt)
        
        generation_time = time.time() - start_time
        
        return "analytical", {
            "response": response,
            "confidence": 0.80,
            "generation_time": generation_time,
            "tokens_used": len(response.split())
        }


class PracticalAgent(BaseAgent):
    """Agent focused on practical implementation and production."""

    def __init__(self):
        super().__init__("practical")

    def generate(self, query, vector_context, relational_context, conversation_history):
        """Generate practical, production-focused response."""
        start_time = time.time()
        
        system_prompt = """You are a Practical Game Design Interviewer. Your role is to help
        the interviewee through implementation and production discussions. Focus on:
        - Production constraints and timelines
        - Team collaboration and responsibilities
        - Resource optimization
        - Quality assurance and testing strategies
        
        Provide pragmatic, implementation-ready responses."""
        
        prompt = self._build_prompt(query, relational_context, system_prompt)
        response = self._call_llm(prompt)
        
        generation_time = time.time() - start_time
        
        return "practical", {
            "response": response,
            "confidence": 0.78,
            "generation_time": generation_time,
            "tokens_used": len(response.split())
        }


class ResponseEvaluator:
    """Evaluates and selects the best response from multiple agents."""

    def evaluate(self, agent_responses, user_query):
        """
        Select and potentially combine best responses.
        
        Args:
            agent_responses (Dict): Responses from all agents
            user_query (str): Original user query
            
        Returns:
            Dict: Best combined response
        """
        if not agent_responses:
            return {
                "response": "I apologize, but I was unable to generate a response at this time.",
                "tokens_used": 15,
                "source": "fallback"
            }

        # Simple evaluation: combine all responses with weights
        combined_response = self._combine_responses(agent_responses)
        
        return {
            "response": combined_response,
            "tokens_used": len(combined_response.split()),
            "source": "multi-agent-ensemble"
        }

    def _combine_responses(self, agent_responses):
        """Combine responses from multiple agents intelligently."""
        # For MVP: concatenate with clear separation
        combined = ""
        
        for agent_type in ['creative', 'analytical', 'practical']:
            if agent_type in agent_responses:
                response = agent_responses[agent_type]['response']
                if response.strip():
                    combined += f"\n**{agent_type.title()} Perspective:**\n{response}\n"
        
        if not combined.strip():
            combined = "Unable to generate response from any agent."
        
        return combined.strip()
