# src/chat.py
# Orchestrates the AutoGen group chat between all 4 agents

import autogen
import logging
from src.agents import create_agents
from src.parser import truncate_for_context

logger = logging.getLogger(__name__)


def run_analysis(paper_text: str) -> dict:
    """
    Run the multi-agent group chat to analyse a research paper.
    Returns structured results including full conversation log.
    """

    logger.info("Starting multi-agent research analysis")

    # truncate paper to fit context window
    paper_text = truncate_for_context(paper_text, max_chars=8000)

    # create agents
    reader, critic, implementer, summariser, proxy = create_agents()

    # conversation log
    conversation_log = []

    # callback to capture every message
    def message_callback(sender, message, recipient, silent):
        if isinstance(message, dict):
            content = message.get("content", "")
        else:
            content = str(message)

        if content and content.strip():
            entry = {
                "agent": sender.name,
                "message": content.strip()
            }
            conversation_log.append(entry)
            logger.info(f"{sender.name}: {content[:100]}...")

    # set up group chat
    group_chat = autogen.GroupChat(
        agents=[proxy, reader, critic, implementer, summariser],
        messages=[],
        max_round=10,
        speaker_selection_method="round_robin"
    )

    manager = autogen.GroupChatManager(
        groupchat=group_chat,
        llm_config={
            "model": "gpt-4o-mini",
            "api_key": __import__('os').getenv("OPENAI_API_KEY"),
            "temperature": 0.3,
        }
    )

    # start the conversation
    initial_message = f"""Please analyse this research paper thoroughly.

Each agent should contribute their expertise:
- Reader: extract and summarise the key content
- Critic: challenge the claims and score credibility
- Implementer: write a Python implementation sketch
- Summariser: provide the final verdict after all others

PAPER:
{paper_text}"""

    logger.info("Initiating group chat")

    try:
        proxy.initiate_chat(
            manager,
            message=initial_message
        )
    except Exception as e:
        logger.error(f"Group chat error: {str(e)}")

    # extract messages from group chat
    for msg in group_chat.messages:
        if msg.get("content") and msg.get("name"):
            if msg["name"] != "Orchestrator":
                conversation_log.append({
                    "agent": msg["name"],
                    "message": msg["content"].strip()
                })

    logger.info(f"Analysis complete — {len(conversation_log)} messages")

    # find summariser verdict
    verdict = ""
    for entry in reversed(conversation_log):
        if entry["agent"] == "Summariser":
            verdict = entry["message"]
            break

    return {
        "conversation": conversation_log,
        "verdict": verdict,
        "total_messages": len(conversation_log)
    }