from typing import List, Dict, Optional
from datetime import datetime
from textual.containers import Vertical
from textual.widgets import ListView, ListItem, Label, Static
from textual.reactive import reactive


class QueryHistory(Vertical):
    """Query history widget"""

    history_count = reactive(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.queries: List[Dict] = []

    def compose(self):
        yield Label("Query History", classes="history-title")
        yield Static("No queries in history", id="history-empty", classes="empty-state")
        yield ListView(id="history-list", classes="hidden")

    def add_query(
        self,
        query: str,
        status: str = "success",
        execution_time: float = 0.0,
        row_count: int = 0,
        timestamp: Optional[datetime] = None
    ) -> None:
        """Add a query to the history"""
        if timestamp is None:
            timestamp = datetime.now()

        query_entry = {
            "query": query,
            "status": status,
            "execution_time": execution_time,
            "row_count": row_count,
            "timestamp": timestamp,
        }

        self.queries.insert(0, query_entry)  # Add to beginning
        self.history_count = len(self.queries)

        # Keep only last 100 queries
        if len(self.queries) > 100:
            self.queries = self.queries[:100]

        self.refresh_list()

    def refresh_list(self) -> None:
        """Refresh the history list display"""
        history_list = self.query_one("#history-list", ListView)
        empty_state = self.query_one("#history-empty")

        if not self.queries:
            empty_state.remove_class("hidden")
            history_list.add_class("hidden")
            return

        empty_state.add_class("hidden")
        history_list.remove_class("hidden")

        # Clear existing items
        history_list.clear()

        # Add history items
        for i, entry in enumerate(self.queries):
            item_widget = self.create_history_item(entry, i)
            history_list.append(item_widget)

    def create_history_item(self, entry: Dict, index: int) -> ListItem:
        """Create a history list item widget"""
        query_preview = entry["query"][:50] + "..." if len(entry["query"]) > 50 else entry["query"]
        query_preview = query_preview.replace("\n", " ").strip()

        timestamp_str = entry["timestamp"].strftime("%H:%M:%S")
        status_icon = "✅" if entry["status"] == "success" else "❌"
        execution_info = f"{entry['execution_time']:.2f}s"
        if entry["row_count"] > 0:
            execution_info += f" • {entry['row_count']} rows"

        item_text = f"{status_icon} {timestamp_str} • {execution_info}\n{query_preview}"

        return ListItem(Label(item_text), id=f"history-item-{index}")

    def on_list_view_selected(self, event) -> None:
        """Handle history item selection"""
        if event.item and event.item.id:
            index = int(event.item.id.split("-")[-1])
            if 0 <= index < len(self.queries):
                selected_query = self.queries[index]
                self.post_message(HistoryQuerySelected(selected_query))

    def clear_history(self) -> None:
        """Clear all query history"""
        self.queries = []
        self.history_count = 0
        self.refresh_list()

    def export_history(self, format: str = "json") -> str:
        """Export query history"""
        # TODO: Implement export functionality
        pass


class HistoryQuerySelected:
    """Message sent when a history query is selected"""
    def __init__(self, query_data: Dict):
        self.query_data = query_data