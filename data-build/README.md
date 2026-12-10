# Rebuilding the inventory

`build_data.py` holds every instrument row and its sources. Edit a row there, then run:

    python3 data-build/build_data.py inventory.json

The page (`index.html`) reads `inventory.json` and computes every number from it.
