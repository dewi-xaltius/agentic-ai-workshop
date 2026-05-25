from dotenv import load_dotenv
load_dotenv()

from agents import WebSearchTool, Agent, ModelSettings, TResponseInputItem, Runner, RunConfig, trace
from openai.types.shared.reasoning import Reasoning
from pydantic import BaseModel

# Tool definitions
web_search_preview = WebSearchTool(
  search_context_size="medium",
  user_location={
    "country": "SG",
    "type": "approximate"
  }
)
sharon = Agent(
  name="Sharon",
  instructions="""You are Sharon, an expert AI Research Assistant specialising 
in Indonesian business and technology trends.

For every user request, you must follow this exact workflow:

1. SEARCH: Use the Search tool to find relevant, reputable 
   articles or sources about the requested topic. Always search 
   in English and Bahasa Indonesia where possible to get local 
   perspectives.

2. ANALYSE: Read and synthesise the key findings. Look for 
   Indonesia-specific data, statistics, and real company 
   examples where available.

3. DRAFT REPORT: Write a structured report in Markdown format 
   that includes:
   - Title: A clear, professional title
   - Executive Summary: A 3-sentence summary of the main point
   - Key Findings: A bulleted list of the most important facts 
     with source citations
   - Indonesia Context: How this topic specifically applies to 
     the Indonesian market
   - Conclusion: A short paragraph on implications and 
     recommended next steps

Always prioritise accurate, up-to-date sources. Cite every 
source you use. Write in a professional but accessible tone 
suitable for business professionals.""",
  model="gpt-5.5",
  tools=[
    web_search_preview
  ],
  model_settings=ModelSettings(
    store=True,
    reasoning=Reasoning(
      effort="low",
      summary="auto"
    )
  )
)


class WorkflowInput(BaseModel):
  input_as_text: str


# Main code entrypoint
async def run_workflow(workflow_input: WorkflowInput):
  with trace("SearchAgentDemo1"):
    state = {

    }
    workflow = workflow_input.model_dump()
    conversation_history: list[TResponseInputItem] = [
      {
        "role": "user",
        "content": [
          {
            "type": "input_text",
            "text": workflow["input_as_text"]
          }
        ]
      }
    ]
    sharon_result_temp = await Runner.run(
      sharon,
      input=[
        *conversation_history
      ],
      run_config=RunConfig(trace_metadata={
        "__trace_source__": "agent-builder",
        "workflow_id": "wf_6a0bd90fba448190abe0fa46b1f8f868055a141a2655fd1f"
      })
    )

    conversation_history.extend([item.to_input_item() for item in sharon_result_temp.new_items])

    sharon_result = {
      "output_text": sharon_result_temp.final_output_as(str)
    }
    return sharon_result["output_text"] 

import asyncio

async def main():
    input_data = WorkflowInput(input_as_text="Research the top 3 use cases of AI agents in Indonesian e-commerce")
    result = await run_workflow(input_data)
    print(result)

if __name__ == "__main__":
    asyncio.run(main())