import json
from openai import OpenAI
from config import AppConfig
from tools import ChatbotTools


class LocalLLMService:
    def __init__(self, tools: ChatbotTools):
        self.tools = tools
        self.client = OpenAI(
            base_url=AppConfig.LOCAL_AI_BASE_URL,
            api_key=AppConfig.LOCAL_AI_API_KEY,
        )
        self.chat_histories: dict[str, list] = {}

    def process_message(self, user_id: str, user_message: str) -> str:
        if user_id not in self.chat_histories:
            self.chat_histories[user_id] = [
                {"role": "system", "content": AppConfig.SYSTEM_PROMPT}
            ]

        messages = self.chat_histories[user_id]
        messages.append({"role": "user", "content": user_message})

        response = self.client.chat.completions.create(
            model=AppConfig.LOCAL_MODEL_NAME,
            messages=messages,
            tools=self.tools.get_tools_schema(),
            tool_choice="auto",
            temperature=0.3,
        )

        response_message = response.choices[0].message

        if response_message.tool_calls:
            messages.append(response_message)

            for tool_call in response_message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments or "{}")
                tool_result = self.tools.execute_tool(func_name, func_args)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": func_name,
                    "content": tool_result,
                })

            final_response = self.client.chat.completions.create(
                model=AppConfig.LOCAL_MODEL_NAME,
                messages=messages,
                temperature=0.3,
            )
            reply_text = final_response.choices[0].message.content or ""
            messages.append({"role": "assistant", "content": reply_text})
            return reply_text

        reply_text = response_message.content or ""
        messages.append({"role": "assistant", "content": reply_text})
        return reply_text
