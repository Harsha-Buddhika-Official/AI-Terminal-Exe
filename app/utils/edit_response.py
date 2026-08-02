import re
from textwrap import indent


def format_ai_response(text: str) -> str:
    """
    Convert AI Markdown responses into a clean terminal-readable format.
    """

    lines = text.splitlines()
    output = []

    in_code = False
    code_lang = ""

    for line in lines:
        stripped = line.strip()

        # Detect code block start/end
        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                code_lang = stripped.replace("```", "").strip()

                output.append("")
                output.append("=" * 80)
                output.append(f" CODE ({code_lang.upper() if code_lang else 'TEXT'}) ")
                output.append("=" * 80)
            else:
                in_code = False
                output.append("=" * 80)
                output.append("")
            continue

        # Keep code unchanged
        if in_code:
            output.append("    " + line)
            continue

        # Remove block quote
        line = re.sub(r"^\s*>\s?", "", line)

        # Horizontal rule
        if re.fullmatch(r"-{3,}", stripped):
            output.append("")
            continue

        # Markdown headings
        heading = re.match(r"^(#{1,6})\s+(.*)", line)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2).strip()

            if level == 1:
                output.append("\n" + "=" * 80)
                output.append(title.upper())
                output.append("=" * 80)
            elif level == 2:
                output.append("\n" + title.upper())
                output.append("-" * len(title))
            else:
                output.append(f"\n▶ {title}")

            continue

        # Bold
        line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)

        # Italic
        line = re.sub(r"\*(.*?)\*", r"\1", line)

        # Inline code
        line = re.sub(r"`(.*?)`", r"[\1]", line)

        output.append(line)

    return "\n".join(output)

class StreamingResponseFormatter:
    """
    Formats AI response text as it streams in, chunk by chunk.
    Buffers incomplete lines so markdown syntax (bold, headings, code
    fences) that spans multiple chunks is never processed half-formed.
    Only complete lines are formatted and returned for display.
    """

    def __init__(self):
        self._line_buffer = ""
        self._in_code = False
        self._code_lang = ""

    def feed(self, chunk: str) -> str:
        """
        Add a new chunk of raw streamed text. Returns any complete,
        formatted lines that are now ready to display. Returns an
        empty string if no complete line is available yet.
        """
        self._line_buffer += chunk
        ready_output = []

        while "\n" in self._line_buffer:
            line, self._line_buffer = self._line_buffer.split("\n", 1)
            formatted_line = self._process_line(line)
            if formatted_line is not None:
                ready_output.append(formatted_line)

        if not ready_output:
            return ""

        return "\n".join(ready_output) + "\n"

    def flush(self) -> str:
        """
        Call this once streaming is fully finished, to process
        whatever partial line is still sitting in the buffer.
        """
        if self._line_buffer.strip() == "" and not self._line_buffer:
            return ""

        formatted_line = self._process_line(self._line_buffer)
        self._line_buffer = ""

        if formatted_line is None:
            return ""

        return formatted_line

    def _process_line(self, line: str):
        stripped = line.strip()

        if stripped.startswith("```"):
            if not self._in_code:
                self._in_code = True
                self._code_lang = stripped.replace("```", "").strip()
                return (
                    "\n" + "=" * 80 + "\n"
                    f" CODE ({self._code_lang.upper() if self._code_lang else 'TEXT'}) \n"
                    + "=" * 80
                )
            else:
                self._in_code = False
                return "=" * 80 + "\n"

        if self._in_code:
            return "    " + line

        line = re.sub(r"^\s*>\s?", "", line)

        if re.fullmatch(r"-{3,}", stripped):
            return ""

        heading = re.match(r"^(#{1,6})\s+(.*)", line)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2).strip()

            if level == 1:
                return "\n" + "=" * 80 + "\n" + title.upper() + "\n" + "=" * 80
            elif level == 2:
                return "\n" + title.upper() + "\n" + "-" * len(title)
            else:
                return f"\n▶ {title}"

        line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
        line = re.sub(r"\*(.*?)\*", r"\1", line)
        line = re.sub(r"`(.*?)`", r"[\1]", line)

        return line