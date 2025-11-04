import asyncio
import time
import random
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass


@dataclass
class QueryResult:
    """Query result data structure"""
    columns: List[str]
    rows: List[Dict[str, Any]]
    execution_time: float
    row_count: int
    query_execution_id: str
    status: str


class DemoClient:
    """Demo client with mock data for testing the UI"""

    def __init__(self):
        """Initialize the demo client"""
        self._demo_databases = {
            "default": {
                "users": {
                    "columns": [
                        {"name": "user_id", "type": "bigint"},
                        {"name": "username", "type": "varchar"},
                        {"name": "email", "type": "varchar"},
                        {"name": "created_at", "type": "timestamp"},
                        {"name": "status", "type": "varchar"},
                    ],
                    "rows": [
                        {"user_id": 1, "username": "alice", "email": "alice@example.com", "created_at": "2024-01-15 10:30:00", "status": "active"},
                        {"user_id": 2, "username": "bob", "email": "bob@example.com", "created_at": "2024-01-16 14:20:00", "status": "active"},
                        {"user_id": 3, "username": "charlie", "email": "charlie@example.com", "created_at": "2024-01-17 09:15:00", "status": "inactive"},
                        {"user_id": 4, "username": "diana", "email": "diana@example.com", "created_at": "2024-01-18 16:45:00", "status": "active"},
                        {"user_id": 5, "username": "eve", "email": "eve@example.com", "created_at": "2024-01-19 11:20:00", "status": "pending"},
                    ]
                },
                "orders": {
                    "columns": [
                        {"name": "order_id", "type": "bigint"},
                        {"name": "user_id", "type": "bigint"},
                        {"name": "product_name", "type": "varchar"},
                        {"name": "quantity", "type": "int"},
                        {"name": "price", "type": "decimal"},
                        {"name": "order_date", "type": "timestamp"},
                    ],
                    "rows": [
                        {"order_id": 101, "user_id": 1, "product_name": "Widget A", "quantity": 2, "price": 29.99, "order_date": "2024-01-20 10:00:00"},
                        {"order_id": 102, "user_id": 1, "product_name": "Widget B", "quantity": 1, "price": 49.99, "order_date": "2024-01-21 14:30:00"},
                        {"order_id": 103, "user_id": 2, "product_name": "Widget A", "quantity": 3, "price": 29.99, "order_date": "2024-01-22 09:15:00"},
                        {"order_id": 104, "user_id": 3, "product_name": "Widget C", "quantity": 1, "price": 79.99, "order_date": "2024-01-23 16:20:00"},
                        {"order_id": 105, "user_id": 4, "product_name": "Widget B", "quantity": 2, "price": 49.99, "order_date": "2024-01-24 11:45:00"},
                    ]
                },
                "products": {
                    "columns": [
                        {"name": "product_id", "type": "bigint"},
                        {"name": "name", "type": "varchar"},
                        {"name": "category", "type": "varchar"},
                        {"name": "price", "type": "decimal"},
                        {"name": "stock", "type": "int"},
                    ],
                    "rows": [
                        {"product_id": 1, "name": "Widget A", "category": "Electronics", "price": 29.99, "stock": 100},
                        {"product_id": 2, "name": "Widget B", "category": "Electronics", "price": 49.99, "stock": 50},
                        {"product_id": 3, "name": "Widget C", "category": "Electronics", "price": 79.99, "stock": 25},
                        {"product_id": 4, "name": "Gadget X", "category": "Accessories", "price": 19.99, "stock": 200},
                        {"product_id": 5, "name": "Gadget Y", "category": "Accessories", "price": 39.99, "stock": 150},
                    ]
                }
            },
            "analytics": {
                "events": {
                    "columns": [
                        {"name": "event_id", "type": "bigint"},
                        {"name": "event_type", "type": "varchar"},
                        {"name": "user_id", "type": "bigint"},
                        {"name": "timestamp", "type": "timestamp"},
                        {"name": "properties", "type": "json"},
                    ],
                    "rows": [
                        {"event_id": 1001, "event_type": "page_view", "user_id": 1, "timestamp": "2024-01-25 10:00:00", "properties": '{"page": "/home"}'},
                        {"event_id": 1002, "event_type": "click", "user_id": 1, "timestamp": "2024-01-25 10:01:00", "properties": '{"button": "signup"}'},
                        {"event_id": 1003, "event_type": "page_view", "user_id": 2, "timestamp": "2024-01-25 10:05:00", "properties": '{"page": "/products"}'},
                    ]
                },
                "metrics": {
                    "columns": [
                        {"name": "metric_id", "type": "bigint"},
                        {"name": "metric_name", "type": "varchar"},
                        {"name": "value", "type": "double"},
                        {"name": "date", "type": "date"},
                    ],
                    "rows": [
                        {"metric_id": 1, "metric_name": "daily_active_users", "value": 1250.0, "date": "2024-01-25"},
                        {"metric_id": 2, "metric_name": "revenue", "value": 5420.50, "date": "2024-01-25"},
                        {"metric_id": 3, "metric_name": "page_views", "value": 8540.0, "date": "2024-01-25"},
                    ]
                }
            }
        }

    async def test_connection(self) -> Tuple[bool, str]:
        """Test the connection (always succeeds in demo mode)"""
        await asyncio.sleep(0.5)  # Simulate connection delay
        return True, "Connected to demo database"

    async def get_databases(self) -> List[str]:
        """Get list of available databases"""
        await asyncio.sleep(0.3)  # Simulate network delay
        return sorted(self._demo_databases.keys())

    async def get_tables(self, database: str) -> List[str]:
        """Get list of tables in a database"""
        await asyncio.sleep(0.2)  # Simulate network delay
        if database in self._demo_databases:
            return sorted(self._demo_databases[database].keys())
        return []

    async def get_table_columns(self, database: str, table: str) -> List[Dict[str, str]]:
        """Get columns for a specific table"""
        await asyncio.sleep(0.2)  # Simulate network delay
        if database in self._demo_databases:
            if table in self._demo_databases[database]:
                return self._demo_databases[database][table]["columns"]
        return []

    async def execute_query(
        self,
        query: str,
        database: str = "default"
    ) -> QueryResult:
        """Execute a query (demo mode - parses simple SELECT queries)"""
        start_time = time.time()
        
        # Simulate query execution time
        await asyncio.sleep(random.uniform(0.5, 1.5))
        
        query_lower = query.lower().strip()
        query_execution_id = f"demo-{int(time.time())}"
        
        # Handle simple SELECT queries
        if query_lower.startswith("select"):
            # Parse table name from query
            table_name = None
            for db_name, tables in self._demo_databases.items():
                for tbl_name in tables:
                    if tbl_name in query_lower:
                        table_name = tbl_name
                        if database == db_name or database == "default":
                            database = db_name
                            break
                if table_name:
                    break
            
            if table_name and database in self._demo_databases:
                if table_name in self._demo_databases[database]:
                    table_data = self._demo_databases[database][table_name]
                    columns = [col["name"] for col in table_data["columns"]]
                    rows = table_data["rows"]
                    
                    # Handle LIMIT clause
                    if "limit" in query_lower:
                        try:
                            limit_str = query_lower.split("limit")[1].strip().split()[0]
                            limit = int(limit_str)
                            rows = rows[:limit]
                        except (ValueError, IndexError):
                            pass
                    
                    # Handle WHERE clause (simple string matching)
                    if "where" in query_lower:
                        where_part = query_lower.split("where")[1].split("limit")[0] if "limit" in query_lower else query_lower.split("where")[1]
                        filtered_rows = []
                        for row in rows:
                            # Simple string matching for demo
                            if any(str(value).lower() in where_part.lower() for value in row.values()):
                                filtered_rows.append(row)
                        rows = filtered_rows
                    
                    execution_time = time.time() - start_time
                    return QueryResult(
                        columns=columns,
                        rows=rows,
                        execution_time=execution_time,
                        row_count=len(rows),
                        query_execution_id=query_execution_id,
                        status="success"
                    )
            
            # If no matching table, return empty result
            execution_time = time.time() - start_time
            return QueryResult(
                columns=[],
                rows=[],
                execution_time=execution_time,
                row_count=0,
                query_execution_id=query_execution_id,
                status="success"
            )
        
        # For other queries, return success with empty result
        execution_time = time.time() - start_time
        return QueryResult(
            columns=[],
            rows=[],
            execution_time=execution_time,
            row_count=0,
            query_execution_id=query_execution_id,
            status="success"
        )

    def get_connection_info(self) -> Dict[str, str]:
        """Get current connection information"""
        return {
            'region': 'demo',
            'profile': 'demo',
            'output_location': 'Demo Mode'
        }

