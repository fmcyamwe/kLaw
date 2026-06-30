from datetime import date
from pydantic_ai import Agent, RunContext

#export OLLAMA_BASE_URL='http://localhost:11434/v1'
#export OLLAMA_API_KEY='your-api-key'  # required for Ollama Cloud

agent = Agent(
  'ollama:gemma4', #openai:gpt-5.2',
  deps_type=str,  
  instructions="",  
)

@agent.instructions  
def add_the_users_name(ctx: RunContext[str]) -> str: #add_the_date
  return f"The user's name is {ctx.deps}."

@agent.instructions
def add_the_date() -> str:  
  return f'The date is {date.today()}.'

async def get_daate() -> str:
  result = await agent.run('What is the date?', deps='Frank')
  #this was borkin...umm wasnt the return? umm think not cause it's synchronous?
  # agent.run_sync('What is the date?', deps='Frank') # borkin cause it's synchronous!
  
  return (result.output)

#result = agent.run_sync('What is the date?', deps='Frank')
#print(result.output)