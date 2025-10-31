# daily_motivation_export.py
"""
This Python helper stores the standalone HTML for the Daily Motivation App as a
single triple-quoted string so it won't be interpreted as Python source when the
textdoc is executed in a Python environment.

Usage:
  - Run `python daily_motivation_export.py` to write the HTML file to
    ./daily_motivation.html and print the path.
  - The file is safe to open in a browser.

I made this change because the previous document contained raw HTML in a
`code/python` textdoc which can cause the Python parser to treat certain
characters as invalid decimal literals. Wrapping the HTML in a Python string
and providing a writer avoids that problem.
"""

import pathlib
import sys

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Daily Motivation App</title>
  <style>
    /* Simple, validated CSS */
    body{
      margin:0;
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      background:#fff7e6;
      color:#333;
      display:flex;
      align-items:center;
      justify-content:center;
      padding:24px;
      min-height:100vh;
    }

    .app{width:100%;max-width:700px;text-align:center}
    h1{color:#ff9800;margin:0 0 18px 0}

    .quote-box{background:#fff3e0;border-radius:14px;padding:32px;box-shadow:0 8px 20px rgba(0,0,0,0.08)}
    .quote{font-size:1.25rem;font-style:italic;line-height:1.45;white-space:pre-wrap;margin:0}
    .author{margin-top:18px;font-weight:600;color:#fb8c00}
    .date{margin-top:10px;color:#777;font-size:0.9rem}

    .controls{margin-top:20px;display:flex;flex-direction:column;gap:8px;align-items:center}
    button{cursor:pointer;border:0;border-radius:10px;padding:10px 18px;background:#ff9800;color:#fff;font-weight:600}
    button:hover{background:#fb8c00}
    textarea{width:100%;min-height:72px;padding:10px;border-radius:8px;border:1px solid #ddd;font-size:1rem}

    @media(min-width:640px){.controls{flex-direction:row;gap:12px}textarea{max-width:420px}}
  </style>
</head>
<body>
  <main class="app" role="main">
    <h1>✨ Daily Motivation</h1>
    <section class="quote-box" aria-live="polite">
      <p class="quote" id="quote">Loading motivational quote…</p>
      <div class="author" id="author">—</div>
      <div class="date" id="date"></div>
    </section>

    <div class="controls" style="margin-top:18px">
      <button type="button" id="newBtn">🔄 New Quote</button>
      <textarea id="editQuote" placeholder="Customize your motivation here..."></textarea>
      <button type="button" id="updateBtn">✏️ Update Quote</button>
    </div>
  </main>

  <script>
    (function(){
      const QUOTES = [
        {text: "Believe you can and you're halfway there.", author: "Theodore Roosevelt"},
        {text: "The future belongs to those who believe in the beauty of their dreams.", author: "Eleanor Roosevelt"},
        {text: "Don't watch the clock; do what it does. Keep going.", author: "Sam Levenson"},
        {text: "The harder you work for something, the greater you'll feel when you achieve it.", author: "Unknown"},
        {text: "Success is not for the lazy.", author: "Unknown"},
        {text: "Dream it. Wish it. Do it.", author: "Unknown"},
        {text: "Great things never come from comfort zones.", author: "Unknown"}
      ];

      const el = id => document.getElementById(id);
      const quoteEl = el('quote');
      const authorEl = el('author');
      const dateEl = el('date');
      const editEl = el('editQuote');
      const newBtn = el('newBtn');
      const updateBtn = el('updateBtn');

      function formatNow(prefix = ''){
        const now = new Date();
        const opts = { weekday:'long', year:'numeric', month:'long', day:'numeric', hour:'2-digit', minute:'2-digit' };
        return prefix + now.toLocaleString('en-US', opts);
      }

      function setQuote(q){
        quoteEl.textContent = q.text;
        authorEl.textContent = '— ' + (q.author || 'Unknown');
        dateEl.textContent = formatNow('Generated: ');
        editEl.value = q.text;
      }

      function randomQuote(){
        const i = Math.floor(Math.random()*QUOTES.length);
        return QUOTES[i];
      }

      newBtn.addEventListener('click', ()=> setQuote(randomQuote()));

      updateBtn.addEventListener('click', ()=>{
        const v = (editEl.value || '').trim();
        if(!v){ alert('Please enter a quote before updating.'); return; }
        quoteEl.textContent = v;
        authorEl.textContent = '— Custom';
        dateEl.textContent = formatNow('Updated: ');
      });

      editEl.addEventListener('input', ()=>{
        const v = editEl.value.trim();
        if(!v) return;
        quoteEl.textContent = v;
        authorEl.textContent = '— Live Preview';
        dateEl.textContent = 'Preview Mode';
      });

      document.addEventListener('DOMContentLoaded', ()=> setQuote(randomQuote()));
    })();
  </script>
</body>
</html>'''


def write_html(path: pathlib.Path = None) -> pathlib.Path:
    """Write the HTML content to a file and return the path."""
    if path is None:
        path = pathlib.Path.cwd() / 'daily_motivation.html'
    path.write_text(HTML, encoding='utf-8')
    return path


# Simple tests
def _run_quick_tests():
    html = HTML
    assert '<!DOCTYPE html>' in html
    assert 'Daily Motivation' in html
    assert 'id="quote"' in html
    assert 'id="editQuote"' in html


if __name__ == '__main__':
    # run tests then write file
    try:
        _run_quick_tests()
    except AssertionError as e:
        print('Self-test failed:', e)
        sys.exit(1)

    out = write_html()
    print('Wrote HTML to:', out)
