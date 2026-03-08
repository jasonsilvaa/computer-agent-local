# computer-agent-local/app.py
"""
Gradio UI for the local computer agent.
User types a natural language task; the agent runs and the result is shown in the console output.
"""

import logging
import gradio as gr

from agent import create_agent, run_task

# Ensure logging goes to console so Gradio can show activity
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# Create agent once at startup (reuse across submissions)
_agent = None


def get_agent():
    global _agent
    if _agent is None:
        _agent = create_agent()
    return _agent


def run_agent_task(task: str) -> str:
    """Gradio submit handler: run the task and return the agent result for the console output."""
    if not task or not task.strip():
        return "Please enter a task."
    try:
        agent = get_agent()
        result = run_task(agent, task)
        return result
    except Exception as e:
        logger.exception("run_agent_task failed")
        return f"Error: {e}"


def build_ui():
    """Build the Gradio interface: text input for task + console output for result."""
    with gr.Blocks(
        title="Computer Agent (Local)",
        theme=gr.themes.Soft(),
    ) as demo:
        gr.Markdown(
            """
            # Computer Agent (Local)
            Run natural language tasks on this machine. The agent can take screenshots, search the web,
            list/open files, and control the mouse/keyboard. Powered by **Ollama** (qwen2.5-coder:7b) and **smolagents**.
            **Dica:** Use tarefas simples primeiro (ex: "Tire um print da tela", "Pesquise no Google por notícias de IA").
            """
        )
        with gr.Row():
            task_input = gr.Textbox(
                label="Task",
                placeholder="e.g. Take a screenshot of my screen | Search the web for latest AI news | List files in my Documents folder | Move the mouse to the center of the screen",
                lines=2,
                scale=3,
            )
            submit_btn = gr.Button("Run", variant="primary", scale=1)
        console_output = gr.Textbox(
            label="Agent result",
            lines=12,
            max_lines=20,
            interactive=False,
        )
        submit_btn.click(
            fn=run_agent_task,
            inputs=[task_input],
            outputs=[console_output],
        )
        task_input.submit(
            fn=run_agent_task,
            inputs=[task_input],
            outputs=[console_output],
        )
    return demo


if __name__ == "__main__":
    demo = build_ui()
    demo.launch(
        server_name="127.0.0.1",  # local only
        server_port=7860,
        share=False,
    )
