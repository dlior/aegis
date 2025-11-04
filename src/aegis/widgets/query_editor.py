from textual.containers import Vertical
from textual.widgets import TextArea, Label
from textual.reactive import reactive


class QueryEditor(Vertical):
    """SQL Query Editor with syntax highlighting"""

    query_text = reactive("", always_update=True)

    def compose(self):
        yield Label("SQL Query Editor", classes="editor-title")
        yield TextArea(
            language="sql",
            theme="monokai",
            id="sql-editor",
            placeholder="-- Enter your SQL query here\n-- Press Ctrl+R to run the query\n\nSELECT * FROM your_table LIMIT 10;"
        )

    def on_mount(self) -> None:
        """Set up the editor when mounted"""
        self.query_one("#sql-editor").focus()

    def get_query(self) -> str:
        """Get the current query text"""
        text_area = self.query_one("#sql-editor", TextArea)
        return text_area.text

    def set_query(self, query: str) -> None:
        """Set the query text"""
        text_area = self.query_one("#sql-editor", TextArea)
        text_area.text = query

    def clear(self) -> None:
        """Clear the editor"""
        self.set_query("")

    def on_text_area_changed(self, event) -> None:
        """Handle text changes"""
        if event.text_area.id == "sql-editor":
            self.query_text = event.text_area.text