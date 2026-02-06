"""
Jarvis AI Agent - Core Agent Module
====================================
Main agent orchestration logic.
"""

from typing import Optional
from agent.llm import llm_client
from agent.conversation import conversation
import json
from tools.router import get_all_tools, execute_tool
from rich.console import Console

console = Console()


class JarvisAgent:
    """Main Jarvis AI Agent class."""
    
    def __init__(self):
        """Initialize the agent."""
        self.llm = llm_client
        self.conversation = conversation
        self.tools = get_all_tools()
    
    def process_message(self, user_input: str) -> str:
        """
        Process a user message and return the agent's response.
        """
        # Add user message to conversation
        self.conversation.add_user_message(user_input)
        
        # Get response from LLM
        response = self.llm.create_completion(
            messages=self.conversation.get_messages(),
            tools=self.tools
        )
        
        # Check for tool calls
        tool_calls = self.llm.parse_tool_calls(response)
        
        if tool_calls:
            # Process tool calls with a limit on recursion
            return self._process_tool_calls(response, tool_calls, iterations=0)
        else:
            # Regular text response
            content = self.llm.get_response_content(response)
            self.conversation.add_assistant_message(content)
            return content
    
    def _process_tool_calls(self, response, tool_calls: list, iterations: int = 0) -> str:
        """
        Process tool calls from the LLM response with recursion limit.
        """
        # Safety break: stop if we've reached the maximum number of iterations
        if iterations >= 5:
            console.print("[bold yellow]⚠️ Recursion limit reached. Stopping tool execution.[/bold yellow]")
            content = self.llm.get_response_content(response) or "I've reached a limit in my tool usage. How would you like to proceed?"
            self.conversation.add_assistant_message(content)
            return content

        # Add assistant message with tool calls to history
        content = self.llm.get_response_content(response)
        
        # Format tool calls for history
        history_tool_calls = [
            {
                "id": tc["id"],
                "type": "function",
                "function": {
                    "name": tc["name"],
                    "arguments": json.dumps(tc["arguments"])
                }
            }
            for tc in tool_calls
        ]
        
        self.conversation.add_assistant_message(content, tool_calls=history_tool_calls)
        
        # Track executed tools to detect simple loops in this iteration
        executed_in_this_round = []

        # Execute each tool and add results
        for tool_call in tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["arguments"]
            
            # Simple loop detection: if we already did this exact tool call in this round
            call_signature = f"{tool_name}({tool_args})"
            if call_signature in executed_in_this_round:
                console.print(f"[bold yellow]⚠️ Detected duplicate tool call in same round: {tool_name}. Skipping.[/bold yellow]")
                continue
            
            executed_in_this_round.append(call_signature)
            
            console.print(f"\n[dim]🔧 Executing tool: {tool_name}[/dim]")
            
            result = execute_tool(
                tool_name=tool_name,
                arguments=tool_args
            )
            
            self.conversation.add_tool_result(
                tool_call_id=tool_call["id"],
                tool_name=tool_name,
                result=result
            )
            
            console.print(f"[dim]✓ Tool completed[/dim]\n")
        
        # Get follow-up response from LLM
        follow_up = self.llm.create_completion(
            messages=self.conversation.get_messages(),
            tools=self.tools
        )
        
        # Check if there are more tool calls
        more_tool_calls = self.llm.parse_tool_calls(follow_up)
        if more_tool_calls:
            return self._process_tool_calls(follow_up, more_tool_calls, iterations + 1)
        
        # Return final text response
        content = self.llm.get_response_content(follow_up)
        if not content:
            content = "I've completed the task. How else can I help you?"
            
        self.conversation.add_assistant_message(content)
        return content
    
    def reset_conversation(self):
        """Reset the conversation history."""
        self.conversation.reset()
    
    def get_conversation_stats(self) -> dict:
        """Get statistics about the current conversation."""
        return {
            "messages": len(self.conversation.messages),
            "estimated_tokens": self.conversation.get_token_estimate()
        }


# Global singleton class definitions only
# main.py instantiates its own JarvisAgent
