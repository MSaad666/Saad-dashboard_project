# Spotify Songs Dashboard

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Dataset
- File: `data/spotify_songs.csv` (32,833 rows, 23 columns)
- Source: https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-01-21
- License: the TidyTuesday repository is CC0 1.0. The data was collected from the Spotify API with `spotifyr`.

## Cleaning
- Removed repeated `track_id` rows (keeps the first playlist and genre for each song).
- Parsed mixed date formats (year only and year-month become the 1st of the period).
- Filled missing text with "Unknown" and converted duration to minutes.

## Main insights
_Write 3 to 4 findings from your own exploration:_
1. Which genre has the highest average popularity?
2. How has song duration changed by release year?
3. Which two audio features are most strongly correlated?
4. What surprised you?
