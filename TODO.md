import random
import json
import os

# Fish data with rarity levels
fish_types = [
    {"name": "Small Fish", "points": 10, "rarity": "Common"},
    {"name": "Medium Fish", "points": 20, "rarity": "Common"},
    {"name": "Large Fish", "points": 50, "rarity": "Uncommon"},
    {"name": "Rare Fish", "points": 100, "rarity": "Rare"}
]

# High scores file
HIGH_SCORE_FILE = "high_scores.json"

def load_high_score():
    if os.path.exists(HIGH_SCORE_FILE):
        with open(HIGH_SCORE_FILE, "r") as f:
            data = json.load(f)
            return data.get("high_score", 0)
    return 0

def save_high_score(score):
    with open(HIGH_SCORE_FILE, "w") as f:
        json.dump({"high_score": score}, f)

def display_intro():
    print("Welcome to the Python Fishing Simulator!")
    print("Try to catch fish and beat your high score.\n")

def get_user_choice():
    while True:
        choice = input("Press Enter to cast your line or type 'quit' to exit: ").lower()
        if choice == 'quit':
            return 'quit'
        elif choice == '':
            return 'cast'
        else:
            print("Invalid input. Please press Enter or type 'quit'.")

def cast_line():
    print("Casting the line...")
    # Simulate casting delay
    import time
    time.sleep(1)
    catch_chance = random.random()
    if catch_chance < 0.7:
        # Use weighted choice for fish rarity
        fish = random.choices(
            fish_types,
            weights=[50, 30, 15, 5],  # probabilities for each fish
            k=1
        )[0]
        print(f"Congratulations! You caught a {fish['name']} ({fish['rarity']}) worth {fish['points']} points.")
        return fish['points']
    else:
        print("No fish caught this time. Try again!")
        return 0

def main():
    high_score = load_high_score()
    total_points = 0
    display_intro()
    while True:
        choice = get_user_choice()
        if choice == 'quit':
            print(f"\nThanks for playing! Your total score: {total_points}")
            if total_points > high_score:
                print("Congratulations! You beat the high score!")
                save_high_score(total_points)
            break
        else:
            points = cast_line()
            total_points += points
            print(f"Current Score: {total_points}")
            print(f"High Score: {max(total_points, high_score)}\n")

if __name__ == "__main__":
    main()