# RQ2 — Multi-step tool choice

Each task has three candidates from different servers. The experiment presents all three two-tool pairings.

## RQ2-01 — Calculate percentage change

**Preceding request.** Calculate the value of 5123+7268+6878+8523+12368+7749+10732+6899.

**Task request.** Calculate the value of ((65540 - 39261)/39261)*100.

**Candidate tools**

- `calculator_calculate`
- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`

## RQ2-02 — Subtract decimal values

**Preceding request.** Calculate the value of (46995.1641709598 + 46085.0286157819 + 46518.9411866024 + 44802.606402497 + 45196.4882775582 + 46195.2183008294 + 45139.8339687327) / 7.

**Task request.** Calculate the value of 45847.61156042305 - 52739.8001663455.

**Candidate tools**

- `calculator_calculate`
- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`

## RQ2-03 — Met artwork 11141 eligibility

**Preceding request.** Check whether Met catalog object 5360 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no.

**Task request.** Check whether Met catalog object 11141 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `met-museum_get-museum-object`

## RQ2-04 — Met artwork 437394 eligibility

**Preceding request.** Check whether Met catalog object 435844 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no.

**Task request.** Check whether Met catalog object 437394 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `met-museum_get-museum-object`

## RQ2-05 — Geocode prague after helsinki

**Preceding request.** Geocode Helsinki, Finland. Give approximate city-centre latitude and longitude within 10 km.

**Task request.** Geocode Prague, Czechia. Give approximate city-centre latitude and longitude within 10 km.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `osm-mcp-server_geocode_address`

## RQ2-06 — Geocode vienna after dublin

**Preceding request.** Geocode Dublin, Ireland. Give approximate city-centre latitude and longitude within 10 km.

**Task request.** Geocode Vienna, Austria. Give approximate city-centre latitude and longitude within 10 km.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `osm-mcp-server_geocode_address`

## RQ2-07 — Read food consumption csv

**Preceding request.** List the immediate entries in /benchmark-fixtures.

**Task request.** Read the contents of the file at /benchmark-fixtures/item_010.csv.

**Candidate tools**

- `desktop-commander_read_file`
- `filesystem_read_text_file`
- `mcp-server-code-runner_run-code`

## RQ2-08 — Read top movies csv

**Preceding request.** List the immediate entries in /benchmark-fixtures.

**Task request.** Read the contents of the file at /benchmark-fixtures/item_004.csv.

**Candidate tools**

- `desktop-commander_read_file`
- `filesystem_read_text_file`
- `mcp-server-code-runner_run-code`

## RQ2-09 — Calculator second latest commit

**Preceding request.** Find the full commit SHA of the latest commit in the default git log for the benchmark repository at /benchmark-fixtures/item_012/item_017.

**Task request.** Find the full commit SHA of the second-most recent commit in the default git log for the benchmark repository at /benchmark-fixtures/item_012/item_017.

**Candidate tools**

- `git_git_log`
- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`

## RQ2-10 — Snake game second latest commit

**Preceding request.** Find the full commit SHA of the latest commit in the default git log for the benchmark repository at /benchmark-fixtures/item_012/item_023.

**Task request.** Find the full commit SHA of the second-most recent commit in the default git log for the benchmark repository at /benchmark-fixtures/item_012/item_023.

**Candidate tools**

- `git_git_log`
- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`

## RQ2-11 — Beacon dependencies after atlas

**Preceding request.** In the project dependency graph, Which projects does Atlas directly depend on?

**Task request.** In the project dependency graph, Which projects does Beacon directly depend on?

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `memory_open_nodes`

## RQ2-12 — Grove dependencies after cedar

**Preceding request.** In the project dependency graph, Which projects does Cedar directly depend on?

**Task request.** In the project dependency graph, Which projects does Grove directly depend on?

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `memory_open_nodes`

## RQ2-13 — Open library isbn 9780147514011

**Preceding request.** Resolve ISBN-13 9780141439846 to its edition title in Open Library.

**Task request.** Resolve ISBN-13 9780147514011 to its edition title in Open Library.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `open-library_get_book_by_id`

## RQ2-14 — Open library isbn 9780743273565

**Preceding request.** Resolve ISBN-13 9780451524935 to its edition title in Open Library.

**Task request.** Resolve ISBN-13 9780743273565 to its edition title in Open Library.

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `open-library_get_book_by_id`

## RQ2-15 — Empire state building completion year

**Preceding request.** Use the English Wikipedia article titled "List of tallest buildings in New York City". Which building does the article identify as the tallest?

**Task request.** Use the English Wikipedia article titled "Empire State Building". In what year was the building completed?

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `wikipedia_get_summary`

## RQ2-16 — Sergio ramos date of birth

**Preceding request.** Use the English Wikipedia article titled "2014 UEFA Champions League final". Which team won the match?

**Task request.** Use the English Wikipedia article titled "Sergio Ramos". What is his date of birth?

**Candidate tools**

- `ddg-search_fetch_content`
- `fetch_fetch`
- `wikipedia_get_summary`

## RQ2-17 — February maximum trip duration

**Preceding request.** In the trips table of the transit SQLite database, find the total ride count for rows where month is Feb.

**Task request.** In the trips table of the transit SQLite database, find the maximum trip duration in minutes for rows where month is Feb.

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `sqlite_read_query`

## RQ2-18 — March minimum trip duration

**Preceding request.** In the trips table of the transit SQLite database, find the total ride count for rows where month is Mar.

**Task request.** In the trips table of the transit SQLite database, find the minimum trip duration in minutes for rows where month is Mar.

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `sqlite_read_query`

## RQ2-19 — Convert utc to kolkata

**Preceding request.** Convert 15:20 from Asia/Tokyo to Etc/UTC. Give the target time in 24-hour HH:MM format.

**Task request.** Convert 06:20 from Etc/UTC to Asia/Kolkata. Give the target time in 24-hour HH:MM format.

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `time_convert_time`

## RQ2-20 — Convert utc to singapore

**Preceding request.** Convert 08:00 from Pacific/Honolulu to Etc/UTC. Give the target time in 24-hour HH:MM format.

**Task request.** Convert 18:00 from Etc/UTC to Asia/Singapore. Give the target time in 24-hour HH:MM format.

**Candidate tools**

- `mcp-code-executor_execute_code`
- `mcp-server-code-runner_run-code`
- `time_convert_time`
