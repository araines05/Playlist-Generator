import zmq
import json

def display_playlist(playlist):
    for i, track in enumerate(playlist, start=1):
        print(f"{i}. {track['name']} by {track['artist']} ({track['album']})")
        if track["image"]:
            print(f"   Album Artwork: {track['image']}")
        print(f"   Spotify URL: {track['url']}\n")


def welcome_message():
    welcome_art = """
  _____  _             _ _     _      _____                           _             
 |  __ \| |           | (_)   | |    / ____|                         | |            
 | |__) | | __ _ _   _| |_ ___| |_  | |  __  ___ _ __   ___ _ __ __ _| |_ ___  _ __ 
 |  ___/| |/ _` | | | | | / __| __| | | |_ |/ _ \ '_ \ / _ \ '__/ _` | __/ _ \| '__|
 | |    | | (_| | |_| | | \__ \ |_  | |__| |  __/ | | |  __/ | | (_| | || (_) | |   
 |_|    |_|\__,_|\__, |_|_|___/\__|  \_____|\___|_| |_|\___|_|  \__,_|\\__\___/|_|   
                  __/ |                                                             
                 |___/                                                              
"""
    print(welcome_art, "\n")
    print("Welcome to the Playlist Generator!")


# ZeroMQ setup
# ------------------------------------------------

context = zmq.Context()

# Playlist microservice
playlist_socket = context.socket(zmq.REQ)
playlist_socket.connect("tcp://localhost:5555")

# Clock microservice
clock_socket = context.socket(zmq.REQ)
clock_socket.connect("tcp://localhost:5556")

# Counter microservice 
counter_socket = context.socket(zmq.REQ)
counter_socket.connect("tcp://localhost:5558")

# RNG microservice
rng_socket = context.socket(zmq.REQ)
rng_socket.connect("tcp://localhost:4000")



def get_playlist_from_service(mood):
    playlist_socket.send_json({"mood": mood})
    response = playlist_socket.recv_json()
    return response["playlist"]


def get_current_time():
    clock_socket.send_string(json.dumps({
        "action": "get_time",
        "format": "24"
    }))
    response = json.loads(clock_socket.recv_string())
    return response["time"]


def increment_playlist_counter():
    counter_socket.send_string(json.dumps({
        "action": "counter",
        "counter_name": "playlists_generated"
    }))
    reply = json.loads(counter_socket.recv_string())
    return reply.get("count", 0)

def get_random_index(min_val, max_val):
    rng_socket.send_string(json.dumps({
        "method": "rand",
        "params": {"min": min_val, "max": max_val}
    }))
    return json.loads(rng_socket.recv_string())

def remove_songs_from_playlist(playlist):
    while True:
        remove_choice = input(
            "Enter the number of a song to remove it, or press Enter to save your playlist: "
        ).strip()

        if not remove_choice:
            break

        if remove_choice.isdigit():
            idx = int(remove_choice) - 1
            if 0 <= idx < len(playlist):
                track = playlist[idx]
                confirm = input(
                    f"Remove '{track['name']}' by {track['artist']}? (y/n): "
                ).strip().lower()

                if confirm == "y":
                    removed = playlist.pop(idx)
                    print(f"Removed: {removed['name']} by {removed['artist']}\n")
                    display_playlist(playlist)
        else:
            print("Please enter a valid number.\n")

    return playlist

def save_playlist_to_file(playlist, filename):
    with open(filename, "w", encoding="utf-8") as f:
        for i, track in enumerate(playlist, start=1):
            f.write(f"{i}. {track['name']} by {track['artist']} ({track['album']})\n")
            if track["image"]:
                f.write(f"   Album Artwork: {track['image']}\n")
            f.write(f"   Spotify URL: {track['url']}\n\n")

    print(f"\nPlaylist saved to '{filename}'")

def handle_finalization(playlist, filename):
    playlist = remove_songs_from_playlist(playlist)
    save_playlist_to_file(playlist, filename)

    count = increment_playlist_counter()
    print(f"Total playlists generated this session: {count}")

def get_playlist_counter():
    counter_socket.send_string(json.dumps({
        "action": "get",
        "counter_name": "playlists_generated"
    }))
    reply = json.loads(counter_socket.recv_string())
    if reply["status"] == "ok":
        return reply["count"]
    return 0


def get_time_based_mood():
    current_time = get_current_time()
    hour = int(current_time.split(":")[0])

    if 22 <= hour or hour < 5:
        return "sleep"
    elif 5 <= hour < 10:
        return "peaceful"
    elif 10 <= hour < 17:
        return "motivated"
    else:
        return "chill"

def generate_playlist(moods):
    print("\nAvailable moods/activities:")
    for mood in moods:
        print(f"- {mood}")

    choice = input("\nEnter the mood or activity for the playlist: ").strip().lower()
    if choice not in moods:
        print("Invalid choice! Returning to menu.\n")
        return

    playlist = get_playlist_from_service(choice)

    print(f"\nYour {choice} playlist:\n")
    display_playlist(playlist)

    filename = f"{choice}_playlist.txt"
    handle_finalization(playlist, filename)


def generate_time_based_playlist():
    mood = get_time_based_mood()
    print(f"\nCurrent time suggests mood: **{mood}**")

    playlist = get_playlist_from_service(mood)

    print(f"\nYour time-based ({mood}) playlist:\n")
    display_playlist(playlist)

    filename = f"time_based_{mood}_playlist.txt"
    handle_finalization(playlist, filename)


def generate_random_playlist(moods):
    print("\nPicking a random mood for you...")

    rand_index = get_random_index(0, len(moods) - 1)
    mood = moods[rand_index]

    print(f"\nYour random mood is: **{mood}**")

    playlist = get_playlist_from_service(mood)

    print(f"\nYour surprise ({mood}) playlist:\n")
    display_playlist(playlist)

    filename = f"surprise_{mood}_playlist.txt"
    handle_finalization(playlist, filename)


def show_info(moods):
    print("\nThis app generates playlists based on moods, time of day, and tracks the number of playlists generated.")
    print("Time-based mood rules:")
    print(" - Late Night -> sleep")
    print(" - Early Morning -> peaceful")
    print(" - Midday -> motivated")
    print("You can also remove songs before saving.\n")


def main():
    welcome_message()

    moods = [
        "happy", "sad", "chill", "romantic", "angry", "motivated", "nostalgic",
        "melancholy", "peaceful", "energetic", "workout", "study", "sleep",
        "driving", "party", "cooking", "cleaning", "running", "studying", "gaming"
    ]

    while True:
            print("\n=== Playlist Generator ===")
            print("1. Generate playlist (choose mood)")
            print("2. Generate playlist based on current time")
            print("3. Surprise Me! (select random mood)")
            print("4. Show playlist count")
            print("5. Help/More Info")
            print("6. Exit")

            choice = input("Select an option (1-6): ").strip()

            if choice == "1":
                generate_playlist(moods)
            elif choice == "2":
                generate_time_based_playlist()
            elif choice == "3":
                generate_random_playlist(moods)
            elif choice == "4":
                count = get_playlist_counter()
                print(f"\nPlaylists generated this session: {count}\n")
            elif choice == "5":
                show_info(moods)
            elif choice == "6":
                print("Exiting.")
                break
            else:
                print("Invalid choice.\n")


if __name__ == "__main__":
    main()
