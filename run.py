"""
run.py
Entry-point CLI for the Self-Healing ETL Pipeline.

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import argparse

def main():
    parser = argparse.ArgumentParser(description="AI-Powered Self-Healing ETL System")
    parser.add_argument('--mode', type=str, default='local', help='Run mode: local | production')
    parser.add_argument('--dashboard', action='store_true', help='Launch dashboard UI')
    parser.add_argument('--thesisgen', action='store_true', help='Generate LaTeX thesis document')

    args = parser.parse_args()

    if args.mode:
        print(f"[INFO] Running in '{args.mode}' mode.")
        # Add further mode-based configurations here

    if args.dashboard:
        print("[INFO] Launching dashboard...")
        # from dashboard.app import launch_dashboard
        # launch_dashboard()

    if args.thesisgen:
        print("[INFO] Generating LaTeX thesis document...")
        # from docgen.latex_pipeline import generate_thesis
        # generate_thesis()

if __name__ == '__main__':
    main()
