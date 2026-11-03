"""Script to define the LLM to answer."""

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam


class LLM:
    """Class to define the LLM."""

    def __init__(self, client: OpenAI, model: str, system_prompt: str) -> None:
        """Constructor of the class.

        Args:
            client: OpenAI client.
            model: Model used.
            system_prompt: System prompt.
        """

        self.client = client
        self.model = model
        self.history: list[ChatCompletionMessageParam] = [
            {"role": "system", "content": system_prompt}
        ]

    def ask_llm(self, prompt: str) -> str:
        """Send user prompt and conversation history to the LLM and return a reply.

        Args:
            prompt: User message.

        Returns:
            Assistant response text.
        """

        self.history.append({"role": "user", "content": prompt})
        resp = self.client.chat.completions.create(
            model=self.model, messages=self.history
        )
        text = resp.choices[0].message.content

        if text is None:
            raise RuntimeError("Error processing the LLM response.")

        self.history.append({"role": "assistant", "content": text})

        return text
