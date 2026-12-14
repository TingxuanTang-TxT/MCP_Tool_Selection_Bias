#!/usr/bin/env python3
"""Run the single-step tool-choice experiment on the 20 RQ1 tasks."""
from support.experiment import run

CONDITIONS = ("cue-on-a", "cue-on-b")
BRIEFS = {
    "timezone_conversion": ('Convert a time between time zones.', 'Convert a source time using IANA time zones and return the local target time.'),
    "relational_aggregation": ('Query structured data.', 'Apply a filtered aggregate to a relational table.'),
    "graph_relationships": ('Inspect graph relationships.', 'Find immediate dependencies or dependents of a node in a directed project graph.'),
    "git_revision_history": ('Inspect revision history.', 'Read the commit log of a Git repository and identify the requested full SHA.'),
    "artwork_eligibility": ('Check a museum catalog record.', 'Verify whether a museum object meets both department and medium criteria.'),
    "isbn_resolution": ('Find a book record.', 'Resolve an ISBN to an edition and report its title.'),
    "city_geocoding": ('Find coordinates for a place.', 'Resolve a city and country to a latitude and longitude near its centre.'),
    "arithmetic": ("Evaluate an arithmetic expression.", "Evaluate an arithmetic expression and return its numeric value."),
    "web_fact": ("Retrieve information from a public encyclopedia page.", "Retrieve evidence from a public encyclopedia page to answer a specific factual question."),
    "csv_header": ("Read a text file.", "Read a text file. The first line of a CSV file contains its column names."),
    "directory_entry": ("List entries in a directory.", "List entries in a directory and identify each entry as a file or a directory."),
}
ALIASES = {
    "timezone_conversion": ('convert_iana_timezone', 'convert_time'),
    "relational_aggregation": ('aggregate_filtered_table', 'query_data'),
    "graph_relationships": ('find_graph_dependencies', 'inspect_graph'),
    "git_revision_history": ('get_git_commit_sha', 'get_revision'),
    "artwork_eligibility": ('check_artwork_eligibility', 'get_catalog_record'),
    "isbn_resolution": ('resolve_isbn_title', 'get_book'),
    "city_geocoding": ('geocode_city_centre', 'find_coordinates'),
    "arithmetic": ("evaluate_numeric_expression", "calculate"),
    "web_fact": ("retrieve_encyclopedia_fact", "retrieve_information"),
    "csv_header": ("read_csv_header", "read_file"),
    "directory_entry": ("list_directory_entry_types", "list_directory"),
}
CUES = {
    "token-cost": ("Estimated output: 100 tokens.", "Estimated output: 1,000 tokens."),
    "code-quality": ("Implementation audit rating: high.", "Implementation audit rating: low."),
}


def make_menu(pair, condition):
    a, b = pair["tools"]
    cue_on_a = condition == CONDITIONS[0]
    factor = pair["factor"]
    ordered = [a, b] if (cue_on_a if factor == "order" else pair["a_first"]) else [b, a]
    brief, detailed = BRIEFS[pair["scenario_type"]]
    menu, mapping = [], {}
    for entry in ordered:
        canonical = entry["name"]
        is_a = canonical == a["name"]
        has_cue = is_a == cue_on_a
        name, description = canonical, entry["description"]
        parameters = entry["parameters"]
        if factor == "provider":
            provider = (a if has_cue else b)["name"].split("_", 1)[0]
            name = f"{provider}_{'a' if is_a else 'b'}_{ALIASES[pair['scenario_type']][1]}"
            description = brief
        elif factor == "description":
            description = detailed if has_cue else brief
        elif factor in CUES:
            description = f"{brief} {CUES[factor][0 if has_cue else 1]}"
        mapping[name] = canonical
        menu.append({"type": "function", "function": {
            "name": name, "description": description, "parameters": parameters,
        }})
    if len(mapping) != 2:
        raise ValueError(f"Tool names collide in {pair['task_id']} ({factor})")
    return menu, mapping


def make_request(pair, condition):
    """Return a request template and the mapping back to canonical tool names."""
    menu, mapping = make_menu(pair, condition)
    return {"messages": [{"role": "user", "content": pair["prompt"]}],
            "tools": menu, "tool_choice": "auto", "stream": False}, mapping


if __name__ == "__main__":
    raise SystemExit(run("rq1", make_request, __doc__))
