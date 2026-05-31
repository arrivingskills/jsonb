import json
import sys
import argparse
from typing import Any, List, Dict
from rich.console import Console
from rich.table import Table

def flatten_json(data: Any, prefix: str = "") -> Dict[str, str]:
    """Flatten a nested JSON object into a single-level dictionary."""
    items: Dict[str, str] = {}
    if isinstance(data, dict):
        for key, value in data.items():
            new_key = f"{prefix}{key}" if not prefix else f"{prefix}.{key}"
            if isinstance(value, (dict, list)):
                items.update(flatten_json(value, new_key))
            else:
                items[new_key] = str(value)
    elif isinstance(data, list):
        for i, value in enumerate(data):
            new_key = f"{prefix}[{i}]"
            if isinstance(value, (dict, list)):
                items.update(flatten_json(value, new_key))
            else:
                items[new_key] = str(value)
    else:
        items[prefix] = str(data)
    return items

def display_as_table(data: Any):
    console = Console()
    
    if not data:
        console.print("[yellow]Empty JSON data.[/yellow]")
        return

    table = Table()

    if isinstance(data, list):
        if not data:
            console.print("[yellow]Empty list.[/yellow]")
            return
        
        # Determine columns from the first object or all objects
        columns = set()
        rows = []
        for item in data:
            if isinstance(item, dict):
                flat_item = flatten_json(item)
                columns.update(flat_item.keys())
                rows.append(flat_item)
            else:
                columns.add("value")
                rows.append({"value": str(item)})
        
        sorted_columns = sorted(list(columns))
        for col in sorted_columns:
            table.add_column(col)
        
        for row in rows:
            table.add_row(*[row.get(col, "") for col in sorted_columns])
            
    elif isinstance(data, dict):
        table.add_column("Key")
        table.add_column("Value")
        flat_data = flatten_json(data)
        for key, value in flat_data.items():
            table.add_row(key, value)
    else:
        table.add_column("Value")
        table.add_row(str(data))

    console.print(table)

def main():
    parser = argparse.ArgumentParser(description="Browse JSON files as a table.")
    parser.add_argument("file", help="Path to the JSON file", nargs="?")
    args = parser.parse_args()

    if args.file:
        try:
            with open(args.file, 'r') as f:
                data = json.load(f)
            display_as_table(data)
        except FileNotFoundError:
            print(f"Error: File '{args.file}' not found.", file=sys.stderr)
            sys.exit(1)
        except json.JSONDecodeError:
            print(f"Error: Failed to decode JSON from '{args.file}'.", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"An unexpected error occurred: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        # Check if data is being piped in
        if not sys.stdin.isatty():
            try:
                data = json.load(sys.stdin)
                display_as_table(data)
            except json.JSONDecodeError:
                print("Error: Failed to decode JSON from stdin.", file=sys.stderr)
                sys.exit(1)
        else:
            parser.print_help()

if __name__ == "__main__":
    main()
