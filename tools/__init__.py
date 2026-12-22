import importlib
import pkgutil
from dataclasses import dataclass

from langchain_core.tools import BaseTool

# @dataclass(frozen=True)
# class ToolEntry:
#     name: str
#     tool: BaseTool
#     scopes: frozenset[str]  # tags for this tool, e.g. "read", "write", "analyze", etc.


# def get_tools(*, any_of: set[str] | list[str] | None = None) -> list[BaseTool]:
#     """Return registered tools matching any of the given scopes, or all if none given."""
#     allowed = {s.lower() for s in (any_of or ())}
#     if not allowed:
#         return [entry.tool for entry in _TOOL_REGISTRY.values()]
#     return [entry.tool for entry in _TOOL_REGISTRY.values() if entry.scopes & allowed]

# _TOOL_REGISTRY: dict[str, BaseTool] = {}
# def load_tools(*, clear_existing: bool = False) -> list[str]:
#     """Import all non-private modules under this package to populate the registry."""
#     if clear_existing:
#         _TOOL_REGISTRY.clear()

#     prefix = f"{__name__}."
#     for _, module_name, _ in pkgutil.walk_packages(__path__, prefix=prefix): 
#         # here __path__ is this directory ... and that is why we can simply `importlib.import_module(module_name)`
#         rel_parts = module_name.removeprefix(prefix).split(".")
#         if any(part.startswith("_") for part in rel_parts):
#             continue
#         this_module = importlib.import_module(module_name)
#         for attribute_value in vars(this_module).values():
#             # if the attribute is a BaseTool, then register it into the _TOOL_REGISTRY
#             if isinstance(attribute_value, BaseTool): 
#                 _TOOL_REGISTRY[attribute_value.name] = attribute_value

#     return list(_TOOL_REGISTRY.keys())


# def register_tool(
#     *scopes: str,
#     allow_overwrite: bool = False,
# ):
#     """decorator factory: register BaseTool, define tag/scope. E.g. @register_tool("read")"""
#     normalized_scopes = frozenset(s.strip().lower() for s in scopes if s.strip())
#     if not normalized_scopes:
#         raise ValueError("@register_tool needs at least one scope/tag, such as 'read' or 'write'")

#     def decorated(tool_obj: BaseTool) -> BaseTool:
#         if not isinstance(tool_obj, BaseTool):
#             raise TypeError(f"@register_tool only decorates `BaseTool`, but instead it received {type(tool_obj)}")

#         if tool_obj.name in _TOOL_REGISTRY and not allow_overwrite:
#             raise ValueError(f"Repated registration: tool name: '{tool_obj.name}'")

#         # Combine tags ... so that LangSmith one day can use it also + needed for callback
#         existing_tags = set(tool_obj.tags or [])
#         tool_obj.tags = sorted(existing_tags | set(normalized_scopes))

#         _TOOL_REGISTRY[tool_obj.name] = ToolEntry(
#             tool=tool_obj,
#             scopes=normalized_scopes,
#         )
#         return tool_obj

#     return decorated




## Comments: so basically at the top, reason for import `get_tools` is just to be able to add it into `__all__`
## such that both `load_tools` and `get_tools` can be imported by script outside of `tools` module in one shot
## Also, if we choose to `return get_tools()`, then the desired list of tools will be returned by this function
## `load_tools`. Hence on the outside, we can just `all_tools = load_tools()`.
## One more thing ... ICYMI, preparing this list

# __all__ = ["load_tools", "_TOOL_REGISTRY"]


# @dataclass(frozen=True)
# class ToolEntry:
#     name: str
#     tool_func: BaseTool



def build_tool_catalog(*, clear_existing: bool = False) -> dict[str, BaseTool]:
    """Import all non-private modules under this package to populate the registry."""

    _TOOL_CATALOG: dict[str, BaseTool] = {}

    if clear_existing:
        _TOOL_CATALOG.clear()

    prefix = f"{__name__}."
    for _, module_name, _ in pkgutil.walk_packages(__path__, prefix=prefix): 
        # here __path__ is this directory ... and that is why we can simply `importlib.import_module(module_name)`
        rel_parts = module_name.removeprefix(prefix).split(".")
        if any(part.startswith("_") for part in rel_parts):
            continue
        this_module = importlib.import_module(module_name)
        for attribute_value in vars(this_module).values():
            # if the attribute is a BaseTool, then register it into the _TOOL_REGISTRY
            if isinstance(attribute_value, BaseTool): 
                _TOOL_CATALOG[attribute_value.name] = attribute_value

    return _TOOL_CATALOG






