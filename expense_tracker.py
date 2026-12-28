import sys
from pathlib import Path


if __name__ == "__main__":
    # Keep the original launch command working while opening the upgraded app.
    fintrack_directory = Path(__file__).resolve().parent / "FinTrack"
    sys.path.insert(0, str(fintrack_directory))
    from main import main

    main()
