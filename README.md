# FixApp (working title)

A fix-it app for Linux beginners. Pick what's wrong ("No sound", "Controller",
"Computer is slow") – the app checks your computer, explains the problem in plain
words and offers a **Fix** button. Nothing changes until you press it.

    python3 src/app.py                 # open the app
    python3 src/app.py --check sound   # run a check in the terminal

Each problem is a *recipe* in `src/recipes/` – a list of small checks that return
ok / warning / problem, with an optional fix. Translations live in `src/locale_<code>.py`.
