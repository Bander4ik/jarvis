"""
Jarvis AI Agent - Multi-Provider LLM Integration
================================================
"""

import json
from typing import Optional, Union, List
from google import genai as google_genai
from google.genai import types as google_types
from groq import Groq
from config import config


class LLMClient:
    """Client for interacting with multiple LLM providers (Gemini, Groq)."""
    
    def __init__(self):
        """Initialize LLM clients."""
        config.validate()
        self.provider = config.LLM_PROVIDER
        
        if self.provider == "gemini":
            self.gemini_client = google_genai.Client(api_key=config.GEMINI_API_KEY)
        elif self.provider == "groq":
            self.groq_client = Groq(api_key=config.GROQ_API_KEY)
            
        self.model_name = config.LLM_MODEL
        
    def create_completion(
        self,
        messages: List[dict],
        tools: Optional[List[dict]] = None,
        stream: bool = False
    ) -> any:
        """Create a chat completion using the selected provider."""
        if self.provider == "gemini":
            return self._create_gemini_completion(messages, tools, stream)
        else:
            return self._create_groq_completion(messages, tools, stream)

    def _create_gemini_completion(self, messages: List[dict], tools: Optional[List[dict]], stream: bool):
        """Gemini-specific completion logic."""
        system_instruction = None
        contents = []
        
        for msg in messages:
            role = msg["role"]
            content = msg.get("content", "")
            
            if role == "system":
                system_instruction = content
            elif role == "user":
                contents.append(google_types.Content(role="user", parts=[google_types.Part(text=content)]))
            elif role == "assistant":
                parts = []
                if content:
                    parts.append(google_types.Part(text=content))
                
                if "tool_calls" in msg:
                    for tc in msg["tool_calls"]:
                        fn = tc.get("function", {})
                        args = fn.get("arguments", {})
                        if isinstance(args, str):
                            try:
                                args = json.loads(args)
                            except:
                                args = {}
                        parts.append(google_types.Part(
                            function_call=google_types.FunctionCall(name=fn.get("name"), args=args)
                        ))
                contents.append(google_types.Content(role="model", parts=parts))
            elif role == "tool":
                contents.append(google_types.Content(
                    role="user",
                    parts=[google_types.Part(
                        function_response=google_types.FunctionResponse(
                            name=msg.get("tool_name", ""),
                            response={"result": content}
                        )
                    )]
                ))

        gemini_tools = None
        if tools:
            declarations = []
            for tool in tools:
                func = tool.get("function", {})
                params = func.get("parameters", {})
                self._strip_defaults(params)
                declarations.append(google_types.FunctionDeclaration(
                    name=func.get("name"),
                    description=func.get("description"),
                    parameters=params
                ))
            gemini_tools = [google_types.Tool(function_declarations=declarations)]

        generate_config = google_types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=gemini_tools,
            temperature=config.LLM_TEMPERATURE,
            max_output_tokens=config.LLM_MAX_TOKENS,
        )

        if stream:
            return self.gemini_client.models.generate_content_stream(
                model=self.model_name, contents=contents, config=generate_config
            )
        return self.gemini_client.models.generate_content(
            model=self.model_name, contents=contents, config=generate_config
        )

    def _create_groq_completion(self, messages: list[dict], tools: Optional[list[dict]], stream: bool):
        """Groq-specific completion logic."""
        # Convert our message format to OpenAI/Groq format
        groq_messages = []
        for msg in messages:
            m = {"role": msg["role"], "content": msg.get("content", "")}
            if "tool_calls" in msg:
                m["tool_calls"] = msg["tool_calls"]
            if msg["role"] == "tool":
                m["tool_call_id"] = msg.get("tool_call_id")
            groq_messages.append(m)

        # Groq expects just the function declarations list if present
        groq_tools = None
        if tools:
            groq_tools = tools

        return self.groq_client.chat.completions.create(
            model=self.model_name,
            messages=groq_messages,
            tools=groq_tools,
            temperature=config.LLM_TEMPERATURE,
            max_tokens=config.LLM_MAX_TOKENS,
            stream=stream
        )

    def _strip_defaults(self, schema: dict):
        """Recursively strip 'default' fields from JSON schema for Gemini compatibility."""
        if not isinstance(schema, dict):
            return
        schema.pop("default", None)
        if "properties" in schema:
            for prop in schema["properties"].values():
                self._strip_defaults(prop)
        if "items" in schema:
            self._strip_defaults(schema["items"])

    def parse_tool_calls(self, response) -> List[dict]:
        """Extract tool calls based on provider."""
        if self.provider == "gemini":
            return self._parse_gemini_tool_calls(response)
        else:
            return self._parse_groq_tool_calls(response)

    def _parse_gemini_tool_calls(self, response) -> List[dict]:
        tool_calls = []
        try:
            for part in response.candidates[0].content.parts:
                if fn := part.function_call:
                    tool_calls.append({
                        "id": f"call_{fn.name}",
                        "name": fn.name,
                        "arguments": fn.args
                    })
        except (AttributeError, IndexError):
            pass
        return tool_calls

    def _parse_groq_tool_calls(self, response) -> List[dict]:
        tool_calls = []
        try:
            message = response.choices[0].message
            if message.tool_calls:
                for tc in message.tool_calls:
                    tool_calls.append({
                        "id": tc.id,
                        "name": tc.function.name,
                        "arguments": json.loads(tc.function.arguments) if isinstance(tc.function.arguments, str) else tc.function.arguments
                    })
        except (AttributeError, IndexError):
            pass
        return tool_calls

    def get_response_content(self, response) -> str:
        """Extract text content based on provider."""
        if self.provider == "gemini":
            try:
                parts = response.candidates[0].content.parts
                return "".join([p.text for p in parts if p.text]).strip()
            except (AttributeError, IndexError, ValueError):
                return ""
        else:
            try:
                return response.choices[0].message.content or ""
            except (AttributeError, IndexError):
                return ""

    def format_tool_result(self, tool_call_id: str, tool_name: str, result: str) -> dict:
        """Format a tool execution result."""
        return {
            "role": "tool",
            "tool_call_id": tool_call_id,
            "tool_name": tool_name,
            "content": result
        }


# Create global LLM client instance
llm_client = LLMClient()
