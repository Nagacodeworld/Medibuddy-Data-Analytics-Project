"""Command-line entry point for the Phase 1, privacy-safe data inspection."""

try:  # Support both `python src/data_inspection.py` and package execution.
    from .data_loader import main
except ImportError:  # pragma: no cover - direct script execution
    from data_loader import main


if __name__ == "__main__":
    main()
