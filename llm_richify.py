"""
LLM plugin for beautiful markdown rendering using Rich.

This plugin provides:
- Custom PromptExecutor for rich markdown rendering
- Custom ChatInterface with advanced input handling via prompt_toolkit
- Multi-line editing with cursor movement
- Command history (like bash/zsh/fish)
"""

import sys
import pathlib
from typing import Optional
import llm
from rich.console import Console, ConsoleOptions, RenderResult
from rich.live import Live
from rich.markdown import Markdown, Heading
from rich.style import Style
from rich.text import Text

try:
    from prompt_toolkit import PromptSession
    from prompt_toolkit.history import FileHistory
    from prompt_toolkit.key_binding import KeyBindings
    HAS_PROMPT_TOOLKIT = True
except ImportError:
    HAS_PROMPT_TOOLKIT = False

# Global configuration
MARKDOWN_KWARGS = {
    "code_theme": "ansi_dark",
    "justify": "left",
}

HEADING_STYLE = {
    "color": "blue",
}


class CustomHeading(Heading):
    """Custom headings to replace the gross centred defaults.
    Inspired by a tip from github.com/llimllib
    """

    def __rich_console__(
        self, console: Console, options: ConsoleOptions
    ) -> RenderResult:
        self.text.style = Style(**HEADING_STYLE)
        HMAP = {
            "h1": "#",
            "h2": "##",
            "h3": "###",
            "h4": "####",
            "h5": "#####",
            "h6": "######",
        }
        if self.tag in HMAP:
            self.text = Text(
                HMAP[self.tag] + " ",
                self.text.style,
            ).append(self.text)
        yield self.text


class RichifyPromptExecutor(llm.PromptExecutor):
    """
    Custom PromptExecutor that renders markdown output using Rich.

    This executor extends the default PromptExecutor to provide beautiful
    markdown rendering with real-time streaming support.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.console = Console(highlight=True)
        self.md_content = ""
        self.live: Optional[Live] = None

    def create_markdown(self, content: str) -> Markdown:
        """Create a Markdown object with consistent styling."""
        _md = Markdown(content, **MARKDOWN_KWARGS)
        _md.elements["heading_open"] = CustomHeading
        return _md

    def handle_streaming(self, response):
        """Handle streaming output with Rich markdown rendering."""
        try:
            with Live(
                self.create_markdown(""),
                console=self.console,
                refresh_per_second=10
            ) as live:
                self.live = live
                for chunk in response:
                    self.md_content += chunk
                    live.update(self.create_markdown(self.md_content))
                # Add a newline after streaming completes
                print("")
        except Exception as e:
            # Fallback to plain text if rendering fails
            sys.stderr.write(f"Rich rendering error: {e}\n")
            for chunk in response:
                print(chunk, end="")
                sys.stdout.flush()
            print("")

    async def handle_async_streaming(self, response):
        """Handle async streaming output with Rich markdown rendering."""
        try:
            with Live(
                self.create_markdown(""),
                console=self.console,
                refresh_per_second=10
            ) as live:
                self.live = live
                async for chunk in response:
                    self.md_content += chunk
                    live.update(self.create_markdown(self.md_content))
                # Add a newline after streaming completes
                print("")
        except Exception as e:
            # Fallback to plain text if rendering fails
            sys.stderr.write(f"Rich rendering error: {e}\n")
            async for chunk in response:
                print(chunk, end="")
                sys.stdout.flush()
            print("")

    def print_output(self, text: str):
        """Print non-streaming output with Rich markdown rendering."""
        try:
            md = self.create_markdown(text)
            self.console.print(md)
        except Exception as e:
            # Fallback to plain text if rendering fails
            sys.stderr.write(f"Rich rendering error: {e}\n")
            print(text)


class RichifyChatInterface(llm.ChatInterface):
    """
    Enhanced ChatInterface with prompt_toolkit support.

    Provides advanced input features:
    - Multi-line editing with cursor movement
    - Command history (saved to disk)
    - Emacs/Vi keybindings
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if HAS_PROMPT_TOOLKIT:
            # Set up history file
            history_file = llm.user_dir() / "richify_history.txt"
            self.session = PromptSession(history=FileHistory(str(history_file)))
        else:
            self.session = None

    def read_prompt(self) -> str:
        """Read a single prompt with history support."""
        if self.session and not self.in_multi:
            try:
                return self.session.prompt("> ")
            except (EOFError, KeyboardInterrupt):
                return "exit"
        else:
            # Fall back to default click.prompt for multi-line accumulation mode
            return super().read_prompt()

    def read_multiline_prompt(self) -> Optional[str]:
        """
        Read multi-line prompt using prompt_toolkit.

        This provides a full-featured editor with:
        - Cursor movement across lines (arrow keys, Ctrl-A/E, etc.)
        - History navigation
        - Multi-line editing
        """
        if not HAS_PROMPT_TOOLKIT:
            # No prompt_toolkit available, fall back to line-by-line
            return None

        try:
            # Use prompt_toolkit's multiline mode
            result = self.session.prompt(
                "> ",
                multiline=True,
                prompt_continuation="  ",
            )
            return result
        except (EOFError, KeyboardInterrupt):
            return "exit"


@llm.hookimpl
def register_prompt_executor(register):
    """Register the RichifyPromptExecutor for beautiful markdown output."""
    register(RichifyPromptExecutor)


@llm.hookimpl
def register_chat_interface(register):
    """Register the RichifyChatInterface for advanced input handling."""
    register(RichifyChatInterface)
