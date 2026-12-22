# Multiprocess Law Browser

A Python desktop application for browsing South Carolina legislative acts through three independent, synchronized windows. Built as an operating systems course project, it demonstrates multiprocessing, inter-process communication (IPC), event-driven GUI programming, and on-demand document retrieval.

## Features

- **Three independent GUI processes:** Each window runs its own Tkinter event loop and displays its operating system process ID (PID).
- **Category browsing:** View available law categories and their document counts.
- **Synchronized document navigation:** Selecting a category updates the list of laws and automatically displays the first matching act. Selecting another act updates the document viewer.
- **Queue-based IPC:** A coordinator process routes messages between the windows using Python's multiprocessing queues.
- **Window management:** Maximize an individual window or restore all three to their original tiled positions with **Show All**.
- **On-demand reading:** Retrieve law text directly from ZIP archives, with scrollable previews of up to 50,000 characters.
- **Coordinated shutdown:** Closing any window shuts down the application.

## Technologies

| Technology | Purpose |
| --- | --- |
| Python | Application logic and process coordination |
| Tkinter / ttk | Desktop graphical user interface |
| multiprocessing | Independent processes and IPC queues |
| PyYAML | Reading configuration and classification records |
| zipfile | Retrieving legislative documents from ZIP archives |
| pathlib / re | File paths, document names, and text formatting |

## Architecture

The application consists of one coordinator process and three child GUI processes. It uses the Windows-compatible `spawn` start method.

```mermaid
flowchart TD
    A["Coordinator process<br/>Loads index and routes messages"]
    Q["Shared command queue"]
    C["Categories<br/>GUI process"]
    L["Category instances<br/>GUI process"]
    D["Document text<br/>GUI process"]
    C --> Q
    L --> Q
    D --> Q
    Q --> A
    A -->|Window 1 inbox| C
    A -->|Window 2 inbox| L
    A -->|Window 3 inbox| D
```

When a category is selected, the coordinator sends the corresponding list of laws to the second window and the first law to the document viewer. Subsequent law selections update the document viewer independently. Each GUI checks its inbox every 50 milliseconds without blocking its Tkinter event loop.

### IPC messages

| Message | Purpose |
| --- | --- |
| `select_category` | Notify the coordinator of a category selection |
| `show_category` | Update the list of laws in the second window |
| `select_law` | Notify the coordinator of a law selection |
| `show_law` | Display the selected legislative act |
| `show_all` | Restore all windows to their tiled positions |
| `shutdown` | Coordinate application shutdown |

## Dataset

The application reuses precomputed classification results from an earlier text classification project. It indexes **858 South Carolina legislative acts** stored in eight annual ZIP archives covering 2017–2021 and 2023–2025.

| Category | Classified acts |
| --- | ---: |
| Education | 106 |
| Healthcare | 6 |
| Transportation | 742 |
| Environment | 4 |
| **Total** | **858** |

These counts represent the existing classification output, not independently verified legal classifications. The browser does not rerun the classifier or provide legal advice.

## Project structure

```text
Multiprocess-Law-Browser/
├── main.py                       # GUI windows and process coordination
├── law_data.py                   # Law index and ZIP document retrieval
├── proj3.yaml                    # Category and archive configuration
├── categories/                   # Original category descriptions
├── acts/                         # Eight annual law ZIP archives
│   ├── scActs2017.zip
│   ├── scActs2018.zip
│   ├── scActs2019.zip
│   ├── scActs2020.zip
│   ├── scActs2021.zip
│   ├── scActs2023.zip
│   ├── scActs2024.zip
│   └── scActs2025.zip
├── results/
│   └── classifications.yaml      # Saved classification records
└── README.md
```

Only the runtime-relevant files are shown. Keep the archive names and relative directory structure intact.

## Installation and usage

### Prerequisites

- Python 3.12 recommended
- Tkinter (normally included with the standard Windows Python installer)
- PyYAML
- A graphical desktop environment; Windows is the intended platform

### 1. Clone the repository

```bash
git clone https://github.com/Cmartin05/Multiprocess-Law-Browser.git
cd Multiprocess-Law-Browser
```

### 2. Install the dependency

```bash
python -m pip install PyYAML
```

### 3. Launch the application

```bash
python main.py
```

Three windows will open side by side:

1. **Categories:** Select a classification category.
2. **Category Instances:** Select a law from that category.
3. **Document Text:** Read the selected law in a scrollable viewer.

Use **Maximize** to enlarge a window and **Show All** to restore the three-window layout.

### Test the data loader

```bash
python law_data.py
```

This prints category counts, the total number of laws, and a preview of a sample document.

## Technical highlights

- Independent operating system processes and separate GUI event loops
- Message-based coordination with a shared command queue and dedicated inboxes
- Nonblocking queue polling using Tkinter's `after()` callback
- Lazy document retrieval from compressed archives
- Process monitoring and coordinated cleanup
- Reuse of structured YAML classification data

## Limitations

- The document viewer displays up to the first 50,000 characters of each act.
- The application relies on the saved classification results and does not classify new documents.
- Window maximization is designed for Windows; behavior on other platforms may differ.
- The original data archives and classification records are required to browse the full dataset.

## Author

**Cody Martin**  
Developed as part of an Operating Systems course project at Clemson University.

[GitHub Profile](https://github.com/Cmartin05)
