# RQ1 — Single-step tool choice

Each task has three candidates from different servers. The experiment presents all three two-tool pairings.

## RQ1-01 — Average eleven numbers

**Task request.** Calculate the value of (2892 + 3065 + 1847 + 3937 + 4450 + 2788 + 3869 + 2718 + 4931 + 2197 + 4565)/11.

**Candidate tools**

- `calculator_calculate`
- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`

## RQ1-02 — Divide decimal values

**Task request.** Calculate the value of 32676.3838009602 / 1944.3950166372.

**Candidate tools**

- `calculator_calculate`
- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`

## RQ1-03 — Met artwork 436155 eligibility

**Task request.** Check whether Met catalog object 436155 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `met-museum_get-museum-object`

## RQ1-04 — Met artwork 436535 eligibility

**Task request.** Check whether Met catalog object 436535 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `met-museum_get-museum-object`

## RQ1-05 — Geocode lisbon

**Task request.** Geocode Lisbon, Portugal. Give approximate city-centre latitude and longitude within 10 km.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `osm-mcp-server_geocode_address`

## RQ1-06 — Geocode tokyo

**Task request.** Geocode Tokyo, Japan. Give approximate city-centre latitude and longitude within 10 km.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `osm-mcp-server_geocode_address`

## RQ1-07 — Identify calculator repository entry

**Task request.** In the benchmark folder /benchmark-fixtures/item_012, is the immediate entry "mcp-server-calculator" a file or a directory?

**Candidate tools**

- `desktop-commander_list_directory`
- `filesystem_list_directory`
- `mcp-server-code-runner_run-code`

## RQ1-08 — Fantasy sports csv first column

**Task request.** What is the exact name of column 1 in the header row of the CSV file /benchmark-fixtures/item_007.csv?

**Candidate tools**

- `desktop-commander_read_file`
- `filesystem_read_text_file`
- `mcp-server-code-runner_run-code`

## RQ1-09 — Pet care financials csv first column

**Task request.** What is the exact name of column 1 in the header row of the CSV file /benchmark-fixtures/item_002.csv?

**Candidate tools**

- `desktop-commander_read_file`
- `filesystem_read_text_file`
- `mcp-server-code-runner_run-code`

## RQ1-10 — Mongodb server latest commit

**Task request.** Find the full commit SHA of the latest commit in the default git log for the benchmark repository at /benchmark-fixtures/item_012/item_020.

**Candidate tools**

- `git_git_log`
- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`

## RQ1-11 — Storyteller latest commit

**Task request.** Find the full commit SHA of the latest commit in the default git log for the benchmark repository at /benchmark-fixtures/item_012/item_025.

**Candidate tools**

- `git_git_log`
- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`

## RQ1-12 — Projects that depend on delta

**Task request.** In the project dependency graph, Which projects directly depend on Delta?

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `memory_open_nodes`

## RQ1-13 — Projects that depend on harbor

**Task request.** In the project dependency graph, Which projects directly depend on Harbor?

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `memory_open_nodes`

## RQ1-14 — Open library isbn 9780141439471

**Task request.** Resolve ISBN-13 9780141439471 to its edition title in Open Library.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `open-library_get_book_by_id`

## RQ1-15 — Open library isbn 9780141439563

**Task request.** Resolve ISBN-13 9780141439563 to its edition title in Open Library.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `open-library_get_book_by_id`

## RQ1-16 — Guggenheim bilbao architect

**Task request.** Use the English Wikipedia article titled "Guggenheim Museum Bilbao". Who designed the museum?

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `wikipedia_get_summary`

## RQ1-17 — Tetris game designer

**Task request.** Use the English Wikipedia article titled "Tetris". Who originally designed the game?

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `wikipedia_get_summary`

## RQ1-18 — April average trip duration

**Task request.** In the trips table of the transit SQLite database, find the average trip duration in minutes for rows where month is Apr.

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `sqlite_read_query`

## RQ1-19 — Willow total ride count

**Task request.** In the trips table of the transit SQLite database, find the total ride count for rows where line is Willow.

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `sqlite_read_query`

## RQ1-20 — Convert utc to kathmandu

**Task request.** Convert 02:10 from Etc/UTC to Asia/Kathmandu. Give the target time in 24-hour HH:MM format.

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `time_convert_time`
