import argparse
from src.bootstrap import main as bootstrap
from src.pipeline import run_pipeline

def main():
    parser = argparse.ArgumentParser(description="Enterprise Retail & Customer Intelligence Platform")
    parser.add_argument("command", choices=["init", "etl", "all"], help="init database, run ETL, or both")
    args = parser.parse_args()
    if args.command in ("init", "all"):
        bootstrap()
    if args.command in ("etl", "all"):
        result = run_pipeline()
        print(f"Loaded {result['sales']} sales rows and {result['reviews']} reviews.")

if __name__ == "__main__":
    main()
