"""Essentially the header file of tools"""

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



# ===> Header Files <=== #

class FlightInput(BaseModel):
    destination_city: str = Field(
        description=(
            "The destination city the user plans to travel to, in English, "
            "e.g. 'Tokyo'. Single city name only. The origin is always "
            "Singapore and must NOT be included here."
        )
    )


class PlaceInput(BaseModel):
    city: str = Field(
        description=(
            "The city the user wants to learn about, in English, "
            "e.g. 'Tokyo', 'Paris'. Translate from other languages "
            "(东京 -> 'Tokyo'). Must be a single city name only, "
            "no country, no extra words."
        )
    )


class ChatInput(BaseModel):
    message: str = Field(
        description="The user's original message, passed through unchanged."
    )











