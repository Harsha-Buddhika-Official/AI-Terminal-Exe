import re

def extract_code_blocks(text: str) -> list[dict]:
    """
    Finds all markdown-style code blocks (```language ... ```) in a
    block of text and returns them as a list of dicts with the
    detected language and the code content.
    """
    pattern = r"```(\w*)\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)

    code_blocks = []
    for language, code in matches:
        code_blocks.append({
            "language": language if language else "text",
            "code": code.strip(),
        })

    return code_blocks