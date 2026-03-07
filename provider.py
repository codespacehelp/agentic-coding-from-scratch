import json
from dataclasses import dataclass
from openai import OpenAI


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass
class Response:
    text: str | None
    tool_calls: list[ToolCall]
    truncated: bool


class Provider:
    def __init__(self, base_url="http://localhost:1234/v1", model="qwen3.5-9b-uncensored-hauhaucs-aggressive"):
        self.client = OpenAI(base_url=base_url, api_key="lm-studio")
        self.model = model

    def chat(self, messages: list[dict], tools: list[dict] | None = None, tool_choice="auto", temperature=0.7) -> Response:
        kwargs = dict(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=-1,
            extra_body={"context_length": 32768},
        )
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = tool_choice

        completion = self.client.chat.completions.create(**kwargs)
        choice = completion.choices[0]
        message = choice.message

        parsed_tool_calls = []
        if message.tool_calls:
            for tc in message.tool_calls:
                args = json.loads(tc.function.arguments) if tc.function.arguments else {}
                parsed_tool_calls.append(ToolCall(id=tc.id, name=tc.function.name, arguments=args))

        truncated = choice.finish_reason == "length"

        return Response(text=message.content, tool_calls=parsed_tool_calls, truncated=truncated)
