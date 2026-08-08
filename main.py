import random
from tkinter import *
import words as w


# -------------------------- CONSTANTS -------------------------- #
EASY_WORDS = 30
TECHNICAL_WORDS = 15
EVERYDAY_WORDS = 10
CHALLENGE_WORDS = 5
TEST_TIME = 30


# -------------------------- STATE -------------------------- #
word_index = 0
char_index = 0

test_finished = False
timer_running = False
timer_job = None
time_left = TEST_TIME

extra_char = 0
word_list = []
extra_chars_per_word = []


# -------------------------- WORDS -------------------------- #
def generate_words(word_source, count):
    return [random.choice(word_source) for _ in range(count)]


def create_word_list():
    words = (
        generate_words(w.words, EASY_WORDS)
        + generate_words(w.tech_words, TECHNICAL_WORDS)
        + generate_words(w.everyday_words, EVERYDAY_WORDS)
        + generate_words(w.challenge_words, CHALLENGE_WORDS)
    )

    random.shuffle(words)
    return words


def get_text_position(current_word_index, current_char_index):
    """Return the character position in the Text widget."""

    previous_text_length = sum(
        len(word_list[index]) + 1 + extra_chars_per_word[index]
        for index in range(current_word_index)
    )

    return previous_text_length + current_char_index


# -------------------------- TYPING -------------------------- #
def remove_character_tags(position):
    start = f"1.{position}"
    end = f"1.{position + 1}"

    word_box.tag_remove("correct", start, end)
    word_box.tag_remove("incorrect", start, end)


def mark_character(position, tag_name):
    start = f"1.{position}"
    end = f"1.{position + 1}"

    # A character should only ever have one result tag.
    word_box.tag_remove("correct", start, end)
    word_box.tag_remove("incorrect", start, end)
    word_box.tag_add(tag_name, start, end)


def delete_extra_character():
    global extra_char

    extra_position = (
        get_text_position(word_index, len(word_list[word_index]))
        + extra_chars_per_word[word_index]
        - 1
    )

    word_box.delete(f"1.{extra_position}", f"1.{extra_position + 1}")
    extra_chars_per_word[word_index] -= 1
    extra_char -= 1


def handle_backspace():
    global word_index, char_index

    # Extra typed characters must be removed before original characters.
    if extra_chars_per_word[word_index] > 0:
        delete_extra_character()
        return

    # Nothing exists before the first character.
    if word_index == 0 and char_index == 0:
        return

    # Move back to the previous word if necessary.
    if char_index == 0:
        word_index -= 1
        char_index = len(word_list[word_index])

        # If the previous word has extras, remove those first.
        if extra_chars_per_word[word_index] > 0:
            delete_extra_character()
            return

    # The original word text stays visible; only its result color is removed.
    char_index -= 1
    position = get_text_position(word_index, char_index)
    remove_character_tags(position)


def handle_space():
    global word_index, char_index

    # Mark all untyped characters in this word as incorrect.
    remaining_start = get_text_position(word_index, char_index)
    remaining_end = get_text_position(word_index, len(word_list[word_index]))

    word_box.tag_remove(
        "correct",
        f"1.{remaining_start}",
        f"1.{remaining_end}",
    )
    word_box.tag_add(
        "incorrect",
        f"1.{remaining_start}",
        f"1.{remaining_end}",
    )

    word_index += 1
    char_index = 0


def on_key_press(event):
    global char_index, extra_char

    if test_finished:
        return "break"

    if event.keysym == "BackSpace":
        start_timer()
        handle_backspace()
        return "break"

    if event.char == " ":
        start_timer()

        if word_index < len(word_list):
            handle_space()

        return "break"

    # Ignore keys such as Shift, Control, and arrow keys.
    if not event.char or word_index >= len(word_list):
        return "break"

    start_timer()

    # Add extra characters after the end of the current original word.
    if char_index >= len(word_list[word_index]):
        insert_position = (
            get_text_position(word_index, len(word_list[word_index]))
            + extra_chars_per_word[word_index]
        )

        word_box.insert(f"1.{insert_position}", event.char)
        extra_chars_per_word[word_index] += 1
        extra_char += 1
        return "break"

    position = get_text_position(word_index, char_index)
    expected_character = word_list[word_index][char_index]

    if event.char == expected_character:
        mark_character(position, "correct")
    else:
        mark_character(position, "incorrect")

    char_index += 1
    return "break"


# -------------------------- TIMER -------------------------- #
def start_timer():
    global timer_running, timer_job

    if not timer_running:
        timer_running = True
        timer_job = window.after(1000, countdown)


def countdown():
    global time_left, test_finished, timer_running, timer_job

    time_left -= 1
    timer_label.config(text=f"Timer : {time_left}")

    if time_left > 0:
        timer_job = window.after(1000, countdown)
    else:
        test_finished = True
        timer_running = False
        timer_job = None
        retry_button.pack(pady=10)
        show_stats()


# -------------------------- STATISTICS -------------------------- #
def count_tagged_characters(tag_name):
    total = 0
    ranges = word_box.tag_ranges(tag_name)

    for index in range(0, len(ranges), 2):
        start = ranges[index]
        end = ranges[index + 1]
        total += int(word_box.count(start, end, "chars")[0])

    return total


def calculate_accuracy():
    correct_chars = count_tagged_characters("correct")
    incorrect_chars = count_tagged_characters("incorrect")

    total_attempts = correct_chars + incorrect_chars + extra_char

    if total_attempts == 0:
        return 0.0

    return (correct_chars / total_attempts) * 100


def show_stats():
    correct_chars = count_tagged_characters("correct")
    incorrect_chars = count_tagged_characters("incorrect")
    wpm = word_index * 2  # 30-second test: completed words × 2

    stats_label.config(
        text=(
            f"Speed : {wpm} WPM\n"
            f"Accuracy : {calculate_accuracy():.2f}%\n"
            f"Correct Chars : {correct_chars}\n"
            f"Incorrect Chars : {incorrect_chars}\n"
            f"Extra Chars : {extra_char}"
        )
    )


# -------------------------- RESET -------------------------- #
def reset():
    global word_index, char_index
    global test_finished, timer_running, timer_job, time_left
    global extra_char, word_list, extra_chars_per_word

    if timer_job is not None:
        window.after_cancel(timer_job)

    word_index = 0
    char_index = 0

    test_finished = False
    timer_running = False
    timer_job = None
    time_left = TEST_TIME

    extra_char = 0
    word_list = create_word_list()
    extra_chars_per_word = [0] * len(word_list)

    word_box.delete("1.0", END)
    word_box.insert("1.0", " ".join(word_list))

    timer_label.config(text=f"Timer : {TEST_TIME}")
    stats_label.config(text="")
    retry_button.pack_forget()


# -------------------------- UI -------------------------- #
BG_COLOR = "#0f172a"
CARD_COLOR = "#1e293b"
TEXT_COLOR = "#f8fafc"
MUTED_TEXT = "#cbd5e1"
ACCENT_COLOR = "#38bdf8"
BUTTON_COLOR = "#0ea5e9"

window = Tk()
window.title("Type Type Type")
window.geometry("1000x800")
window.resizable(False, False)
window.configure(bg=BG_COLOR)

heading = Label(
    window,
    text="Typing Speed Test",
    font=("Arial", 26, "bold"),
    bg=BG_COLOR,
    fg=TEXT_COLOR,
)
heading.pack(pady=(28, 5))

subtitle = Label(
    window,
    text="Start typing to begin your 30-second challenge",
    font=("Arial", 11),
    bg=BG_COLOR,
    fg=MUTED_TEXT,
)
subtitle.pack(pady=(0, 18))

timer_label = Label(
    window,
    text=f"Timer : {TEST_TIME}",
    font=("Arial", 18, "bold"),
    bg=BG_COLOR,
    fg=ACCENT_COLOR,
)
timer_label.pack(pady=(0, 16))

word_box = Text(
    window,
    bg=CARD_COLOR,
    fg=TEXT_COLOR,
    insertbackground=TEXT_COLOR,
    width=52,
    height=9,
    wrap="word",
    font=("Arial", 16),
    relief="flat",
    padx=18,
    pady=18,
)
word_box.pack(padx=40, pady=8)

word_box.tag_configure("correct", foreground="#4ade80")
word_box.tag_configure("incorrect", foreground="#fb7185")
word_box.bind("<Key>", on_key_press)

stats_label = Label(
    window,
    text="",
    font=("Arial", 13),
    bg=BG_COLOR,
    fg=MUTED_TEXT,
    justify="left",
)
stats_label.pack(pady=18)

retry_button = Button(
    window,
    text="Try Again",
    command=reset,
    font=("Arial", 12, "bold"),
    bg=BUTTON_COLOR,
    fg="white",
    activebackground=ACCENT_COLOR,
    activeforeground="white",
    relief="flat",
    padx=20,
    pady=8,
    cursor="hand2",
)

reset()
window.mainloop()