from __future__ import annotations

import networkx as nx
import pandas as pd


def build_label_transition_network(
    frame: pd.DataFrame,
    case_col: str,
    label_col: str,
    time_col: str,
    min_edge_cases: int = 1,
) -> dict:
    """Build a directed network of within-case categorical label changes.

    Nodes are stringified labels participating in at least one retained edge.
    An edge A -> B means that two
    consecutive, timestamp-ordered events in the same case have labels A
    and B, respectively, and A != B.

    Pairs touching either event in a same-case, same-timestamp tie are
    excluded because their order cannot be established from timestamps.
    Missing labels are retained during pairing so the function never bridges
    across a missing event attribute.

    The returned network is descriptive. It does not establish a verified
    person/team handoff, responsibility transfer, workload, or causality.
    """
    required = [case_col, label_col, time_col]
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    if min_edge_cases < 1:
        raise ValueError("min_edge_cases must be at least 1")

    work = frame[required].copy()
    work["_orbit_time"] = pd.to_datetime(work[time_col], errors="coerce", utc=True)
    work = work.dropna(subset=[case_col, "_orbit_time"])
    work["_orbit_label"] = work[label_col].map(
        lambda value: str(value) if pd.notna(value) else None
    )
    work = work.sort_values([case_col, "_orbit_time"], kind="stable").reset_index(drop=True)

    if work.empty:
        empty_edges = pd.DataFrame(columns=[
            "from_label", "to_label", "event_count", "case_count",
            "median_gap_hours", "p90_gap_hours",
        ])
        empty_nodes = pd.DataFrame(columns=[
            "label", "in_degree", "out_degree", "weighted_in_degree",
            "weighted_out_degree", "pagerank", "betweenness",
        ])
        return {
            "graph": nx.DiGraph(),
            "edges": empty_edges,
            "nodes": empty_nodes,
            "diagnostics": {
                "cases": 0, "events": 0, "adjacent_pairs": 0,
                "ambiguous_timestamp_pairs": 0, "missing_label_pairs": 0,
                "unchanged_label_pairs": 0, "label_change_pairs": 0,
                "cases_with_label_changes": 0, "distinct_labels": 0,
            },
        }

    # A tie affects both adjacent pairs touching tied events, not only the
    # pair whose two timestamps are equal.
    work["_timestamp_tie"] = work.duplicated(
        subset=[case_col, "_orbit_time"], keep=False
    )
    grouped = work.groupby(case_col, sort=False)
    work["_next_label"] = grouped["_orbit_label"].shift(-1)
    work["_next_time"] = grouped["_orbit_time"].shift(-1)
    work["_next_tie"] = grouped["_timestamp_tie"].shift(-1).fillna(False).astype(bool)
    work["_gap_hours"] = (
        work["_next_time"] - work["_orbit_time"]
    ).dt.total_seconds() / 3600

    pairs = work[work["_next_time"].notna()].copy()
    adjacent_pairs = len(pairs)
    ambiguous = pairs[
        pairs["_timestamp_tie"] | pairs["_next_tie"]
    ]
    unambiguous = pairs[
        ~pairs["_timestamp_tie"] & ~pairs["_next_tie"]
    ].copy()
    missing_label = unambiguous[
        unambiguous["_orbit_label"].isna()
        | unambiguous["_next_label"].isna()
    ]
    labelled = unambiguous.dropna(subset=["_orbit_label", "_next_label"]).copy()
    unchanged = labelled[
        labelled["_orbit_label"] == labelled["_next_label"]
    ]
    changed = labelled[
        labelled["_orbit_label"] != labelled["_next_label"]
    ].copy()

    if changed.empty:
        edges = pd.DataFrame(columns=[
            "from_label", "to_label", "event_count", "case_count",
            "median_gap_hours", "p90_gap_hours",
        ])
    else:
        edges = (
            changed.groupby(["_orbit_label", "_next_label"], sort=False)
            .agg(
                event_count=(case_col, "size"),
                case_count=(case_col, "nunique"),
                median_gap_hours=("_gap_hours", "median"),
                p90_gap_hours=("_gap_hours", lambda values: values.quantile(.90)),
            )
            .reset_index()
            .rename(columns={
                "_orbit_label": "from_label",
                "_next_label": "to_label",
            })
            .sort_values(["case_count", "event_count"], ascending=False)
            .reset_index(drop=True)
        )

    # Only labels participating in retained transitions belong to this filtered network.
    graph = nx.DiGraph()
    retained_edges = edges[edges["case_count"] >= min_edge_cases]
    for row in retained_edges.itertuples(index=False):
        graph.add_edge(
            row.from_label,
            row.to_label,
            event_count=int(row.event_count),
            case_count=int(row.case_count),
            distance=1.0 / int(row.case_count),
        )

    if graph.number_of_edges():
        pagerank = nx.pagerank(graph, weight="case_count")
        betweenness = nx.betweenness_centrality(graph, weight="distance", normalized=True)
    else:
        pagerank = {node: 0.0 for node in graph.nodes}
        betweenness = {node: 0.0 for node in graph.nodes}

    node_rows = []
    for node in graph.nodes:
        node_rows.append({
            "label": node,
            "in_degree": int(graph.in_degree(node)),
            "out_degree": int(graph.out_degree(node)),
            "weighted_in_degree": int(graph.in_degree(node, weight="case_count")),
            "weighted_out_degree": int(graph.out_degree(node, weight="case_count")),
            "pagerank": float(pagerank[node]),
            "betweenness": float(betweenness[node]),
        })
    nodes = pd.DataFrame(node_rows, columns=[
        "label", "in_degree", "out_degree", "weighted_in_degree",
        "weighted_out_degree", "pagerank", "betweenness",
    ])
    if not nodes.empty:
        nodes = nodes.sort_values(
            ["pagerank", "weighted_in_degree", "weighted_out_degree"],
            ascending=False,
        ).reset_index(drop=True)

    diagnostics = {
        "cases": int(work[case_col].nunique()),
        "events": int(len(work)),
        "adjacent_pairs": int(adjacent_pairs),
        "ambiguous_timestamp_pairs": int(len(ambiguous)),
        "missing_label_pairs": int(len(missing_label)),
        "unchanged_label_pairs": int(len(unchanged)),
        "label_change_pairs": int(len(changed)),
        "cases_with_label_changes": int(changed[case_col].nunique()),
        "distinct_labels": int(work["_orbit_label"].nunique(dropna=True)),
        "edges_retained": int(graph.number_of_edges()),
        "min_edge_cases": int(min_edge_cases),
    }
    return {
        "graph": graph,
        "edges": edges,
        "nodes": nodes,
        "diagnostics": diagnostics,
    }
