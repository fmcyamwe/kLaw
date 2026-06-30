"""Document Backend Pydantic Agent - Lean & Local"""

__provider__ = "ollama" #will use?

from app.agents.agent import (agent, get_daate)

__all__ = [ 
    "agent",
    "get_daate"
]