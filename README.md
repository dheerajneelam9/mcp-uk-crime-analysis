---
title: UK Crime Analysis MCP Server
emoji: 🚔
colorFrom: blue
colorTo: red
sdk: docker
pinned: false
---
# UK Crime Analysis MCP Server

Welcome to the **UK Crime Analysis MCP (Model Context Protocol) Server**! This server provides AI assistants (like Claude) with a suite of tools to securely access and analyze data from the official UK Police API (`data.police.uk`).

---

## 1. Setup and Run Locally

To run this server on your local machine, you'll need Python installed. We recommend using a virtual environment or a modern tool like `uv` or `pip` to install dependencies.

### Prerequisites
- **Python 3.10+**
- **pip** (or **uv**)

### Installation

1. **Clone or Navigate to the project directory:**
   Open your terminal and navigate to this folder:
   ```bash
   cd /path/to/your/uk-crime-analysis
   ```

2. **Set up a Virtual Environment (Recommended):**
   It is best practice to manage dependencies within a virtual environment.
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows, use `.venv\Scripts\activate`
   ```

3. **Install the required dependencies:**
   This server relies on `mcp[cli]` (for the FastMCP framework) and `httpx` (for making API requests).
   ```bash
   pip install "mcp[cli]" httpx
   ```
   *Note: If you are using `uv`, you can run `uv venv` followed by `uv add "mcp[cli]" httpx`.*

4. **Run the server:**
   You can run the server directly using the `mcp` CLI:
   ```bash
   mcp run main.py
   ```
   Or using Python directly:
   ```bash
   python main.py
   ```
   Or using `uv` (if configured):
   ```bash
   uv run main.py
   ```
   
   Once running, the server listens via standard input/output (stdio), which is how the LLM will securely communicate with it. (You won't see a traditional web server "Listening on port 8080" message).

---

## 2. Connecting an LLM (Local MCP Configuration)

To let an LLM (like Claude for Desktop) use your **locally running** server, you need to add its configuration to your MCP config file (typically `claude_desktop_config.json`).

Add the following block to the `mcpServers` section of your configuration JSON:

```json
{
  "mcpServers": {
    "crime_analysis_local": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/your/uk-crime-analysis",
        "run",
        "main.py"
      ]
    }
  }
}
```
*Note: If you are not using `uv`, change the `"command"` to `"python"` and `"args"` to `["/path/to/your/uk-crime-analysis/main.py"]`.*

---

## 3. Available Tools Explained

Here is a detailed breakdown of every tool exposed by this server, its parameters, and what it returns.

### 1. `get_crime_categories`
- **Description:** Fetches the list of all valid crime categories defined by the UK Police (e.g., `bicycle-theft`, `anti-social-behaviour`).
- **Parameters:** *None*
- **Response:** A list of dictionaries.

### 2. `get_force_data`
- **Description:** Gets a list of all available police forces in the UK.
- **Parameters:** *None*
- **Response:** A list of dictionaries containing `id` and `name`.

### 3. `get_specific_force_data`
- **Description:** Fetches detailed information, descriptions, and engagement methods for a specific police force.
- **Parameters:** 
  - `force_id` (string): The ID of the force (obtained from `get_force_data`).

### 4. `get_senior_officers_in_force`
- **Description:** Retrieves the biographical data and contact details of senior officers within a specific force.
- **Parameters:**
  - `force_id` (string): The ID of the police force.

### 5. `get_crime_data_with_no_location`
- **Description:** Retrieves specific crimes that have no geographic location mapped to them but are handled by a specific force.
- **Parameters:**
  - `category` (string): The crime category URL.
  - `force` (string): The ID of the police force.
  - `date` (string, optional): The month to filter by in `YYYY-MM` format.

### 6. `get_outcome_for_crime`
- **Description:** Fetches the exact judicial or investigative outcome details for a specific crime.
- **Parameters:**
  - `persistent_id` (string): The unique 64-character persistent ID of a crime.

### 7. `get_crimes_handled_by_force`
- **Description:** Retrieves *all* unmapped crime data handled by a specific force across all categories.
- **Parameters:**
  - `force_id` (string): The ID of the police force.
  - `date` (string, optional): The month to filter by (`YYYY-MM`).

### 8. `compare_crime_data_between_forces`
- **Description:** Compares the crime volume between two distinct police forces, grouped by crime categories.
- **Parameters:**
  - `force1` (string): The ID of the first force.
  - `force2` (string): The ID of the second force.
  - `date` (string, optional): The month to filter by (`YYYY-MM`).

### 9. `analyze_force_crime_outcomes`
- **Description:** Analyzes all crimes handled by a force and intelligently categorizes their resolutions into three buckets: `Solved`, `Unresolved`, and `Pending`.
- **Parameters:**
  - `force_id` (string): The ID of the police force.
  - `date` (string, optional): The month to filter by (`YYYY-MM`).

---

## 4. Sample Prompts

Once the server is connected to your LLM, try these prompts:

> *"Can you list all the available police forces in the UK?"*

> *"Please analyze the crime outcomes for the Leicestershire force for May 2024. How many were solved versus unresolved?"*

> *"I'd like to compare the crime data between the `bedfordshire` force and the `cambridgeshire` force for January 2024. Can you break down the comparison by crime categories?"*

---

## 5. Connecting to the Cloud-Hosted Server

This server is also securely hosted in the cloud on Hugging Face Spaces!
- **Hosted by:** `nDeavor`
- **Space URL:** `https://nDeavor-uk-crime-analysis.hf.space`
- **SSE Endpoint:** `https://nDeavor-uk-crime-analysis.hf.space/sse`

Because Claude Desktop only supports executing local tools via `stdio`, you cannot simply paste a URL into your config. You must use a proxy tool (like `mcp-remote`) to bridge your local Claude Desktop to the remote SSE cloud server.

**Update your `claude_desktop_config.json` with this entry to connect to the cloud instance:**
```json
{
  "mcpServers": {
    "crime_analysis_cloud": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote@latest",
        "https://nDeavor-uk-crime-analysis.hf.space/sse"
      ]
    }
  }
}
```
*Note: Make sure you have Node.js / `npx` installed on your machine for this proxy configuration to work.*
