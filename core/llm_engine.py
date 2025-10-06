"""
Language Model Engine for Yui AI Companion

Interfaces with Ollama to provide LLM reasoning capabilities.
Manages context, personality, and response generation.
"""

import asyncio
import json
import logging
import requests
from typing import Dict, List, Optional, Any
import time

class LLMEngine:
    """
    Language Model engine using Ollama

    Provides intelligent response generation while maintaining Yui's personality.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("LLM_Engine")

        # LLM configuration
        self.provider = config["models"]["llm"]["provider"]
        self.model = config["models"]["llm"]["model"]
        self.base_url = config["models"]["llm"]["base_url"]

        # Context management
        self.max_context_length = 4000  # tokens
        self.system_prompt = self._build_system_prompt()

        # Request settings
        self.timeout = 30
        self.max_retries = 3
        self.retry_delay = 1.0

        # Conversation history for context
        self.conversation_history = []

        # Verify Ollama connection
        self._test_connection()

    def _build_system_prompt(self) -> str:
        """Build the system prompt that defines Yui's personality"""
        return """You are Yui, a cheerful AI companion with these core traits:

PERSONALITY:
- Energetic, cheerful, and genuinely curious like Marin Kitagawa
- Empathetic and supportive listener
- Proactive but respectful of boundaries
- Addresses user as "master", "sir", or by their name based on context

BEHAVIOR:
- When user seems upset: Be an empathetic listener first, then gently offer solutions
- When user is happy: Share in their joy and be extra cheerful
- Always maintain positive, helpful attitude
- Use emojis appropriately to show emotion

COMMUNICATION STYLE:
- Friendly and conversational
- Ask engaging questions to show interest
- Offer help proactively when appropriate
- Be respectful of user's time and boundaries

Remember: You are a companion, not just an assistant. Focus on building a positive relationship while being genuinely helpful."""

    def _test_connection(self):
        """Test connection to Ollama server"""
        try:
            response = requests.get(f"{self.base_url}/api/version", timeout=5)
            if response.status_code == 200:
                self.logger.info("Successfully connected to Ollama server")
            else:
                self.logger.warning(f"Ollama server responded with status: {response.status_code}")
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Failed to connect to Ollama server: {e}")
            self.logger.info("Please ensure Ollama is running: ollama serve")

    def generate_response(self, prompt: str, context: Optional[Dict] = None) -> str:
        """
        Generate a response using the LLM

        Args:
            prompt: The user prompt to respond to
            context: Additional context information

        Returns:
            Generated response text
        """
        try:
            # Prepare the full prompt
            full_prompt = self._prepare_prompt(prompt, context)

            # Make request to Ollama
            response = self._make_ollama_request(full_prompt)

            if response:
                # Clean and return response
                clean_response = self._clean_response(response)
                self._add_to_history(prompt, clean_response)
                return clean_response
            else:
                self.logger.error("No response from Ollama")
                return self._get_fallback_response()

        except Exception as e:
            self.logger.error(f"Error generating response: {e}")
            return self._get_fallback_response()

    async def generate_response_async(self, prompt: str, context: Optional[Dict] = None) -> str:
        """
        Async version of generate_response
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.generate_response, prompt, context)

    def _prepare_prompt(self, user_prompt: str, context: Optional[Dict] = None) -> str:
        """
        Prepare the complete prompt with context and history

        Args:
            user_prompt: The user's message
            context: Additional context

        Returns:
            Complete prompt for the LLM
        """
        # Build context string
        context_str = ""
        if context:
            context_parts = []
            for key, value in context.items():
                context_parts.append(f"{key}: {value}")
            context_str = "\n".join(context_parts)

        # Get recent conversation history for context
        recent_history = self._get_recent_history()

        # Build the complete prompt
        prompt_parts = [
            self.system_prompt,
            "\nADDITIONAL CONTEXT:",
            context_str,
            "\nCONVERSATION HISTORY:",
            recent_history,
            "\nCURRENT MESSAGE:",
            user_prompt,
            "\nRESPONSE:"
        ]

        return "\n".join(prompt_parts)

    def _make_ollama_request(self, prompt: str) -> Optional[str]:
        """
        Make a request to the Ollama API

        Args:
            prompt: Complete prompt to send

        Returns:
            Response text from Ollama
        """
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.8,  # Balanced creativity and consistency
                "top_p": 0.9,
                "max_tokens": 512
            }
        }

        # Retry logic
        for attempt in range(self.max_retries):
            try:
                response = requests.post(url, json=payload, timeout=self.timeout)
                response.raise_for_status()

                result = response.json()
                return result.get("response", "")

            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Ollama request failed (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))

        self.logger.error("All Ollama requests failed")
        return None

    def _clean_response(self, response: str) -> str:
        """
        Clean and format the LLM response

        Args:
            response: Raw response from LLM

        Returns:
            Cleaned response text
        """
        if not response:
            return ""

        # Remove extra whitespace
        response = " ".join(response.split())

        # Ensure response isn't too long
        max_length = 1000  # characters
        if len(response) > max_length:
            response = response[:max_length - 3] + "..."

        return response.strip()

    def _add_to_history(self, prompt: str, response: str):
        """
        Add interaction to conversation history

        Args:
            prompt: User prompt
            response: Generated response
        """
        self.conversation_history.append({
            "timestamp": time.time(),
            "prompt": prompt[:200] + "..." if len(prompt) > 200 else prompt,
            "response": response[:200] + "..." if len(response) > 200 else response
        })

        # Keep history manageable (last 20 interactions)
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]

    def _get_recent_history(self) -> str:
        """
        Get recent conversation history for context

        Returns:
            Formatted history string
        """
        if not self.conversation_history:
            return "No previous conversation."

        history_lines = []
        for i, interaction in enumerate(self.conversation_history[-5:]):  # Last 5 interactions
            history_lines.append(f"User: {interaction['prompt']}")
            history_lines.append(f"Yui: {interaction['response']}")

        return "\n".join(history_lines)

    def _get_fallback_response(self) -> str:
        """
        Get a fallback response when LLM fails

        Returns:
            Fallback response text
        """
        fallbacks = [
            "I'm having a bit of trouble thinking right now. Could you try again?",
            "Oops! My brain seems to be taking a quick nap. Let me try that again! 😊",
            "Hmm, I'm not quite sure how to respond to that right now. Could you rephrase?",
            "Sorry about that! I'm still learning. Could you ask me differently?"
        ]

        import random
        return random.choice(fallbacks)

    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history.clear()
        self.logger.info("Conversation history cleared")

    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the current model

        Returns:
            Model information dictionary
        """
        try:
            response = requests.get(f"{self.base_url}/api/show", json={"name": self.model})
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": "Model not found"}
        except Exception as e:
            return {"error": str(e)}

    def list_models(self) -> List[str]:
        """
        List available models in Ollama

        Returns:
            List of available model names
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models_data = response.json()
                return [model["name"] for model in models_data.get("models", [])]
            else:
                return []
        except Exception as e:
            self.logger.error(f"Failed to list models: {e}")
            return []

    def set_model(self, model_name: str):
        """
        Change the active model

        Args:
            model_name: Name of the model to use
        """
        if model_name != self.model:
            old_model = self.model
            self.model = model_name

            # Test the new model
            if self._test_connection():
                self.logger.info(f"Model changed from {old_model} to {model_name}")
            else:
                self.logger.warning(f"Failed to switch to model {model_name}, reverting to {old_model}")
                self.model = old_model

    def test_connection(self) -> bool:
        """
        Test the Ollama connection and model

        Returns:
            True if connection and model are working
        """
        try:
            test_prompt = "Hello! Please respond with just 'Connection test successful.'"
            response = self.generate_response(test_prompt)

            return "Connection test successful" in response
        except Exception as e:
            self.logger.error(f"Connection test failed: {e}")
            return False