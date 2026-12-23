import os, sys
import asyncio
from pydantic import BaseModel, Field
import yaml, json

from typing import Literal, Annotated, TypedDict
from typing import Any, Callable, Dict, List
from typing_extensions import TypedDict

from langchain.tools import tool
from langchain_core.tools import StructuredTool
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.messages import HumanMessageChunk, AIMessageChunk, SystemMessageChunk
from langchain_core.runnables import RunnableConfig, RunnableBinding

# from langchain_openai import ChatOpenAI
# from langchain_google_genai import ChatGoogleGenerativeAI

async def web_search_gen(search_query: str, config: RunnableConfig) -> str:
    """
    Conduct general web search using the provided search string

    Args:
        search_query: The search query string for conduct the general search

    Returns:
        Free-text string format of web retrieved results

    """
    pass


