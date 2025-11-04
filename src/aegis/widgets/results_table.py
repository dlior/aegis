from typing import List, Dict, Any, Optional
from textual.containers import Vertical
from textual.widgets import DataTable, Label, Static
from textual.reactive import reactive


class ResultsTable(Vertical):
    """Results table for displaying query results"""

    row_count = reactive(0)
    execution_time = reactive(0.0)

    def compose(self):
        yield Label("Query Results", classes="results-title")
        yield Static("No results to display", id="empty-state", classes="empty-state")
        yield DataTable(
            id="results-data-table",
            show_header=True,
            show_row_labels=False,
            zebra_stripes=True,
            classes="hidden"
        )

    async def show_results(
        self,
        results: List[Dict[str, Any]],
        columns: Optional[List[str]] = None,
        execution_time: float = 0.0
    ) -> None:
        """Display query results in the table"""
        data_table = self.query_one("#results-data-table", DataTable)
        empty_state = self.query_one("#empty-state")

        if not results:
            empty_state.update("No results to display")
            empty_state.remove_class("hidden")
            data_table.add_class("hidden")
            self.row_count = 0
            self.execution_time = execution_time
            return

        # Hide empty state and show table
        empty_state.add_class("hidden")
        data_table.remove_class("hidden")

        # Clear existing data
        data_table.clear(columns=True)

        # Add columns
        if columns:
            for col in columns:
                data_table.add_column(col, key=col)
        elif results:
            # Infer columns from first result
            for col in results[0].keys():
                data_table.add_column(col, key=col)

        # Add rows
        for row_data in results:
            row_values = []
            for col in data_table.columns:
                value = row_data.get(col.key, "")
                # Convert to string and handle None values
                if value is None:
                    row_values.append("")
                else:
                    row_values.append(str(value))
            data_table.add_row(*row_values)

        self.row_count = len(results)
        self.execution_time = execution_time

    def clear_results(self) -> None:
        """Clear the results table"""
        data_table = self.query_one("#results-data-table", DataTable)
        empty_state = self.query_one("#empty-state")

        data_table.clear(columns=True)
        data_table.add_class("hidden")
        empty_state.remove_class("hidden")
        empty_state.update("No results to display")

        self.row_count = 0
        self.execution_time = 0.0

    def export_results(self, format: str = "csv") -> str:
        """Export results in specified format"""
        # TODO: Implement export functionality
        pass