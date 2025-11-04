from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, Container
from textual.widgets import Header, Footer, TabbedContent, TabPane
from textual.binding import Binding

from .widgets.query_editor import QueryEditor
from .widgets.results_table import ResultsTable
from .widgets.database_browser import DatabaseBrowser, TableSelected
from .widgets.query_history import QueryHistory, HistoryQuerySelected
from .widgets.status_bar import StatusBar
from .demo_client import DemoClient


class AthenaApp(App):
    """Main Athena TUI Application"""

    CSS_PATH = "styles/main.tcss"
    TITLE = "Aegis - SQL Query Terminal Client"

    BINDINGS = [
        Binding("ctrl+q", "quit", "Quit", key_display="^Q"),
        Binding("f9", "toggle_sidebar", "Toggle Sidebar", key_display="F9"),
        Binding("ctrl+r", "run_query", "Run Query", key_display="^R"),
        Binding("ctrl+n", "new_query", "New Query", key_display="^N"),
        Binding("ctrl+o", "open_query", "Open Query", key_display="^O"),
        Binding("ctrl+s", "save_query", "Save Query", key_display="^S"),
        Binding("f5", "refresh_databases", "Refresh", key_display="F5"),
    ]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.demo_client = DemoClient()
        self.current_database = "default"

    def compose(self) -> ComposeResult:
        """Create the main layout"""
        yield Header()

        with Horizontal():
            # Left sidebar with database browser and query history
            with Container(classes="sidebar", id="sidebar"):
                with TabbedContent(id="sidebar-tabs"):
                    with TabPane("Databases", id="db-tab"):
                        yield DatabaseBrowser(id="db-browser")
                    with TabPane("History", id="history-tab"):
                        yield QueryHistory(id="query-history")

            # Main content area
            with Vertical(id="main-content"):
                # Query editor
                yield QueryEditor(id="query-editor")

                # Results area
                with Container(id="results-container"):
                    yield ResultsTable(id="results-table")

        # Status bar at bottom
        yield StatusBar(id="status-bar")
        yield Footer()

    def action_toggle_sidebar(self) -> None:
        """Toggle the sidebar visibility"""
        sidebar = self.query_one("#sidebar")
        sidebar.toggle_class("hidden")

    def action_run_query(self) -> None:
        """Run the current query"""
        query_editor = self.query_one("#query-editor", QueryEditor)
        query_text = query_editor.get_query()
        if query_text.strip():
            self.call_after_refresh(self.run_athena_query, query_text)

    def action_new_query(self) -> None:
        """Create a new query"""
        query_editor = self.query_one("#query-editor", QueryEditor)
        query_editor.clear()

    def action_save_query(self) -> None:
        """Save the current query"""
        # TODO: Implement save functionality
        pass

    def action_open_query(self) -> None:
        """Open a saved query"""
        # TODO: Implement open functionality
        pass

    async def run_athena_query(self, query: str) -> None:
        """Execute a query"""
        status_bar = self.query_one("#status-bar", StatusBar)
        results_table = self.query_one("#results-table", ResultsTable)
        query_history = self.query_one("#query-history", QueryHistory)

        try:
            status_bar.set_status("Running query...", "working")

            # Execute the query
            result = await self.demo_client.execute_query(
                query=query,
                database=self.current_database
            )

            if result.status == "success":
                # Show results
                await results_table.show_results(
                    results=result.rows,
                    columns=result.columns,
                    execution_time=result.execution_time
                )

                # Update status bar
                status_bar.set_status("Query completed successfully", "success")
                status_bar.set_query_info(result.execution_time, result.row_count)

                # Add to history
                query_history.add_query(
                    query=query,
                    status="success",
                    execution_time=result.execution_time,
                    row_count=result.row_count
                )

            else:
                # Handle error
                error_msg = result.status.replace("error: ", "")
                status_bar.set_status(f"Query failed: {error_msg}", "error")

                # Add failed query to history
                query_history.add_query(
                    query=query,
                    status="failed",
                    execution_time=result.execution_time,
                    row_count=0
                )

        except Exception as e:
            status_bar.set_status(f"Query failed: {str(e)}", "error")
            query_history.add_query(
                query=query,
                status="failed",
                execution_time=0.0,
                row_count=0
            )

    async def on_mount(self) -> None:
        """Initialize the application"""
        await self.initialize_connection()

    async def initialize_connection(self) -> None:
        """Initialize connection and load databases"""
        status_bar = self.query_one("#status-bar", StatusBar)
        db_browser = self.query_one("#db-browser", DatabaseBrowser)

        try:
            status_bar.set_status("Connecting to demo database...", "working")

            # Test connection
            connected, message = await self.demo_client.test_connection()

            if connected:
                # Get connection info
                conn_info = self.demo_client.get_connection_info()
                status_bar.set_connection_info(conn_info['region'], conn_info['profile'])

                # Refresh databases
                await db_browser.refresh_databases()
                status_bar.set_status("Connected to demo database", "success")

            else:
                status_bar.set_status(f"Connection failed: {message}", "error")

        except Exception as e:
            status_bar.set_status(f"Failed to connect: {str(e)}", "error")

    def action_refresh_databases(self) -> None:
        """Refresh the database list"""
        db_browser = self.query_one("#db-browser", DatabaseBrowser)
        self.call_after_refresh(db_browser.refresh_databases)

    def on_table_selected(self, message: TableSelected) -> None:
        """Handle table selection from database browser"""
        query_editor = self.query_one("#query-editor", QueryEditor)
        sample_query = f"SELECT * FROM {message.table_name} LIMIT 10;"
        query_editor.set_query(sample_query)

    def on_history_query_selected(self, message: HistoryQuerySelected) -> None:
        """Handle query selection from history"""
        query_editor = self.query_one("#query-editor", QueryEditor)
        query_editor.set_query(message.query_data['query'])


def run_app():
    """Run the Athena TUI application"""
    app = AthenaApp()
    app.run()