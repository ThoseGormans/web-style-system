# Fictional correction exercise

Choose an unused path outside this checkout. The first command creates the folder. Run these commands from the repository root.

```
python -B examples/verify-v6/demo.py create cards16 ../fictional-cards
node skills/web-style-system/scripts/install-codex.mjs --dest ../fictional-cards/.agents/skills/web-style-system
cd ../fictional-cards
python -B demo.py serve
```

Use an isolated matching ChromeDriver on loopback port 9515, with the Chromium binary configured as in the [verification guide](../../docs/PAGE-VERIFICATION.md). From another shell in the fictional folder, replace S with `.agents/skills/web-style-system/scripts`. Keep the watcher off. Only this synthetic exercise may generate its own comparison images, from the pinned unmodified standard.

```
python -B S/verify.py setup --host manual --plan plan.json --origin http://127.0.0.1:8124 --driver http://127.0.0.1:9515
python -B demo.py reference
python -B S/verify.py setup --host manual --plan .local/web-style-system/v2/training-plan.json --origin http://127.0.0.1:8124 --driver http://127.0.0.1:9515
python -B S/governance_decisions.py enable
python -B S/verify.py run --full
python -B S/governance_decisions.py guide --page documents_existing
python -B S/correct.py automatic --file site/cards.css --rule Product3 --rule Location3
```

In this authorized fixture change the single 16px literal in site/cards.css to 14px. Run the explicit manual path:

```
python -B S/correct.py run
python -B S/correct.py history
python -B S/local-result.py
python -B exercise.py
python -B S/correct.py verify
```

Check 16 affected fields and 48 unaffected checks across Documents and Recent. Repeating the same edit after a verified restoration tests recurrence. For Preview use a fresh baseline, replace automatic with preview, expect Adjust and inspect the diff without a write. Stop both local services when done.

For the opposite direction create a separate cards14 project. Grant site/labels.css for Product1, Product2, Location1 and Location2. Change 14px to 16px. Each of the 32 affected fields should return to 14px. To exercise the other families in cards16, change one literal at a time in site/labels.css for Product1 through Product3 (Arial to Verdana, 700 to 600, 22px to 24px, 0.5px to 1.5px, left to center, or the approved RGB to rgb(35, 56, 64)). Test site/buttons.css with Next and Reopen at weight 600. Review guidance before each edit and scope each grant to exactly the indicated rules and file.

For dialog use the same setup with case dialog, read guidance for the dialog pages and grant only Actions in site/actions.css. Change row to column. Verify the three approved widths independently and run exercise.py to inspect cancellation, focus and responsive behavior. These fictional references do not extend owner approval. Synthetic storage and state transitions never use customer data. Manual commands cannot prove native hook operation.
