OS Project 3 — Multiprocess South Carolina Law Browser
Project overview
This project expands on OS Project 2 by turning previously classified South Carolina legislative acts into an interactive, three-window document browser. Instead of rerunning the Project 2 text classifier, the application reads the saved classification results and lets a user browse laws by category.

The primary operating-systems objective is to demonstrate multiple independent processes, inter-process communication (IPC), and GUI event callbacks. Each window has its own process ID (PID), and the windows coordinate through Python's multiprocessing.Queue objects.

What the application does
The application opens three horizontally arranged windows:
1. Categories (~200 × 700 pixels): Lists the four Project 2 classification categories and their document counts. Selecting a category updates the other two windows.
2. Category Instances (~200 × 700 pixels): Lists the laws assigned to the chosen category. Selecting a law updates the document viewer.
3. Document Text (~700 × 700 pixels): Displays the beginning of the selected law, read directly from its ZIP archive. The text area is scrollable. To keep large documents manageable, the program shows at most the first 50,000 characters.
Every window includes two buttons:
- Maximize: Maximizes that window locally.
- Show All: Requests that all three windows return to their original tiled positions.
Closing any of the windows requests a coordinated shutdown.
Dataset
The data comes from the completed OS Project 2 South Carolina laws classification work:
Category	        Classified laws
Education	        106
Healthcare	        6
Transportation	    742
Environment	        4
Total	            858

The 858 classified acts are stored across eight annual ZIP archives: 2017, 2018, 2019, 2020, 2021, 2023, 2024, and 2025. The saved YAML index contains the ZIP archive name, document filename, and assigned category for each act.

The counts reflect the classification output from Project 2; the browser does not re-evaluate whether a law belongs in a category.
Project files and folders
OS Project 3/
├── main.py                       # Application entry point, windows, IPC
├── law_data.py                   # Loads the index and retrieves law text
├── proj2.yaml                    # Project 2 category configuration
├── README.md                     # This guide
├── categories/
│   ├── education.txt             # Project 2 category description
│   ├── healthcare.txt
│   ├── transportation.txt
│   └── environment.txt
├── acts/
│   ├── scActs2017.zip
│   ├── scActs2018.zip
│   ├── scActs2019.zip
│   ├── scActs2020.zip
│   ├── scActs2021.zip
│   ├── scActs2023.zip
│   ├── scActs2024.zip
│   └── scActs2025.zip            # Original law texts in ZIP archives
└── results/
    └── classifications.yaml      # Project 2 classification results

File or folder	Purpose
main.py	   Loads the law index, starts three window processes, coordinates their queues, builds the Tkinter controls, routes category/law selections, and shuts down processes cleanly.

law_data.py	Reads proj2.yaml and results/classifications.yaml, groups documents by category, creates readable law labels such as 2017 Act 14, and reads selected law text from ZIP archives.

proj2.yaml	Identifies the categories and the category-description file names. Must be in the same folder as main.py and law_data.py.
categories/*.txt	Original descriptions used by the Project 2 classifier; retained as part of the reused dataset. The Project 3 viewer uses the category names from proj2.yaml, not these descriptions to reclassify laws.

results/classifications.yaml	Stores the precomputed classification records. Each document entry includes its archive, document, and category.

acts/*.zip	Stores the actual South Carolina acts as .txt files. law_data.py opens an archive only when it needs to read an act.


Process architecture
The program uses a main/coordinator process plus three GUI child processes:
                      Main / coordinator process
                      - loads the law index
                      - routes incoming events
                      - broadcasts Show All
                            /      |      \
                           /       |       \
                     Queue       Queue      Queue
                         /          |           \
               Categories    Category Instances   Document Text
               GUI process      GUI process        GUI process
The coordinator creates the three GUI processes using the Windows-compatible spawn start method. Each child runs its own Tkinter mainloop(). The windows show their individual OS process IDs to make this separation visible.
Inter-process communication
The application uses:
- One shared command_queue, to send user actions from any window to the main process.
- Three incoming inboxes, one for each window, so the main process can send instructions to particular windows.
Common messages are represented as tuples:
Message	Meaning
("select_category", category_name)	A user selected a category in Window 1.
("show_category", category_name, laws)	Tell Window 2 which laws to list.
("show_law", law)	Tell Window 3 which document to display.
("select_law", law)	A user selected a law in Window 2.
("show_all",)	Restore all windows to their home positions.
("shutdown",)	Close the application and child processes.


Example: Selecting Education produces a select_category command. The coordinator finds the 106 matching laws, sends show_category to Window 2, and sends show_law for the first law to Window 3. Selecting a different law in Window 2 sends select_law, which the coordinator forwards to Window 3 as show_law.
Tkinter callbacks and event polling
- <<ListboxSelect>> bindings run callbacks when a category or law is selected.
- Button command callbacks handle Show All and Maximize.
- Each window calls window.after(50, check_messages) to check its incoming queue approximately every 50 milliseconds while keeping the GUI responsive.
- The main process uses a queue receive timeout to continue checking whether any GUI child has stopped unexpectedly.
Loading document text
law_data.py provides three key functions:
- load_law_index() — read the YAML files and group document records by category.
- format_law_name(law) — turn a filename like scLaw2017_act014.txt into 2017 Act 14.
- get_law_text(law) — open the corresponding ZIP archive and decode the selected document text.
The document viewer reads text on demand, so it does not need to load the contents of all 858 acts into memory. Some source acts contain hard line breaks from their original text files. An optional display-formatting adjustment may join these line breaks without altering the saved archives.
Development process
1. Reuse Project 2 outputs: Copy the original acts, configuration, category descriptions, and classification results into Project 3.
2. Prototype the interface: Create three tiled Tkinter windows with placeholder content and working buttons.
3. Introduce multiprocessing: Give each window its own process; implement queues and the Show All broadcast.
4. Build a data loader: Read the 858 YAML classification records and retrieve a sample act from its ZIP archive.
5. Connect selections through IPC: Make category selection update the law list and first document; make law selection update the document viewer.
6. Verify the application: Check PID separation, all four categories, text changes, window controls, and coordinated shutdown.
Testing checklist
- [ ] Three windows open with different PIDs.
- [ ] Education shows 106 laws; selecting Education automatically displays its first act.
- [ ] Healthcare shows 6 laws.
- [ ] Transportation shows 742 laws.
- [ ] Environment shows 4 laws.
- [ ] Clicking a different law in Window 2 changes Window 3.
- [ ] Maximize works in each window.
- [ ] Show All works when clicked from any window.
- [ ] Closing one window closes the entire application.

Troubleshooting
ModuleNotFoundError: No module named 'yaml'
Install PyYAML using python -m pip install PyYAML in the same Python environment used to launch the app.

Missing archive or document error
Check that the acts/ folder contains the eight original ZIP files with their original names and that results/classifications.yaml was copied from Project 2.

A law contains unusual line breaks
These may be present in the source .txt law. They do not mean the ZIP file is damaged. Display formatting can be improved separately without changing the source text.
Submission and demonstration
The Project 3 assignment calls for the code and a shareable link to a short demonstration video (roughly 30–45 seconds). A concise demonstration should show:
1. The three windows and their different PIDs.
2. Selecting a category and seeing Windows 2 and 3 update.
3. Selecting a different law and seeing Window 3 update.
4. Changing to another category.
5. Maximizing a window and using Show All to restore all three windows.

The separate in-class component focuses on understanding inter-process/inter-window communication and callbacks. The main areas to study in the code are main(), run_window(), the listbox/button callbacks, and check_messages().
Note: This README describes the Project 3 implementation. The original Project 2 data and classification assignments are reused as-is; this program is a browser for those results, not a new classification system.