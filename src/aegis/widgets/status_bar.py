from textual.containers import Horizontal
from textual.widgets import Static
from textual.reactive import reactive


class StatusBar(Horizontal):
    """Status bar showing connection status and query information"""

    status_text = reactive("Ready")
    status_type = reactive("ready")  # ready, working, success, error, warning

    def compose(self):
        yield Static("Ready", id="status-message", classes="status-ready")
        yield Static("", id="connection-info", classes="connection-info")
        yield Static("", id="query-info", classes="query-info")

    def set_status(self, message: str, status_type: str = "ready") -> None:
        """Set the status message and type"""
        self.status_text = message
        self.status_type = status_type

        status_msg = self.query_one("#status-message")
        status_msg.update(message)

        # Remove all status classes
        status_msg.remove_class("status-ready")
        status_msg.remove_class("status-working")
        status_msg.remove_class("status-success")
        status_msg.remove_class("status-error")
        status_msg.remove_class("status-warning")

        # Add the appropriate class
        status_msg.add_class(f"status-{status_type}")

    def set_connection_info(self, region: str = "", profile: str = "") -> None:
        """Set connection information"""
        connection_info = self.query_one("#connection-info")
        if region and profile:
            connection_info.update(f"Demo: {profile} ({region})")
        elif region:
            connection_info.update(f"Demo: {region}")
        elif profile:
            connection_info.update(f"Demo: {profile}")
        else:
            connection_info.update("Demo Mode")

    def set_query_info(self, execution_time: float = 0.0, row_count: int = 0) -> None:
        """Set query execution information"""
        query_info = self.query_one("#query-info")
        if execution_time > 0 or row_count > 0:
            info_parts = []
            if execution_time > 0:
                info_parts.append(f"{execution_time:.2f}s")
            if row_count > 0:
                info_parts.append(f"{row_count} rows")
            query_info.update(" • ".join(info_parts))
        else:
            query_info.update("")