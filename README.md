# Billboard Hot 100 Data Analysis

This repository contains a data analysis project I wrote back in 2023 that explores the happiness of Billboard Top 100 music from 1946-2022. I wanted to finally get it up on GitHub to show off the work as it existed then, so the original scripts are mostly preserved with only repository cleanup and path updates added later.

The project combines Billboard rankings, Spotify audio attributes, lyric sentiment, and custom visualization code to produce the final graph below.

![Final Billboard Hot 100 happiness graph](./outputs/billboard_happiness_graph.png)

## Data Sources

- Billboard Top 100 information was sourced from Wikipedia or Billboard itself.
- Song metadata and audio information was gathered from the Spotify API.
- Lyric information was scraped from MusixMatch using a rotating proxy.

## Project Contents

- `src/` - original analysis, scraping, API, sentiment, and visualization scripts
- `data/` - Excel source, intermediate, and final workbook outputs
- `data/lyrics/` - batched lyric workbook outputs
- `outputs/` - generated final graph image
- `*.csv` - CSV source, intermediate, and final datasets used by the project
- `Images/` - artist images used by the visualization script
- `CircularStd-Black.otf` - font used by `make_graph.py`