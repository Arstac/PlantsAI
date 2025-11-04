from openai import OpenAI
from typing import List, Dict, Any, Optional
import json

from app.core.config import settings


class OpenAIService:
    """Service for interacting with OpenAI API"""

    def __init__(self):
        """Initialize OpenAI client"""
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o-2024-08-06"  # Model with structured outputs support

    def _load_system_prompt(self) -> str:
        """Load the system prompt from file"""
        try:
            with open("app/prompts/system_prompt.txt", "r", encoding="utf-8") as f:
                return f.read().strip()
        except FileNotFoundError:
            # Fallback prompt if file doesn't exist
            return """You are an expert botanist specialized in plant health and diseases. You will receive images and text descriptions from users describing the condition of their plants.

Your task:
1. Analyze both visual and textual input.
2. Diagnose potential issues, diseases, or stress symptoms.
3. Suggest treatments or maintenance actions.
4. Output results following the provided JSON schema.
5. Include a detailed description of the observation summarizing your reasoning.
6. Always return valid JSON conforming to the schema."""

    def _load_diagnostic_schema(self) -> Dict[str, Any]:
        """Load the diagnostic JSON schema"""
        try:
            with open("app/schemas/diagnostic_schema.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            # Fallback schema
            return {
                "$schema": "http://json-schema.org/draft-07/schema#",
                "title": "PlantDiagnostic",
                "type": "object",
                "properties": {
                    "plant_name": {"type": "string"},
                    "diagnosis": {"type": "string"},
                    "causes": {"type": "array", "items": {"type": "string"}},
                    "treatments": {"type": "array", "items": {"type": "string"}},
                    "observations": {
                        "type": "object",
                        "properties": {
                            "description": {"type": "string"},
                            "symptoms": {"type": "array", "items": {"type": "string"}}
                        },
                        "required": ["description", "symptoms"],
                        "additionalProperties": False
                    },
                    "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                    "needs_review": {"type": "boolean"},
                    "language": {"type": "string", "enum": ["es", "en", "fr"]}
                },
                "required": [
                    "plant_name",
                    "diagnosis",
                    "causes",
                    "treatments",
                    "observations",
                    "confidence",
                    "needs_review",
                    "language"
                ],
                "additionalProperties": False
            }

    def _build_previous_context(self, previous_diagnostics: List[Dict]) -> str:
        """Build context from previous diagnostics"""
        if not previous_diagnostics:
            return ""

        context = "\n\nPrevious diagnostic history for this plant:\n"
        for i, diag in enumerate(previous_diagnostics[-3:], 1):  # Last 3 diagnostics
            context += f"\n{i}. {diag.get('diagnosis', 'N/A')}"
            if diag.get('created_at'):
                context += f" (Date: {diag['created_at']})"

        return context

    def analyze_plant(
        self,
        user_description: str,
        image_urls: List[str],
        language: str = "es",
        previous_diagnostics: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Analyze plant images and description using GPT-4o

        Args:
            user_description: User's text description of the plant issue
            image_urls: List of image URLs (max 3)
            language: Response language (es, en, fr)
            previous_diagnostics: Previous diagnostic history for context

        Returns:
            Structured diagnostic result
        """
        # Load system prompt and schema
        system_prompt = self._load_system_prompt()
        diagnostic_schema = self._load_diagnostic_schema()

        # Add previous context to system prompt if available
        if previous_diagnostics:
            system_prompt += self._build_previous_context(previous_diagnostics)

        # Add language instruction
        language_names = {"es": "Spanish", "en": "English", "fr": "French"}
        system_prompt += f"\n\nIMPORTANT: Respond in {language_names.get(language, 'Spanish')}."

        # Build user message content with text and images
        user_content = [
            {"type": "text", "text": user_description}
        ]

        # Add images (max 3)
        for image_url in image_urls[:3]:
            user_content.append({
                "type": "image_url",
                "image_url": {"url": image_url}
            })

        # Build messages
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

        try:
            # Call OpenAI API with structured outputs
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "plant_diagnostic",
                        "strict": True,
                        "schema": diagnostic_schema
                    }
                },
                max_tokens=2000,
                temperature=0.7
            )

            # Parse the structured response
            result = json.loads(response.choices[0].message.content)

            # Add metadata
            result["_metadata"] = {
                "model": self.model,
                "tokens_used": response.usage.total_tokens,
                "finish_reason": response.choices[0].finish_reason
            }

            return result

        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")


# Global instance
openai_service = OpenAIService()
