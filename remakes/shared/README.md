# Shared build files

Scripts that several of genesisdone's models use. The folders are laid out as the models expect them:

- `Office/Kit/` holds the building, baking, painting and export tools. The public version, made for everybody's use, is [realistic-model-remaster](https://github.com/genesisdone/realistic-model-remaster).
- `Ward/` and `Office/` hold shapes and paints that other models borrow from.

To rebuild a model, put its scripts from `remakes/GROUP/NAME/` into `Ward/Name/R1/` or `Office/Name/R1/` beside these. `HOME` in a path stands for a folder on the computer it was made on: brand artwork and scanned materials, which are not in here. New models use realistic-model-remaster and need none of this.
