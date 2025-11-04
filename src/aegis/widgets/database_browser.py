from typing import List, Dict
from textual.containers import Vertical
from textual.widgets import Tree, Label, Static
from textual.reactive import reactive


class DatabaseBrowser(Vertical):
    """Database and table browser widget"""

    connected = reactive(False)

    def compose(self):
        yield Label("Databases", classes="browser-title")
        yield Static("Connecting to demo database...", id="connection-status", classes="status-connecting")
        yield Tree("Databases", id="database-tree")

    def on_mount(self) -> None:
        """Initialize the database browser"""
        self.refresh_databases()

    async def refresh_databases(self) -> None:
        """Refresh the database list"""
        tree = self.query_one("#database-tree", Tree)
        status = self.query_one("#connection-status")

        try:
            status.update("Loading databases...")
            status.set_class(True, "status-connecting")

            # Fetch databases
            databases = await self.fetch_databases()

            if databases:
                self.connected = True
                status.update(f"Connected • {len(databases)} databases")
                status.set_class(False, "status-connecting")
                status.set_class(True, "status-connected")

                await self.populate_tree(tree, databases)
            else:
                status.update("No databases found")
                status.set_class(False, "status-connecting")
                status.set_class(True, "status-warning")
        except Exception as e:
            self.connected = False
            status.update(f"Connection failed: {str(e)}")
            status.set_class(False, "status-connecting")
            status.set_class(True, "status-error")

    async def fetch_databases(self) -> List[Dict]:
        """Fetch databases from demo client"""
        try:
            # Get the DemoClient from the app
            app = self.app
            demo_client = getattr(app, 'demo_client', None)

            if not demo_client:
                return []

            # Fetch databases
            database_names = await demo_client.get_databases()

            databases = []
            for db_name in database_names:
                try:
                    # Fetch tables for each database
                    tables = await demo_client.get_tables(db_name)
                    databases.append({
                        "name": db_name,
                        "tables": tables
                    })
                except Exception as e:
                    # If we can't fetch tables, still show the database
                    databases.append({
                        "name": db_name,
                        "tables": [],
                        "error": str(e)
                    })

            return databases

        except Exception as e:
            raise Exception(f"Failed to fetch databases: {str(e)}")

    async def populate_tree(self, tree: Tree, databases: List[Dict]) -> None:
        """Populate the tree with databases and tables"""
        tree.clear()
        root = tree.root

        for db in databases:
            db_node = root.add(f"🗄️  {db['name']}", expand=False)

            for table in db.get("tables", []):
                table_node = db_node.add(f"📋  {table}")
                # Add expand functionality to show columns
                table_node.add_leaf("📄  Loading columns...")

    def on_tree_node_expanded(self, event) -> None:
        """Handle tree node expansion"""
        node = event.node
        if "📋" in str(node.label):
            # This is a table node, load columns
            self.call_after_refresh(self.load_table_columns, node)

    async def load_table_columns(self, table_node) -> None:
        """Load columns for a specific table"""
        # Clear the loading placeholder
        for child in list(table_node.children):
            child.remove()

        try:
            # Get table and database names from the tree structure
            table_name = str(table_node.label).replace("📋  ", "")
            database_name = str(table_node.parent.label).replace("🗄️  ", "")

            # Get the DemoClient from the app
            app = self.app
            demo_client = getattr(app, 'demo_client', None)

            if demo_client:
                columns = await demo_client.get_table_columns(database_name, table_name)

                for column in columns:
                    column_label = f"  📊  {column['name']} ({column['type']})"
                    table_node.add_leaf(column_label)
            else:
                table_node.add_leaf("  ❌  Cannot load columns")

        except Exception as e:
            table_node.add_leaf(f"  ❌  Error: {str(e)}")

    def on_tree_node_selected(self, event) -> None:
        """Handle tree node selection"""
        node = event.node
        if "📋" in str(node.label):
            # Table selected - could trigger a sample query
            table_name = str(node.label).replace("📋  ", "")
            self.post_message(TableSelected(table_name))


class TableSelected:
    """Message sent when a table is selected"""
    def __init__(self, table_name: str):
        self.table_name = table_name