# Playlist Generator

A Python-based command-line application that creates music playlists
based on **mood**, **time of day**, or a **random surprise mood**, using
multiple microservices.

------------------------------------------------------------------------

## Features

### Mood-Based Playlists

Pick a mood/activity (e.g., happy, chill, workout, etc.).\
The Playlist microservice returns a playlist based on your choice.

### Time-Based Playlists

The Clock microservice determines the current hour and automatically
assigns a mood:

  Time Range     Mood
  -------------- -----------
  22:00--04:59   sleep
  05:00--09:59   peaceful
  10:00--16:59   motivated
  17:00--21:59   chill

### Random "Surprise Me" Playlists

Uses the RNG microservice to randomly choose a mood.

### Remove Songs Before Saving

After a playlist is generated, you can remove tracks before saving the
final version.

### Saves Playlists to Text Files

Example:

    happy_playlist.txt
    time_based_sleep_playlist.txt
    surprise_romantic_playlist.txt

### Playlist Counter

Tracks how many playlists have been generated in the current session
(via Counter microservice).

------------------------------------------------------------------------

## Microservices Used

Communicates with four separate ZeroMQ microservices:

  Microservice   Port   Purpose
  -------------- ------ ----------------------------------------
  Playlist       5555   Returns playlist data based on mood
  Clock          5556   Returns current time in 24-hour format
  Counter        5558   Tracks number of playlists generated
  RNG            4000   Random number generation

------------------------------------------------------------------------

## Requirements

-   Python 3\
-   `pyzmq` library\
-   All microservices must be running before launching the main app

Install dependencies:

    pip install pyzmq

------------------------------------------------------------------------

## Running the App

1.  Start each microservice in a separate terminal window.\
2.  Run the main application:

```{=html}
<!-- -->
```
    python main.py

3.  Choose:

-   Mood playlist\
-   Time-based playlist\
-   Surprise playlist\
-   Remove songs\
-   Save playlists\
-   View playlist count

------------------------------------------------------------------------

## Output Example

    1. Song Title by Artist (Album)
       Album Artwork: <image URL>
       Spotify URL: <track URL>

------------------------------------------------------------------------