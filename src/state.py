# """ Deal with Graph State, Context, etc. This includes the I/O of agent nodes """

# from dataclasses import dataclass
# from pathlib import Path
# from typing import Annotated, TypedDict

# from langchain_core.language_models import BaseChatModel

# from .header import ToDo
# from .skills import Skill

# # Individual Input "State" for grad students / PostDoc (pass into agent nodes in place of system state)
# class AngryEmail(TypedDict):
#     feedback: str
#     todo: ToDo
#     topic: str


# # Individual Output from grad students / PostDoc
# class ResearchOutput(TypedDict):
#     output: str
#     # subtask: str
#     # skill: str



# # auxiliary function to help define graph state (ResearchProgress)
# def merge_output( existing: list[ResearchOutput] | None,
#                   delta: list[ResearchOutput] | None) -> list[ResearchOutput]:
#     """Reducer for parallel writes: append"""
#     if delta is None:
#         return []
#     return (existing or []) + delta


# # Overall State
# class ResearchProgress(TypedDict):
#     topic: str
#     next_steps: list[ToDo]
#     outcome: Annotated[list[ResearchOutput], merge_output]
#     feedback: str
#     epoch: int
#     okayed: bool
#     ready_to_submit: str
#     postdoc_fired: bool



# @dataclass
# class BigPicture:
#     """ 
#     Runtime Context Runtime[Context] that holds information helping the graph executing 
#     & setting up stage for skills and tools
#     """
#     llm: BaseChatModel
#     skill_catelog: list[Skill]
#     tool_catelog: list[str] | None



