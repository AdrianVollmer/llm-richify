# llm-richify

LLM plugin for beautiful markdown rendering using [Rich](https://github.com/Textualize/rich).

## Installation

Install this plugin in the same environment as [LLM](https://llm.datasette.io/).

```bash
llm install llm-richify
```

Or for development:

```bash
pip install -e /path/to/llm-richify
```

## Usage

Once installed, this plugin automatically enhances the output of `llm prompt`
commands with beautiful markdown rendering.

```bash
llm prompt "Write a markdown document with headers, code blocks, and lists"
```

The output will be rendered with:
- Syntax-highlighted code blocks
- Styled headers (left-aligned with # prefix)
- Properly formatted lists and other markdown elements
- Real-time streaming rendering for immediate visual feedback

## Features

- **Real-time streaming**: Markdown is rendered as it streams from the LLM
- **Custom heading styles**: Headers are left-aligned with # prefix for better readability
- **Syntax highlighting**: Code blocks are highlighted with the ansi_dark theme
- **Advanced input editing**: When using `llm chat`:
  - Multi-line editing with cursor movement (arrow keys work across lines)
  - Command history (Up/Down arrows to recall previous prompts, persisted across sessions)
  - Emacs/Vi keybindings support
  - Use `!multi` to enter advanced multi-line mode with full editing capabilities
- **Fallback support**: Automatically falls back to plain text if Rich rendering fails
- **Zero configuration**: Works automatically after installation

## How it works

This plugin registers two custom classes:

1. **RichifyPromptExecutor**: Extends LLM's default prompt execution to render
   output as beautifully formatted markdown using the Rich library.

2. **RichifyChatInterface**: Enhances the interactive chat experience with
   `prompt_toolkit`, providing advanced input editing, command history, and
   multi-line editing capabilities similar to modern shells like bash/zsh/fish.

## Credits

Inspired by the [richify](https://github.com/simonw/richify) tool and the discussion at https://github.com/simonw/llm/issues/12#issuecomment-2558147310.

Custom heading implementation based on a tip from [@llimllib](https://github.com/llimllib).
