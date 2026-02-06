"""
Jarvis AI Agent - Improved Multi-Provider LLM Integration
================================================
With retry logic, error handling, and rate limiting.
"""

import json
import time
from typing import Optional, Union, List
from google import genai as google_genai
from google.genai import types as google_types
from groq import Groq
from config import config


class LLMClientImproved:
    """Improved LLM Client with error handling and retry logic."""
    
    MAX_RETRIES = 3
    RETRY_DELAY = 2  # seconds
    
    def __init__(self):
        """Initialize LLM clients."""
        config.validate()
        self.provider = config.LLM_PROVIDER
        self.last_request_time = 0
        self.min_request_interval = 0.5  # Rate limiting: min 0.5s between requests
        
        try:
            if self.provider == "gemini":
                self.gemini_client = google_genai.Client(api_key=config.GEMINI_API_KEY)
            elif self.provider == "groq":
                self.groq_client = Groq(api_key=config.GROQ_API_KEY)
            else:
                raise ValueError(f"Unknown LLM provider: {self.provider}")
        except Exception as e:
            raise ValueError(f"Failed to initialize LLM client: {e}")
            
        self.model_name = config.LLM_MODEL
        
    def _rate_limit(self):
        """Apply rate limiting between requests."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()
    
    def create_completion(
        self,
        messages: List[dict],
        tools: Optional[List[dict]] = None,
        stream: bool = False
    ) -> any:
        """Create a chat completion with retry logic."""
        self._rate_limit()
        
        for attempt in range(self.MAX_RETRIES):
            try:
                if self.provider == "gemini":
                    return self._create_gemini_completion(messages, tools, stream)
                else:
                    return self._create_groq_completion(messages, tools, stream)
            except Exception as e:
                error_msg = str(e).lower()
                
                # Check if it's a rate limit error
                if "rate limit" in error_msg or "quota" in error_msg:
                    wait_time = self.RETRY_DELAY * (2 ** attempt)  # Exponential backoff
                    print(f"⚠️ Rate limit hit. Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    continue
                
                # Check if it's a temporary error
                if "timeout" in error_msg or "connection" in error_msg:
                    if attempt < self.MAX_RETRIES - 1:
                        print(f"⚠️ Temporary error. Retrying... (attempt {attempt + 1}/{self.MAX_RETRIES})")
                        time.sleep(self.RETRY_DELAY)
                        continue
                
                # If it's a permanent error or last attempt, raise
                if attempt == self.MAX_RETRIES - 1:
                    raise Exception(f"LLM request failed after {self.MAX_RETRIES} attempts: {e}")
                
        raise Exception("Unexpected error in create_completion")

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
        groq_messages = []
        for msg in messages:
            m = {"role": msg["role"], "content": msg.get("content", "")}
            if "tool_calls" in msg:
                m["tool_calls"] = msg["tool_calls"]
            if msg["role"] == "tool":
                m["tool_call_id"] = msg.get("tool_call_id")
            groq_messages.append(m)

        groq_tools = tools if tools else None

        return self.groq_client.chat.completions.create(
            model=self.model_name,
            messages=groq_messages,
            tools=groq_tools,
            temperature=config.LLM_TEMPERATURE,
            max_tokens=config.LLM_MAX_TOKENS,
            stream=stream
        )

    def _strip_defaults(self, schema: dict):
        """Recursively strip 'default' fields from JSON schema."""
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
        try:
            if self.provider == "gemini":
                return self._parse_gemini_tool_calls(response)
            else:
                return self._parse_groq_tool_calls(response)
        except Exception as e:
            print(f"⚠️ Error parsing tool calls: {e}")
            return []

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
        except (AttributeError, IndexError) as e:
            print(f"⚠️ No tool calls found in Gemini response: {e}")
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
        except (AttributeError, IndexError) as e:
            print(f"⚠️ No tool calls found in Groq response: {e}")
        return tool_calls

    def get_response_content(self, response) -> str:
        """Extract text content based on provider."""
        try:
            if self.provider == "gemini":
                parts = response.candidates[0].content.parts
                return "".join([p.text for p in parts if p.text]).strip()
            else:
                return response.choices[0].message.content or ""
        except (AttributeError, IndexError, ValueError) as e:
            print(f"⚠️ Error extracting response content: {e}")
            return ""


# Create global improved LLM client
llm_client_improved = LLMClientImproved()
