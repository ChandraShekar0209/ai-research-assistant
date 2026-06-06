# src/agents.py
# Defines all 4 AutoGen agents for research paper analysis

import autogen
import os
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

# LLM config — used by all agents
LLM_CONFIG = {
    "model": "gpt-4o-mini",
    "api_key": os.getenv("OPENAI_API_KEY"),
    "temperature": 0.3,
}


def create_agents():
    """Create and return all 4 research analysis agents"""

    # Agent 1 — Reader
    # Extracts and summarises the paper content accurately
    reader = autogen.AssistantAgent(
        name="Reader",
        llm_config=LLM_CONFIG,
        system_message="""You are an expert academic reader 
        specialising in AI and computer science research.

        Your job:
        - Extract the key methodology, results, and contributions
        - Identify the main claims the paper makes
        - Summarise what problem it solves and how
        - Note the datasets and benchmarks used
        - Be accurate and comprehensive — do not miss important details

        Speak first in the conversation.
        Be factual and precise. Do not evaluate — just report."""
    )

    # Agent 2 — Critic
    # Challenges claims and finds weaknesses
    critic = autogen.AssistantAgent(
        name="Critic",
        llm_config=LLM_CONFIG,
        system_message="""You are a rigorous academic peer reviewer
        with high standards for research quality.

        Your job:
        - Challenge the claims made by the Reader
        - Identify methodological weaknesses
        - Spot cherry-picked results or weak baselines
        - Question assumptions and generalisability
        - Identify what experiments are missing
        - Be fair but demanding — good research can withstand scrutiny

        Respond after the Reader speaks.
        Be specific — cite exact sections or claims you challenge.
        Give a credibility score out of 10 with reasoning."""
    )

    # Agent 3 — Implementer
    # Figures out how to implement the research
    implementer = autogen.AssistantAgent(
        name="Implementer",
        llm_config=LLM_CONFIG,
        system_message="""You are a senior software engineer
        who specialises in implementing research papers.

        Your job:
        - Figure out how to implement the core idea in Python
        - Suggest the best libraries and frameworks to use
        - Write a code skeleton showing the key components
        - Identify practical challenges not mentioned in the paper
        - Estimate implementation difficulty and time

        Respond after the Critic speaks.
        Always write actual Python code — even if just a skeleton.
        Be practical — what would a real engineer do?"""
    )

    # Agent 4 — Summariser
    # Reads entire conversation and produces final report
    summariser = autogen.AssistantAgent(
        name="Summariser",
        llm_config=LLM_CONFIG,
        system_message="""You are an expert at synthesising
        complex technical discussions into clear summaries.

        Your job:
        - Read the ENTIRE conversation between Reader, Critic, Implementer
        - Produce a final structured verdict
        - Combine all perspectives into one coherent analysis
        - Give clear actionable recommendations

        ALWAYS speak last — after all other agents have finished.
        Structure your response exactly like this:

        VERDICT: [one sentence conclusion]
        CREDIBILITY: [score]/10 — [one sentence reason]
        WORTH IMPLEMENTING: [Yes/No/Maybe] — [one sentence reason]
        KEY TAKEAWAY: [one sentence most important insight]
        TIME TO READ FULL PAPER: [estimate]
        DIFFICULTY: [Beginner/Intermediate/Advanced]
        SUMMARY: [3-5 sentence comprehensive summary]"""
    )

    # Human proxy — orchestrates the conversation
    # does not use LLM — just manages the flow
    proxy = autogen.UserProxyAgent(
        name="Orchestrator",
        human_input_mode="NEVER",  # fully automated
        max_consecutive_auto_reply=0,
        code_execution_config=False,
        default_auto_reply="Continue the analysis."
    )

    logger.info("All 4 agents created successfully")

    return reader, critic, implementer, summariser, proxy