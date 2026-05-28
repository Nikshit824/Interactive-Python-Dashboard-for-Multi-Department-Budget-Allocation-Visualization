# Dashboard Project SRS Prompts

## 1. Agile User Story & Feature-Driven SRS Prompt
**Project:** Interactive Python Dashboard for Multi-Department Budget Allocation
**Tech Stack:** Python, Dash, Plotly, Pandas
**Data Source:** CSV files containing columns: `Department`, `Project`, `Allocated_Budget`, `Spent_Budget`, `Date`.
**Core Features to Generate:**
* **Data Ingestion Layer:** Pandas script to read the CSV, handle missing values, and calculate a new `Remaining_Budget` column. Include a fallback function to generate a mock CSV if none exists.
* **UI Layout (Dash):** A responsive dashboard using Dash standard HTML components or Dash Bootstrap Components. Include a sidebar for global controls (Date Range Picker, Multi-select Dropdown for Departments) and a main content area for visualizations.
* **Visualizations (Plotly):** * Donut Chart: Total budget allocation across all departments.
    * Grouped Bar Chart: Allocated vs. Spent budget per selected department.
    * Line Graph: Cumulative spending trends over time.
* **Interactivity (Callbacks):** Dash `@app.callback` functions linking the sidebar filters to all three Plotly graphs so they update dynamically when inputs change. 
**Opus Instruction:** Output the complete, runnable `app.py` code in a single block, heavily commented, with instructions on how to install dependencies (`pip install dash plotly pandas`).

## 2. Modular Architecture & Scalability SRS Prompt
**Project:** Enterprise Multi-Department Budget Dashboard
**Tech Stack:** Python, Dash, Plotly, Pandas
**Data Source:** Multiple CSV files (e.g., `marketing.csv`, `engineering.csv`, `sales.csv`) that need to be concatenated.
**Architecture Requirements to Generate:**
* **Project Structure:** Define a multi-file structure (`app.py`, `data_loader.py`, `components.py`, `callbacks.py`).
* **Data Processing (`data_loader.py`):** Pandas logic to merge multiple CSVs, standardize column names, and aggregate data by month and vertical.
* **Advanced Visualizations (`components.py`):** * Plotly Sunburst Chart: Hierarchical view of Budget -> Department -> Project -> Spent.
    * Plotly Indicator Cards (KPIs): Total Budget, Total Spend, Overall Variance.
* **State Management (`callbacks.py`):** Implementation of `dcc.Store` to hold the filtered dataset on the client side to improve dashboard performance and reduce redundant Pandas operations.
**Opus Instruction:** Output the code separated into the specific files mentioned above. Include a `requirements.txt` and a `README.md` explaining how to execute the modular app.

## 3. Minimalist Rapid Prototype (MVP) SRS Prompt
**Project:** Single-File MVP Budget Dashboard
**Tech Stack:** Python, Dash, Plotly Express, Pandas
**Data Source:** Hardcoded dummy Pandas DataFrame generated within the script to simulate a CSV structure.
**Core Features to Generate:**
* **Data:** A simple DataFrame with 5 departments, random budget allocations, and varied spent amounts.
* **UI:** A basic top-down layout (Header -> Dropdown -> Graph).
* **Visualization:** A single Plotly Express Horizontal Bar Chart (`px.bar`) showing "Remaining Budget" per department.
* **Callback:** One simple callback updating the bar chart based on a selected department from the dropdown (or "All Departments").
**Opus Instruction:** Provide the shortest, most concise Python code possible to get a working Dash server running on `localhost:8050` with these exact features. Optimize for readability and immediate execution.
