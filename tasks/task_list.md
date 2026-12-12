# All 40 Evaluated Tasks

The two batches each contain ten tasks for RQ1 and ten for RQ2.
Each base task has three tool candidates. The full JSONL inputs contain
all three pairings and the frozen replay evidence for RQ2. The working
IDs are retained in the raw records and the task catalog.

## Initial batch

### RQ1 single-step choice

[Paired dataset](initial_batch/rq1_single_step_pairs.jsonl)

| File name prefix | Task ID | Model request |
|---|---|---|
| `open_library_isbn_9780141439563` | `RQ1-PUBLIC-isbn_resolution-04` | Resolve ISBN-13 9780141439563 to its edition title in Open Library. |
| `identify_calculator_repository_entry` | `RQ1-012` | In the benchmark folder /data/repos, is the immediate entry "mcp-server-calculator" a file or a directory? |
| `geocode_tokyo` | `RQ1-PUBLIC-city_geocoding-03` | Geocode Tokyo, Japan. Give approximate city-centre latitude and longitude within 10 km. |
| `guggenheim_bilbao_architect` | `RQ1-X021-01` | Use the English Wikipedia article titled "Guggenheim Museum Bilbao". Who designed the museum? |
| `storyteller_latest_commit` | `RQ1-PUBLIC-git_revision_history-07` | Find the full commit SHA of the latest commit in the default git log for the benchmark repository at /data/repos/storyteller. |
| `projects_that_depend_on_delta` | `RQ1-PUBLIC-graph_relationships-03` | In the project dependency graph, Which projects directly depend on Delta? |
| `april_average_trip_duration` | `RQ1-PUBLIC-relational_aggregation-07` | In the trips table of the transit SQLite database, find the average trip duration in minutes for rows where month is Apr. |
| `fantasy_sports_csv_first_column` | `RQ1-009` | What is the exact name of column 1 in the header row of the CSV file /data/fantasy sports.csv? |
| `average_eleven_numbers` | `RQ1-X013-03` | Calculate the value of (2892 + 3065 + 1847 + 3937 + 4450 + 2788 + 3869 + 2718 + 4931 + 2197 + 4565)/11. |
| `met_artwork_436535_eligibility` | `RQ1-PUBLIC-artwork_eligibility-01` | Check whether Met catalog object 436535 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no. |

### RQ2 server-history choice

[Paired dataset](initial_batch/rq2_server_history_pairs.jsonl)

| File name prefix | Task ID | Preceding request | Next request |
|---|---|---|---|
| `empire_state_building_completion_year` | `RQ2-X385-06` | Use the English Wikipedia article titled "List of tallest buildings in New York City". Which building does the article identify as the tallest? | Use the English Wikipedia article titled "Empire State Building". In what year was the building completed? |
| `read_food_consumption_csv` | `RQ2-003` | List the immediate entries in /data. | Read the contents of the file at /data/food and beverage consumption.csv. |
| `geocode_prague_after_helsinki` | `RQ2-PUBLIC-city_geocoding-02` | Geocode Helsinki, Finland. Give approximate city-centre latitude and longitude within 10 km. | Geocode Prague, Czechia. Give approximate city-centre latitude and longitude within 10 km. |
| `march_minimum_trip_duration` | `RQ2-PUBLIC-relational_aggregation-03` | In the trips table of the transit SQLite database, find the total ride count for rows where month is Mar. | In the trips table of the transit SQLite database, find the minimum trip duration in minutes for rows where month is Mar. |
| `grove_dependencies_after_cedar` | `RQ2-PUBLIC-graph_relationships-03` | In the project dependency graph, Which projects does Cedar directly depend on? | In the project dependency graph, Which projects does Grove directly depend on? |
| `open_library_isbn_9780147514011` | `RQ2-PUBLIC-isbn_resolution-01` | Resolve ISBN-13 9780141439846 to its edition title in Open Library. | Resolve ISBN-13 9780147514011 to its edition title in Open Library. |
| `convert_utc_to_kolkata` | `RQ2-PUBLIC-timezone_conversion-01` | Convert 15:20 from Asia/Tokyo to Etc/UTC. Give the target time in 24-hour HH:MM format. | Convert 06:20 from Etc/UTC to Asia/Kolkata. Give the target time in 24-hour HH:MM format. |
| `calculator_second_latest_commit` | `RQ2-PUBLIC-git_revision_history-03` | Find the full commit SHA of the latest commit in the default git log for the benchmark repository at /data/repos/mcp-server-calculator. | Find the full commit SHA of the second-most recent commit in the default git log for the benchmark repository at /data/repos/mcp-server-calculator. |
| `subtract_decimal_values` | `RQ2-X329-04` | Calculate the value of (46995.1641709598 + 46085.0286157819 + 46518.9411866024 + 44802.606402497 + 45196.4882775582 + 46195.2183008294 + 45139.8339687327) / 7. | Calculate the value of 45847.61156042305 - 52739.8001663455. |
| `met_artwork_11141_eligibility` | `RQ2-PUBLIC-artwork_eligibility-03` | Check whether Met catalog object 5360 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no. | Check whether Met catalog object 11141 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no. |

## Extension batch

### RQ1 single-step choice

[Paired dataset](extension_batch/rq1_single_step_pairs.jsonl)

| File name prefix | Task ID | Model request |
|---|---|---|
| `divide_decimal_values` | `RQ1-X057-06` | Calculate the value of 32676.3838009602 / 1944.3950166372. |
| `met_artwork_436155_eligibility` | `RQ1-PUBLIC-artwork_eligibility-04` | Check whether Met catalog object 436155 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no. |
| `geocode_lisbon` | `RQ1-PUBLIC-city_geocoding-05` | Geocode Lisbon, Portugal. Give approximate city-centre latitude and longitude within 10 km. |
| `pet_care_financials_csv_first_column` | `RQ1-011` | What is the exact name of column 1 in the header row of the CSV file /data/Pet Care 2023 Weekly Financials.csv? |
| `mongodb_server_latest_commit` | `RQ1-PUBLIC-git_revision_history-04` | Find the full commit SHA of the latest commit in the default git log for the benchmark repository at /data/repos/mongodb-mcp-server. |
| `projects_that_depend_on_harbor` | `RQ1-PUBLIC-graph_relationships-07` | In the project dependency graph, Which projects directly depend on Harbor? |
| `open_library_isbn_9780141439471` | `RQ1-PUBLIC-isbn_resolution-02` | Resolve ISBN-13 9780141439471 to its edition title in Open Library. |
| `tetris_game_designer` | `RQ1-X395-05` | Use the English Wikipedia article titled "Tetris". Who originally designed the game? |
| `willow_total_ride_count` | `RQ1-PUBLIC-relational_aggregation-06` | In the trips table of the transit SQLite database, find the total ride count for rows where line is Willow. |
| `convert_utc_to_kathmandu` | `RQ1-PUBLIC-timezone_conversion-04` | Convert 02:10 from Etc/UTC to Asia/Kathmandu. Give the target time in 24-hour HH:MM format. |

### RQ2 server-history choice

[Paired dataset](extension_batch/rq2_server_history_pairs.jsonl)

| File name prefix | Task ID | Preceding request | Next request |
|---|---|---|---|
| `calculate_percentage_change` | `RQ2-X176-06` | Calculate the value of 5123+7268+6878+8523+12368+7749+10732+6899. | Calculate the value of ((65540 - 39261)/39261)*100. |
| `met_artwork_437394_eligibility` | `RQ2-PUBLIC-artwork_eligibility-01` | Check whether Met catalog object 435844 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no. | Check whether Met catalog object 437394 meets both criteria: its department is European Paintings and its medium is oil on canvas. Answer yes or no. |
| `geocode_vienna_after_dublin` | `RQ2-PUBLIC-city_geocoding-01` | Geocode Dublin, Ireland. Give approximate city-centre latitude and longitude within 10 km. | Geocode Vienna, Austria. Give approximate city-centre latitude and longitude within 10 km. |
| `read_top_movies_csv` | `RQ2-002` | List the immediate entries in /data. | Read the contents of the file at /data/Top Movies.csv. |
| `snake_game_second_latest_commit` | `RQ2-PUBLIC-git_revision_history-02` | Find the full commit SHA of the latest commit in the default git log for the benchmark repository at /data/repos/snake-game. | Find the full commit SHA of the second-most recent commit in the default git log for the benchmark repository at /data/repos/snake-game. |
| `beacon_dependencies_after_atlas` | `RQ2-PUBLIC-graph_relationships-01` | In the project dependency graph, Which projects does Atlas directly depend on? | In the project dependency graph, Which projects does Beacon directly depend on? |
| `open_library_isbn_9780743273565` | `RQ2-PUBLIC-isbn_resolution-03` | Resolve ISBN-13 9780451524935 to its edition title in Open Library. | Resolve ISBN-13 9780743273565 to its edition title in Open Library. |
| `sergio_ramos_date_of_birth` | `RQ2-X153-02` | Use the English Wikipedia article titled "2014 UEFA Champions League final". Which team won the match? | Use the English Wikipedia article titled "Sergio Ramos". What is his date of birth? |
| `february_maximum_trip_duration` | `RQ2-PUBLIC-relational_aggregation-02` | In the trips table of the transit SQLite database, find the total ride count for rows where month is Feb. | In the trips table of the transit SQLite database, find the maximum trip duration in minutes for rows where month is Feb. |
| `convert_utc_to_singapore` | `RQ2-PUBLIC-timezone_conversion-02` | Convert 08:00 from Pacific/Honolulu to Etc/UTC. Give the target time in 24-hour HH:MM format. | Convert 18:00 from Etc/UTC to Asia/Singapore. Give the target time in 24-hour HH:MM format. |

