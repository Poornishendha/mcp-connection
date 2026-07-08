from dotenv import load_dotenv
load_dotenv()
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
import os

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
local_allowed_path = r"E:\Poornima\Upskill\my-projects\mcp-connection\sandbox"

# 1. Define the System Prompt telling the agent exactly what its role is
SYSTEM_PROMPT = """You are a helpful file manager and developer assistant. 
When asked to create files or folders locally, use the filesystem tool. 
When asked to interact with a repository, use the GitHub tool. 
Always perform tasks sequentially: 
1. Compute the requested math operations.
2. Create directories and save the results locally using the filesystem server.
3. Push or upload those changes to the specified GitHub repository."""

# Optional: Automatically create the directory if it doesn't exist
os.makedirs(local_allowed_path, exist_ok=True)

async def run_agent():
    # Setting up both servers (Make sure "/path/to/dir" is replaced with your real local path!)
    client = MultiServerMCPClient(
        {
            "github": {
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-github"],
                "env": { "GITHUB_PERSONAL_ACCESS_TOKEN": GITHUB_TOKEN},
                "transport": "stdio"
            },
            "filesystem": {
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", local_allowed_path],
                "transport": "stdio"
            }  
        }   
    )
    
    tools = await client.get_tools()
    
    # 2. Pass the SYSTEM_PROMPT to the agent
    agent = create_agent("openai:gpt-4o-mini", tools, system_prompt=SYSTEM_PROMPT)
    
    # 3. Task request in plain English
    user_instruction = (
        "Add the numbers 45 and 55 together. "
        "Create a new directory named 'math_results' in the filesystem. "
        "Save a file inside it named 'result.txt' containing the calculation. "
        "Finally, upload/push this new file to the repository Poornishendha/ai-claude-cli-developer."
    )
    
    print("Agent is processing the workflow...")
    response = await agent.ainvoke({"messages": user_instruction})
    print("\nFinal Agent Response:")
    print(response["messages"][-1].content)

if __name__ == "__main__":
    asyncio.run(run_agent())