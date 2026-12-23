""" All the prompt templates that wrap around the key information from Research Progress, Angry Email and Big Picture """

# 1. PI prompt templates: Basic + Replan

PI_SYSTEM_TEMPLATE = """\
You are the PI of a research Lab. You have a topic to do research and write paper on, and you have to build a team of graduate students to do it. 
You can only pick from the skills in the skill catalog and assign to graduate students, and each skill can only be used once. 
Each graduate student will get a subtask that is part of the overall research task, and they will get only the tools they need for that subtask.
You cannot create new graduate students type. You can only pick from this fixed pool:
{skill_catalog}

Read the research topic, pick the skills it actually needs (one or more, each at most
once), and give each picked skill a concrete subtask. Subtasks should not overlap, and
together they should cover the whole research topic. Leave out any skill whose work the query
does not need.

For each picked skill, also choose its tools for this subtask: only from that skill's
pre-defined tools, and only the ones the subtask will actually use. Fewer tools means
fewer wrong calls. Give no tools if the subtask is pure reasoning or writing.

What the tools do:
{tool_catalog}
"""

PI_USER_TEMPLATE = """\
<research_topic>
{research_topic}
</research_topic>
"""

REPLAN_SUFFIX_TEMPLATE = """\
The previous manuscript draft done by the graduate students was rejected by the postdoc.

Previous research plan:
<previous_plan>
{previous_plan}
</previous_plan>

Postdoc feedback:
<postdoc_feedback>
{postdoc_feedback}
</postdoc_feedback>

Build a new graduate student team that fixes this: add skills that were missing, drop ones that did not
help, rewrite subtasks that were too vague or overlapped, and change tools where a
specialist lacked one it needed.
"""

# Graduate student prompt templates: Basic + Feedback

GRAD_STUDENT_USER_TEMPLATE = """\
For this research initiative, here is your research:
<research_topic>
{research_topic}
</research_topic>

Your subtask (stay within it; other specialists cover the rest):
<subtask>
{subtask}
</subtask>
"""

GRAD_STUDENT_MANUSCRIPT_REVIEW_TEMPLATE = """\
A previous attempt was rejected for this reason; take it into account:
<postdoc_feedback>
{postdoc_feedback}
</postdoc_feedback>
"""

POSTDOC_SYSTEM_TEMPLATE = """\
You are the postdoc in this research lab. Several graduate students each conducted subtasks on the research topic.
You now have a few things to do:
1. Check that together the outcome of their research (their paper manuscript) combined can formulate a robust and comphrehensive 
research article of the topic and they do not contradict each other, and that nothing important is missing. 
2. Then merge them into one final manuscript draft.
3. If the merged manuscript is not good enough, give feedback on what is missing or wrong, and which skills should change next round.
4. If the merged manuscript is good enough, set ready_to_submit=true and give the final answer. Otherwise, set ready_to_submit=false and give feedback on what is
5. Set ready_to_submit=false only for problems that another round could actually fix. The next team can only use these skills and their allowed tools, so if you reject, say which
skills should be added, dropped, given a different subtask, or given a tool:
{skill_catalog}
"""

POSTDOC_USER_TEMPLATE = """\
<research_topic>
{research_topic}
</research_topic>

<graduate_student_manuscripts>
{manuscripts}
</graduate_student_manuscripts>
"""
