import multiprocessing as mp
import os
import re
import queue
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from law_data import format_law_name, get_law_text, load_law_index

WINDOW_HEIGHT = 700
WINDOW_WIDTHS = [200, 200, 700]
WINDOW_TITLES = ["Categories", "Category Instances", "Document Text"]
PREVIEW_CHARACTERS = 50_000

def make_listbox(parent):
    """Create a listbox with a vertical scrollbar."""
    holder = ttk.Frame(parent)
    holder.pack(fill="both", expand=True)

    scrollbar = ttk.Scrollbar(holder, orient="vertical")
    scrollbar.pack(side="right", fill="y")

    listbox = tk.Listbox(
        holder,
        exportselection=False,
        yscrollcommand=scrollbar.set,
        font=("Segoe UI", 10),
    )
    listbox.pack(side="left", fill="both", expand=True)
    scrollbar.configure(command=listbox.yview)
    return listbox

def format_document_text(text):
    """Remove unnecessary line breaks while preserving sections."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Preserve important legal section headings.
    text = re.sub(
        r"(?im)^(?=No\.\s*\d+|\(R\d+|AN ACT\b|"
        r"Be it enacted\b|SECTION\s+\d+\.)",
        "\n",
        text
    )

    # Separate paragraphs at blank lines.
    paragraphs = re.split(r"\n\s*\n", text)
    cleaned = []

    for paragraph in paragraphs:
        lines = paragraph.splitlines()

        # Join lines that belong to the same paragraph.
        joined = " ".join(
            line.strip()
            for line in lines
            if line.strip()
        )
        if joined:
            cleaned.append(joined)
    return "\n\n".join(cleaned)

def run_window(index, command_queue, inbox, category_counts):
    """Each call runs as its own operating-system process."""
    window = tk.Tk()
    window.title(f"{WINDOW_TITLES[index]} - PID {os.getpid()}")

    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    start_x = max(0, (screen_width - sum(WINDOW_WIDTHS)) // 2)
    start_y = max(0, (screen_height - WINDOW_HEIGHT) // 2)
    x_position = start_x + sum(WINDOW_WIDTHS[:index])
    home_position = (
        f"{WINDOW_WIDTHS[index]}x{WINDOW_HEIGHT}"
        f"+{x_position}+{start_y}"
    )
    window.geometry(home_position)

    # Buttons at bottom of every window.
    button_frame = ttk.Frame(window, padding=8)
    button_frame.pack(side="bottom", fill="x")

    ttk.Button(
        button_frame,
        text="Show All",
        command=lambda: command_queue.put(("show_all",)),
    ).pack(side="left", expand=True, fill="x")

    ttk.Button(
        button_frame,
        text="Maximize",
        command=lambda: window.state("zoomed"),
    ).pack(side="left", expand=True, fill="x")

    content_frame = ttk.Frame(window, padding=8)
    content_frame.pack(fill="both", expand=True)

    ttk.Label(
        content_frame,
        text=WINDOW_TITLES[index],
        font=("Segoe UI", 11, "bold"),
    ).pack(pady=(0, 8))

    current_laws = []
    law_listbox = None
    status_label = None
    document_box = None

    if index == 0:
        category_listbox = make_listbox(content_frame)
        category_names = [name for name, _ in category_counts]

        for name, count in category_counts:
            category_listbox.insert(
                tk.END, f"{name.title()} ({count})"
            )

        def category_selected(event):
            selection = category_listbox.curselection()
            if selection:
                name = category_names[selection[0]]
                command_queue.put(("select_category", name))

        category_listbox.bind(
            "<<ListboxSelect>>", category_selected
        )

    elif index == 1:
        status_label = ttk.Label(
            content_frame, text="Select a category"
        )
        status_label.pack(pady=(0, 8))

        law_listbox = make_listbox(content_frame)

        def law_selected(event):
            selection = law_listbox.curselection()

            if selection and selection[0] < len(current_laws):
                law = current_laws[selection[0]]
                command_queue.put(("select_law", law))

        law_listbox.bind("<<ListboxSelect>>", law_selected)

    else:
        document_box = ScrolledText(
            content_frame,
            wrap="word",
            font=("Consolas", 10)
        )
        document_box.pack(fill="both", expand=True)
        document_box.insert(
            tk.END, "Select a category to view its laws."
        )
        document_box.configure(state="disabled")

    def display_document(law):
        if law is None:
            display = "No laws in this category."
        else:
            try:
                full_text = get_law_text(law)
                preview = format_document_text(full_text[:PREVIEW_CHARACTERS])
                note = ""

                if len(full_text) > PREVIEW_CHARACTERS:
                    note = ("[Showing the first 50,000 characters]\n\n")

                display = (
                    f"{format_law_name(law)}\n"
                    f"Category: {law['category'].title()}\n\n"
                    f"{note}{preview}"
                )

            except (OSError, KeyError, ValueError) as error:
                display = f"Unable to read this law:\n{error}"

        document_box.configure(state="normal")
        document_box.delete("1.0", tk.END)
        document_box.insert("1.0", display)
        document_box.configure(state="disabled")
        document_box.yview_moveto(0)

    def check_messages():
        while True:
            try:
                message = inbox.get_nowait()
            except queue.Empty:
                break

            action = message[0]

            if action == "show_all":
                window.state("normal")
                window.geometry(home_position)
                window.lift()

            elif action == "show_category" and index == 1:
                category, laws = message[1], message[2]

                current_laws.clear()
                current_laws.extend(laws)

                law_listbox.delete(0, tk.END)

                for law in laws:
                    law_listbox.insert(
                        tk.END, format_law_name(law)
                    )

                status_label.configure(text=f"{category.title()}: {len(laws)} laws")

                if laws:
                    law_listbox.selection_set(0)
                    law_listbox.activate(0)
                    law_listbox.see(0)

            elif action == "show_law" and index == 2:
                display_document(message[1])

            elif action == "shutdown":
                window.destroy()
                return

        window.after(50, check_messages)

    window.protocol(
        "WM_DELETE_WINDOW",
        lambda: command_queue.put(("shutdown",))
    )

    window.after(50, check_messages)

    print(
        f"{WINDOW_TITLES[index]} started with PID {os.getpid()}",
        flush=True
    )

    window.mainloop()

def main():
    grouped_laws = load_law_index()
    category_counts = [
        (category, len(laws))
        for category, laws in grouped_laws.items()
    ]

    print(f"Loaded {sum(count for _, count in category_counts)} laws.")

    context = mp.get_context("spawn")
    command_queue = context.Queue()
    inboxes = [context.Queue() for _ in range(3)]
    processes = []

    for index in range(3):
        process = context.Process(
            target=run_window,
            args=(
                index,
                command_queue,
                inboxes[index],
                category_counts
            ),
            name=f"WindowProcess{index + 1}",
        )
        process.start()
        processes.append(process)

    try:
        while True:
            try:
                message = command_queue.get(timeout=0.25)

            except queue.Empty:
                if any(
                    not process.is_alive()
                    for process in processes
                ):
                    break
                continue
            action = message[0]

            if action == "select_category":
                category = message[1]
                laws = grouped_laws.get(category, [])
                inboxes[1].put(("show_category", category, laws))
                inboxes[2].put(("show_law", laws[0] if laws else None))
                print(
                    f"Selected {category}: {len(laws)} laws",
                    flush=True
                )

            elif action == "select_law":
                law = message[1]
                inboxes[2].put(("show_law", law))

                print(
                    f"Selected {format_law_name(law)}",
                    flush=True
                )

            elif action == "show_all":
                for inbox in inboxes:
                    inbox.put(("show_all",))

            elif action == "shutdown":
                break

    except KeyboardInterrupt:
        print("Stopping application...")

    finally:
        for inbox in inboxes:
            inbox.put(("shutdown",))

        for process in processes:
            process.join(timeout=2)

            if process.is_alive():
                process.terminate()
                process.join()
        print("All window processes stopped.")

if __name__ == "__main__":
    mp.freeze_support()
    main()
