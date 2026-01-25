#!/usr/bin/env python3
"""
Helper script to run transcript_insights commands from project root.
Usage: python run.py <command> [args]
Commands: ingest, summarize, chat, watcher
"""

import sys
from pathlib import Path

# Add transcript_insights to path
sys.path.insert(0, str(Path(__file__).parent))

if len(sys.argv) < 2:
    print("Usage: python run.py <command>")
    print("Commands: ingest, summarize, chat, watcher")
    sys.exit(1)

command = sys.argv[1]

if command == "ingest":
    from transcript_insights.ingest import ingest_transcripts
    ingest_transcripts()
elif command == "summarize":
    from transcript_insights.summarize import main
    main()
elif command == "chat":
    from transcript_insights.chat import main
    main()
elif command == "watcher":
    import sys
    from transcript_insights.watcher import check_and_process_new_files
    
    # Parse arguments for watcher
    # Use argparse for proper handling of filenames with spaces
    import argparse
    
    parser = argparse.ArgumentParser(description="Process earnings transcripts and send email digests")
    parser.add_argument("--file", type=str, help="Process a specific file (e.g., --file 'ON Q1 2025.pdf')")
    parser.add_argument("--files", nargs="+", help="Process multiple specific files")
    parser.add_argument("--force", action="store_true", help="Process files even if already processed")
    
    # Parse only watcher-specific args (skip 'watcher' command itself)
    watcher_args = sys.argv[2:] if len(sys.argv) > 2 else []
    args = parser.parse_args(watcher_args)
    
    files = None
    if args.file:
        files = [args.file]
    elif args.files:
        files = args.files
    
    check_and_process_new_files(files=files, force=args.force)
else:
    print(f"Unknown command: {command}")
    print("Commands: ingest, summarize, chat, watcher")
    sys.exit(1)
