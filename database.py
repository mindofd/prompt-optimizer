"""
Database module for DSPy Prompt Optimizer.

This module provides SQLite database persistence for optimization results,
including functions to initialize the database, save optimization results,
and retrieve optimization history.

Key Features:
- SQLite database initialization with automatic schema creation
- Save optimization results with comprehensive metadata
- Retrieve optimization history with flexible filtering
- Get individual optimizations by ID
- Automatic data directory creation
"""

import sqlite3
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database configuration
DB_DIR = Path(__file__).parent / "data"
DB_PATH = DB_DIR / "optimizations.db"


def init_db() -> None:
    """
    Initialize the SQLite database with required tables.

    Creates the optimizations table with the following schema:
    - id: INTEGER PRIMARY KEY AUTOINCREMENT
    - original_prompt: TEXT NOT NULL
    - optimized_prompt: TEXT NOT NULL
    - task_type: TEXT
    - config: TEXT (JSON string)
    - metrics: TEXT (JSON string)
    - created_at: TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    Also creates an index on created_at for efficient recent queries.
    The data directory is created automatically if it doesn't exist.

    Raises:
        sqlite3.Error: If database creation or table creation fails
    """
    try:
        # Create data directory if it doesn't exist
        DB_DIR.mkdir(parents=True, exist_ok=True)
        logger.info(f"Ensured data directory exists: {DB_DIR}")

        # Connect to database (creates if doesn't exist)
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

            # Create optimizations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS optimizations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    original_prompt TEXT NOT NULL,
                    optimized_prompt TEXT NOT NULL,
                    task_type TEXT,
                    config TEXT,
                    metrics TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create index on created_at for efficient recent queries
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_created_at
                ON optimizations(created_at DESC)
            """)

            conn.commit()
            logger.info(f"Database initialized successfully at: {DB_PATH}")

    except sqlite3.Error as e:
        logger.error(f"Database initialization failed: {e}")
        raise


def save_optimization(
    original: str,
    optimized: str,
    task_type: str,
    config: Dict[str, Any],
    metrics: Dict[str, Any]
) -> int:
    """
    Save optimization result to the database.

    Args:
        original: The original prompt text
        optimized: The optimized prompt text
        task_type: The type of task (e.g., "Classification", "Summarization")
        config: Configuration dictionary used for optimization
        metrics: Metrics dictionary containing performance data

    Returns:
        The ID of the inserted record

    Raises:
        ValueError: If original or optimized prompt is empty
        sqlite3.Error: If database operation fails

    Example:
        >>> config = {"max_bootstrapped_demos": 3, "max_rounds": 1}
        >>> metrics = {"execution_time_seconds": 2.5, "original_length": 50}
        >>> opt_id = save_optimization(
        ...     original="Write a function",
        ...     optimized="Write a Python function that...",
        ...     task_type="Code Generation",
        ...     config=config,
        ...     metrics=metrics
        ... )
        >>> print(f"Saved optimization with ID: {opt_id}")
    """
    # Validation
    if not original or not original.strip():
        raise ValueError("Original prompt cannot be empty")
    if not optimized or not optimized.strip():
        raise ValueError("Optimized prompt cannot be empty")

    try:
        # Convert dictionaries to JSON strings
        config_json = json.dumps(config)
        metrics_json = json.dumps(metrics)

        # Insert into database
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO optimizations
                (original_prompt, optimized_prompt, task_type, config, metrics)
                VALUES (?, ?, ?, ?, ?)
            """, (original, optimized, task_type, config_json, metrics_json))

            conn.commit()

            # Get the ID of the inserted row
            inserted_id = cursor.lastrowid

            logger.info(f"Saved optimization with ID: {inserted_id}")
            return inserted_id

    except sqlite3.Error as e:
        logger.error(f"Failed to save optimization: {e}")
        raise


def get_history(limit: int = 10) -> List[Dict[str, Any]]:
    """
    Get recent optimizations from the database.

    Retrieves the most recent optimization records, ordered by creation date
    (newest first). JSON fields are automatically parsed into dictionaries.

    Args:
        limit: Maximum number of records to retrieve (default: 10)

    Returns:
        List of dictionaries containing optimization data with keys:
        - id: Record ID
        - original_prompt: Original prompt text
        - optimized_prompt: Optimized prompt text
        - task_type: Task type
        - config: Configuration dictionary
        - metrics: Metrics dictionary
        - created_at: Creation timestamp

    Raises:
        sqlite3.Error: If database query fails

    Example:
        >>> history = get_history(limit=5)
        >>> for opt in history:
        ...     print(f"{opt['id']}: {opt['task_type']} - {opt['created_at']}")
    """
    try:
        with sqlite3.connect(DB_PATH) as conn:
            # Use Row factory for dict-like access
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    id,
                    original_prompt,
                    optimized_prompt,
                    task_type,
                    config,
                    metrics,
                    created_at
                FROM optimizations
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))

            rows = cursor.fetchall()

            # Convert to list of dictionaries and parse JSON fields
            results = []
            for row in rows:
                result = dict(row)

                # Parse JSON fields
                try:
                    result['config'] = json.loads(result['config']) if result['config'] else {}
                except json.JSONDecodeError:
                    logger.warning(f"Failed to parse config JSON for ID {result['id']}")
                    result['config'] = {}

                try:
                    result['metrics'] = json.loads(result['metrics']) if result['metrics'] else {}
                except json.JSONDecodeError:
                    logger.warning(f"Failed to parse metrics JSON for ID {result['id']}")
                    result['metrics'] = {}

                results.append(result)

            logger.info(f"Retrieved {len(results)} optimization records")
            return results

    except sqlite3.Error as e:
        logger.error(f"Failed to retrieve history: {e}")
        raise


def get_optimization(id: int) -> Optional[Dict[str, Any]]:
    """
    Get a single optimization by ID.

    Retrieves a specific optimization record from the database.
    JSON fields are automatically parsed into dictionaries.

    Args:
        id: The ID of the optimization record to retrieve

    Returns:
        Dictionary containing optimization data with keys:
        - id: Record ID
        - original_prompt: Original prompt text
        - optimized_prompt: Optimized prompt text
        - task_type: Task type
        - config: Configuration dictionary
        - metrics: Metrics dictionary
        - created_at: Creation timestamp

        Returns None if no record found with the given ID.

    Raises:
        sqlite3.Error: If database query fails

    Example:
        >>> opt = get_optimization(5)
        >>> if opt:
        ...     print(f"Task: {opt['task_type']}")
        ...     print(f"Original: {opt['original_prompt']}")
        ...     print(f"Optimized: {opt['optimized_prompt']}")
        ... else:
        ...     print("Optimization not found")
    """
    try:
        with sqlite3.connect(DB_PATH) as conn:
            # Use Row factory for dict-like access
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    id,
                    original_prompt,
                    optimized_prompt,
                    task_type,
                    config,
                    metrics,
                    created_at
                FROM optimizations
                WHERE id = ?
            """, (id,))

            row = cursor.fetchone()

            if row is None:
                logger.info(f"No optimization found with ID: {id}")
                return None

            # Convert to dictionary and parse JSON fields
            result = dict(row)

            try:
                result['config'] = json.loads(result['config']) if result['config'] else {}
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse config JSON for ID {result['id']}")
                result['config'] = {}

            try:
                result['metrics'] = json.loads(result['metrics']) if result['metrics'] else {}
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse metrics JSON for ID {result['id']}")
                result['metrics'] = {}

            logger.info(f"Retrieved optimization with ID: {id}")
            return result

    except sqlite3.Error as e:
        logger.error(f"Failed to retrieve optimization {id}: {e}")
        raise


if __name__ == "__main__":
    """
    Example usage and testing of the database module.
    """
    print("Initializing database...")
    init_db()

    # Test data
    test_config = {
        "max_bootstrapped_demos": 3,
        "max_labeled_demos": 3,
        "max_rounds": 1,
        "timeout_seconds": 300
    }

    test_metrics = {
        "original_length": 30,
        "optimized_length": 150,
        "length_increase_ratio": 5.0,
        "execution_time_seconds": 2.5,
        "training_examples_used": 2
    }

    print("\nSaving test optimization...")
    opt_id = save_optimization(
        original="Write a sorting function",
        optimized="Create a Python function that implements an efficient sorting algorithm (e.g., quicksort or mergesort) with proper error handling, type hints, and comprehensive docstrings. Include unit tests to verify correctness.",
        task_type="Code Generation",
        config=test_config,
        metrics=test_metrics
    )
    print(f"Saved optimization with ID: {opt_id}")

    print("\nRetrieving optimization by ID...")
    opt = get_optimization(opt_id)
    if opt:
        print(f"Task Type: {opt['task_type']}")
        print(f"Original: {opt['original_prompt']}")
        print(f"Optimized: {opt['optimized_prompt'][:100]}...")
        print(f"Metrics: {opt['metrics']}")

    print("\nRetrieving history...")
    history = get_history(limit=5)
    print(f"Found {len(history)} records in history")
    for h in history:
        print(f"  ID {h['id']}: {h['task_type']} - {h['created_at']}")

    print("\nDatabase test completed successfully!")
