# Rebuilding the inventory

`build_data.py` holds every instrument row and its sources. Edit a row there, then run:

    python3 GMPautonomy/data-build/build_data.py GMPautonomy/inventory.json

The page (`index.html`) reads `inventory.json` and computes every number from it.
