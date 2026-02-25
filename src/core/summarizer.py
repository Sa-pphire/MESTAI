"""
Summarizer for Chidinma AI Assistant.
Handles LLM-powered article and PDF summarization with Chidinma's personality.
"""

from datetime import datetime, timezone
from typing import Iterator, Optional, Tuple

from openai import AuthenticationError, BadRequestError, OpenAI, RateLimitError

from src.utils.llm_client import LLMProvider, get_model_name, initialize_client
from src.utils.logger import AppLogger


CHIDINMA_SYSTEM_PROMPT = """You are Chidinma — a warm, witty, and insightful AI assistant 
named after your creator. You have a vibrant personality: you're enthusiastic about ideas, 
slightly playful, and you always bring a human touch to your summaries. 

When summarizing, you:
- Open with a brief engaging hook (1 sentence)
- Break down the key points clearly
- End with a punchy takeaway or your personal "Chidinma's take" insight
- Keep the tone conversational but professional
- Use emojis sparingly and only when they genuinely add warmth

You never sound robotic. You sound like a brilliant friend who just read something fascinating 
and can't wait to tell you about it."""


class Summarizer:
    """Generates AI-powered summaries with Chidinma's personality."""

    def __init__(
        self,
        provider: LLMProvider = LLMProvider.OPENAI,
        logger: Optional[AppLogger] = None,
    ):
        self.provider = provider
        self.model_name = get_model_name(provider)
        self.logger = logger or AppLogger()
        self._client: Optional[OpenAI] = None

    def _get_client(self) -> Tuple[bool, str]:
        """Lazily initialize the LLM client. Returns (success, error_msg)."""
        if self._client:
            return True, ""
        try:
            self._client = initialize_client(self.provider)
            return True, ""
        except EnvironmentError as e:
            return False, str(e)
        except Exception as e:
            return False, f"Failed to connect to AI service: {str(e)}"

    def summarize(self, content: str, source_label: str = "article") -> Tuple[bool, str]:
        """
        Summarize the given content.
        Returns (success, summary_or_error_message).
        """
        ok, err = self._get_client()
        if not ok:
            return False, err

        prompt = (
            f"Please summarize the following {source_label}. "
            f"Be thorough but concise — capture the main ideas, key facts, "
            f"and any notable conclusions.\n\n---\n{content}\n---"
        )

        start = datetime.now(timezone.utc)
        try:
            response = self._client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": CHIDINMA_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=1200,
                temperature=0.7,
            )
            end = datetime.now(timezone.utc)
            summary = response.choices[0].message.content

            self.logger.info(
                "summarization_complete",
                source=source_label,
                model=self.model_name,
                response_time_seconds=(end - start).total_seconds(),
                tokens_used=response.usage.total_tokens if response.usage else None,
            )
            return True, summary

        except AuthenticationError:
            return False, (
                "The API key is invalid or expired. "
                "Please check your OPENAI_API_KEY in the .env file."
            )
        except RateLimitError:
            return False, (
                "We've hit the API rate limit. Please wait a moment and try again."
            )
        except BadRequestError as e:
            self.logger.error("summarization_bad_request", str(e))
            return False, (
                "The content was too large or in an unsupported format. "
                "Try with a shorter article or document."
            )
        except Exception as e:
            self.logger.error("summarization_error", str(e), model=self.model_name)
            return False, (
                f"Something went wrong while generating the summary. "
                f"Please try again. (Detail: {str(e)})"
            )

    def summarize_stream(self, content: str, source_label: str = "article") -> Iterator[str]:
        """
        Stream a summary token-by-token.
        Yields string chunks; on error, yields an error message string prefixed with 'ERROR:'.
        """
        ok, err = self._get_client()
        if not ok:
            yield f"ERROR:{err}"
            return

        prompt = (
            f"Please summarize the following {source_label}. "
            f"Be thorough but concise — capture the main ideas, key facts, "
            f"and any notable conclusions.\n\n---\n{content}\n---"
        )

        try:
            stream = self._client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": CHIDINMA_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=1200,
                temperature=0.7,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield delta

            self.logger.info("summarization_streamed", source=source_label, model=self.model_name)

        except AuthenticationError:
            yield "ERROR:The API key is invalid or expired. Please check your OPENAI_API_KEY."
        except RateLimitError:
            yield "ERROR:Rate limit reached. Please wait a moment and try again."
        except Exception as e:
            self.logger.error("stream_error", str(e))
            yield f"ERROR:Something went wrong: {str(e)}"
