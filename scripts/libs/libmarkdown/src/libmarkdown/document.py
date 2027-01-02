_MAX_HEADING_DEPTH = 6


class MarkdownBuilder:
    def __init__(self) -> None:
        self._blocks: list[str] = []

    def heading(self, level: int, text: str) -> "MarkdownBuilder":
        if not 1 <= level <= _MAX_HEADING_DEPTH:
            raise ValueError(
                f"heading must be between 1 and {_MAX_HEADING_DEPTH}"
                f", got {level}"
            )
        self._blocks.append(f"{'#' * level} {text}")
        return self

    def paragraph(self, text: str) -> "MarkdownBuilder":
        self._blocks.append(text)
        return self

    def bullet_list(self, items: list[str]) -> "MarkdownBuilder":
        self._blocks.append("\n".join(f"- {item}" for item in items))
        return self

    def collapsed(self, title: str, text: str) -> "MarkdownBuilder":
        self._blocks.append("<details>")
        self._blocks.append(f"<summary>{title}</summary>")
        self._blocks.append(text)
        self._blocks.append("</details>")
        return self

    def code(self, text: str, language: str = "") -> "MarkdownBuilder":
        self._blocks.append(f"```{language}")
        self._blocks.append(text)
        self._blocks.append("```")
        return self

    def build(self) -> str:
        if not self._blocks:
            return ""
        return "\n\n".join(self._blocks) + "\n"
