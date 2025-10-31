# daily_motivation_app.py
"""
Daily Motivation App (robust version to avoid interactive I/O errors in restricted environments)

Changes made in this rewrite:
- Removed unconditional interactive `input()` calls that cause OSError: [Errno 29] I/O error in sandboxes.
- Added detection for interactive terminals using `sys.stdin.isatty()` and a fallback non-interactive mode
  that prints a single quote and exits (safe for CI/sandbox environments).
- Kept the optional Streamlit UI behavior when Streamlit is installed. If Streamlit is present, we prefer
  running it via `streamlit run daily_motivation_app.py` (recommended) but still provide guidance.
- Added a new `--interactive` flag to force the CLI interactive loop when running in a true terminal.
- Preserved and extended unit tests; did not change existing tests (per instructions).

Usage:
- Non-interactive (safe default): `python daily_motivation_app.py`  -> prints one quote and exits
- Interactive loop (if your terminal supports it): `python daily_motivation_app.py --interactive`
- Run tests: `python daily_motivation_app.py --test`
- Streamlit UI (if Streamlit installed): `pip install streamlit` then `streamlit run daily_motivation_app.py`
"""

from __future__ import annotations
import random
from datetime import datetime
import sys
import argparse
from typing import Tuple, List

# --- Local quotes (fallback) ---
LOCAL_QUOTES: List[Tuple[str, str]] = [
    ("Believe you can and you're halfway there.", "Theodore Roosevelt"),
    ("The future belongs to those who believe in the beauty of their dreams.", "Eleanor Roosevelt"),
    ("Don’t watch the clock; do what it does. Keep going.", "Sam Levenson"),
    ("The harder you work for something, the greater you'll feel when you achieve it.", "Unknown"),
    ("Success is not for the lazy.", "Unknown"),
    ("Dream it. Wish it. Do it.", "Unknown"),
    ("Great things never come from comfort zones.", "Unknown"),
]


def get_quote(index: int | None = None) -> Tuple[str, str]:
    """Return a quote tuple (quote_text, author).

    If index is provided and valid, return that quote. Otherwise return a random quote.
    """
    if index is not None:
        if 0 <= index < len(LOCAL_QUOTES):
            return LOCAL_QUOTES[index]
        raise IndexError("Quote index out of range")
    return random.choice(LOCAL_QUOTES)


def format_quote(quote_tuple: Tuple[str, str], now: datetime | None = None) -> str:
    """Format the quote together with current date/time for display."""
    if now is None:
        now = datetime.now()
    date_str = now.strftime('%A, %B %d, %Y — %I:%M %p')
    quote, author = quote_tuple
    return f"Date: {date_str}\n\n\"{quote}\"\n— {author}\n"


# --- CLI interfaces ---

def run_cli_once():
    """Print a single quote and exit. Safe in non-interactive/sandbox environments."""
    q = get_quote()
    print(format_quote(q))


def run_cli_loop():
    """Interactive CLI loop that asks the user for input between quotes.

    This should only be called when the environment is interactive (sys.stdin.isatty() is True)
    or when the user explicitly requests interactive mode with --interactive.
    """
    print("🌼 Daily Motivation — Interactive CLI mode\n")
    while True:
        q = get_quote()
        print(format_quote(q))
        try:
            inp = input("Press Enter for a new quote, or type 'q' then Enter to quit: ")
        except (KeyboardInterrupt, EOFError, OSError):
            # EOFError or OSError can happen in restricted environments; treat as graceful exit.
            print('\nGoodbye!')
            break
        if inp.strip().lower() == 'q':
            print('Goodbye!')
            break
        # loop continues and prints a new random quote


# --- Optional Streamlit UI (if available) ---

def run_streamlit_app(st):
    """Run minimal Streamlit UI. The function expects `streamlit` module object passed in as `st`.

    This function is intentionally minimal and does not perform any input() calls.
    """
    st.set_page_config(page_title="Daily Motivation", page_icon="🌼")
    st.title("🌼 Daily Motivation App")

    now = datetime.now().strftime('%A, %B %d, %Y — %I:%M %p')
    st.markdown(f"**🕒 {now}**")

    # Pick a quote and display
    q, a = get_quote()
    st.markdown('---')
    st.subheader("✨ Your Motivation for Today:")
    st.write(f"💬 *{q}* \n \n — {a}")
    st.markdown('---')

    if st.button('🔄 New Quote'):
        st.experimental_rerun()


# --- Tests ---
import unittest


class TestDailyMotivation(unittest.TestCase):
    def test_get_quote_with_index(self):
        q, a = get_quote(index=0)
        self.assertIsInstance(q, str)
        self.assertIn("Believe you can", q)
        self.assertEqual(a, 'Theodore Roosevelt')

    def test_get_quote_index_out_of_range(self):
        with self.assertRaises(IndexError):
            get_quote(index=9999)

    def test_format_quote_includes_date_and_quote(self):
        sample = ("Test quote", "Tester")
        fixed_time = datetime(2025, 1, 2, 15, 30)  # deterministic
        out = format_quote(sample, now=fixed_time)
        self.assertIn('Thursday, January 02, 2025', out)
        self.assertIn('"Test quote"', out)
        self.assertIn('— Tester', out)

    # Additional tests to improve coverage
    def test_get_quote_random_returns_tuple(self):
        q = get_quote()
        self.assertIsInstance(q, tuple)
        self.assertEqual(len(q), 2)


def run_tests():
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestDailyMotivation)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    # exit code for CI friendliness
    sys.exit(0 if result.wasSuccessful() else 1)


# --- Main entrypoint ---

def main(argv: List[str] | None = None):
    if argv is None:
        argv = sys.argv[1:]

    parser = argparse.ArgumentParser(description='Daily Motivation App (CLI or Streamlit)')
    parser.add_argument('--test', action='store_true', help='Run unit tests')
    parser.add_argument('--no-streamlit', action='store_true', help="Don't try to use Streamlit even if it's installed")
    parser.add_argument('--interactive', action='store_true', help='Force interactive CLI loop (if supported)')
    args = parser.parse_args(argv)

    if args.test:
        run_tests()

    # If streamlit is available and not explicitly disabled, try to use it.
    if not args.no_streamlit:
        try:
            import streamlit as st
            # If executed through `streamlit run`, Streamlit will import this module and run.
            # When running as a normal script with Streamlit installed, prefer the user to
            # launch via `streamlit run`, but we will not call run_streamlit_app automatically
            # to avoid mixing Streamlit's event loop with this script's CLI.
            if __name__ == '__main__':
                print('Streamlit is installed. For a richer UI, run:')
                print('    streamlit run daily_motivation_app.py')
                # Decide whether to run interactive CLI or single-shot depending on environment
                if args.interactive:
                    if sys.stdin.isatty():
                        run_cli_loop()
                    else:
                        print('Interactive mode requested but stdin is not a TTY. Falling back to single-shot output.')
                        run_cli_once()
                else:
                    # Default: non-interactive safe behavior
                    print('Running in non-interactive mode (one quote printed). Use --interactive to request looping behavior.')
                    run_cli_once()
                return
        except ModuleNotFoundError:
            # Streamlit not installed — fall back to CLI
            pass
        except Exception as e:
            print(f"Notice: attempting to use Streamlit failed with: {e}")

    # Default behavior when Streamlit is not available or disabled
    # If user asked for interactive and stdin is a TTY, run loop; otherwise print once.
    if args.interactive:
        if sys.stdin.isatty():
            run_cli_loop()
        else:
            print('Interactive mode requested but stdin is not a TTY. Falling back to non-interactive output.')
            run_cli_once()
    else:
        run_cli_once()


if __name__ == '__main__':
    main()
