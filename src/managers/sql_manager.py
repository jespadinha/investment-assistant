"""
SQL Search Handler
Manages database connection and Text-to-SQL agent.
Receives natural language queries from orchestrator.
"""

import sqlite3
import re
import logging
from pathlib import Path
import pandas as pd
from typing import Any
from jinja2 import Environment, FileSystemLoader
from google import genai
from google.genai import types
from src.datamodels.datamodels import DatabaseSource, QueryResponse

# Create a logger for this module
logger = logging.getLogger(__name__)

class SQLSearchHandler:
    """
    Handles all SQL search operations with Text-to-SQL agent.
    Receives natural language queries from orchestrator.
    """
    
    def __init__(
        self,
        gemini_api_key: str,
        prompt_template_file: str = "sql_template.jinja",
        db_file: str = "my_database.db",
        model: str = "gemini-3-flash-preview"
    ):
        """
        Initialize database connection and Text-to-SQL agent.
        
        Args:
            db_file: SQLite database
            gemini_api_key: Gemini API key for Text-to-SQL
            model: Model to use for Text-to-SQL conversion
            schema_info: Optional schema description (auto-extracted if None)
        """

        self.db_file = db_file
        # Initialize Gemini client for Text-to-SQL
        self.client = genai.Client(
            vertexai=True,
            api_key=gemini_api_key
        )
        self.model = model

        script_dir = Path(__file__).parent
        db_path = script_dir.parent / "databases" / db_file
        prompt_path = script_dir.parent / "prompts"
        # Load and render prompt template
        env = Environment(loader = FileSystemLoader(prompt_path))
        template = env.get_template(prompt_template_file)
        self.prompt_template = template.render()
        logger.info(f"[SQL Handler] Prompt template loaded from {prompt_template_file}")

        # Connect to database
        self.conn = sqlite3.connect(db_path)
        logger.info(f"[SQL Handler] Connected to database at {db_file}")
        
        # Get or set schema info
        self.schema_info = self._extract_schema()
        logger.info(f"[SQL Handler] Schema loaded")
    
    def _extract_schema(self) -> str:
        """
        Extract database schema for Text-to-SQL context.
        
        Returns:
            Schema description as string
        """
        cursor = self.conn.cursor()
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        schema_parts = []
        for table in tables:
            table_name = table[0]
            
            # Get table info
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            # Format schema
            col_info = []
            for col in columns:
                col_name = col[1]
                col_type = col[2]
                col_info.append(f"  - {col_name} ({col_type})")
            
            schema_parts.append(f"Table: {table_name}\n" + "\n".join(col_info))
        
        return "\n\n".join(schema_parts)
    
    def text_to_sql(self, natural_language_query: str) -> str:
        """
        Convert natural language query to SQL using LLM agent.
        
        This method receives the NATURAL LANGUAGE query from orchestrator
        and uses an agent to convert it to SQL.
        
        Args:
            natural_language_query: Natural language description from orchestrator
            
        Returns:
            SQL query string
        """
        logger.info(f"[SQL Agent] Converting to SQL: '{natural_language_query}'")
        config = types.GenerateContentConfig(
            system_instruction=self.prompt_template,
            response_mime_type="application/json",
            response_schema=QueryResponse
        )
        try:
            # Call LLM
            response = self.client.models.generate_content(
                model=self.model,
                contents=[natural_language_query],
                config=config
            )
            
            query = QueryResponse.model_validate_json(response.text)
            logger.info(f"[SQL Agent] Generated SQL: {query.query}")
            return query.query
        
        except Exception as e:
            logger.error(f"[SQL Agent] Error generating SQL: {e}")
            raise RuntimeError(f"Error generating SQL query: {str(e)}")             
    
    def execute_sql(self, sql_query: str) -> str:
        """
        Execute SQL query and return results.
        
        Args:
            sql_query: SQL query to execute
            
        Returns:
            List of result rows as dictionaries
        """
        cursor = self.conn.cursor()
        
        try:
            df = pd.read_sql_query(sql_query, self.conn)
            results = df.to_markdown(index=False)
            
            logger.info(f"[SQL Handler] Query returned {len(df)} rows")
            
            return {"results": results, "id": "db_1"}  # Include ID for citation purposes
            
        except Exception as e:
            logger.error(f"[SQL Handler] Error executing query: {e}")
            raise RuntimeError(f"Error executing SQL query: {str(e)}")
    
    def search(self, natural_language_query: str) -> dict[str, Any]:
        """
        Main search method called by orchestrator.
        
        Receives natural language query, converts to SQL, executes, and returns
        results with metadata for citations.
        
        Args:
            natural_language_query: Natural language query from orchestrator
            
        Returns:
            Dict with:
            - "results": List of result rows for LLM synthesis
            - "sources": List of DatabaseSource objects for citations
        """
        # Step 1: Convert to SQL
        sql_query = self.text_to_sql(natural_language_query)
        
        # Step 2: Execute query
        results = self.execute_sql(sql_query)
        
        # Step 3: Extract table name for metadata
        table_name = self._extract_table_name(sql_query)
        
        # Step 4: Build source metadata
        source = DatabaseSource(
            id="db_1",
            table=table_name,
            query=sql_query,
        )
        
        return {
            "results": results,
            "sources": [source]
        }
    
    def _extract_table_name(self, sql_query: str) -> str:
        """
        Extract table name from SQL query for metadata.
        
        Args:
            sql_query: SQL query string
            
        Returns:
            Table name or "unknown"
        """
        # Simple regex to extract table name from FROM clause
        match = re.search(r'FROM\s+(\w+)', sql_query, re.IGNORECASE)
        if match:
            return match.group(1)
        
        # Try to extract from other clauses if needed
        match = re.search(r'UPDATE\s+(\w+)', sql_query, re.IGNORECASE)
        if match:
            return match.group(1)
        
        return "unknown"
    
    
    def close(self):
        """Close database connection."""
        self.conn.close()
        logger.info("[SQL Handler] Connection closed")


if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    # Initialize handler
    handler = SQLSearchHandler(
        gemini_api_key=os.getenv("GOOGLE_CLOUD_API_KEY")
    )
    
    # Example queries from orchestrator
    test_queries = [
        "What is the target price for Tesla?",
        "Show me all tech stocks with P/E ratio greater than 20",
        "What are the top 5 stocks by dividend yield?",
        "Average market cap for healthcare sector"
    ]
    
    for query in test_queries:
        print("\n" + "="*80)
        print(f"NATURAL LANGUAGE QUERY: {query}")
        print("="*80)
        
        # Search (converts to SQL and executes)
        results = handler.search(query)
        
        print(f"\nRESULTS: {results['results']}")
        
        print(f"\nSOURCE (for citations):")
        for source in results["sources"]:
            print(f"  ID: {source.id}")
            print(f"  Table: {source.table}")
            print(f"  Query: {source.query}")
    
    # Close connection
    handler.close()
    