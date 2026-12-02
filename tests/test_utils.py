import json

import numpy as np
import pandas as pd

from src.utils import (
    compute_average_points_by_season_rank,
    compute_ranking,
    compute_running_average,
    compute_running_average_ranking,
    plot_average_points_by_season_rank,
    plot_worst_event_place_by_final_rank,
)


def _unique_object_pairs(pairs):
    clubs = {}
    for key, value in pairs:
        if key in clubs:
            raise AssertionError(f"Duplicate club ID: {key}")
        clubs[key] = value
    return clubs


def test_compute_running_average_uses_selected_years():
    rank_df = pd.DataFrame(
        {
            2019: {"club_a": 1, "club_b": 2},
            2020: {"club_a": np.nan, "club_b": 1},
            2021: {"club_a": 3, "club_b": np.nan},
        }
    )

    result = compute_running_average(rank_df, [2021, 2020])

    expected = pd.DataFrame(
        {
            2021: {"club_a": 3.0, "club_b": 4.0},
            2020: {"club_a": 2.5, "club_b": 2.5},
        }
    )
    pd.testing.assert_frame_equal(result, expected)


def test_compute_running_average_ranking_uses_selected_years():
    rank_df = pd.DataFrame(
        {
            2019: {"club_a": 1, "club_b": 2},
            2020: {"club_a": np.nan, "club_b": 1},
            2021: {"club_a": 3, "club_b": np.nan},
        }
    )

    result = compute_running_average_ranking(rank_df, [2020, 2021])

    expected = pd.DataFrame(
        {
            2020: {"club_a": 2, "club_b": 1},
            2021: {"club_a": 1, "club_b": 1},
        }
    )
    pd.testing.assert_frame_equal(result, expected)


def test_compute_average_points_by_season_rank_aggregates_points_and_event_std(tmp_path):
    data_dir = tmp_path / "data"
    result_file = data_dir / "league_1" / "2020" / "season.json"
    result_file.parent.mkdir(parents=True)
    result_file.write_text(
        '{"club_a": {"events": [1, 3], "season": 1}, ' '"club_b": {"events": [2, 4], "season": 2}}',
        encoding="utf-8",
    )
    manifest = {"competition": {"league_1": {"seasons": [{"year": 2020, "ranking_file": "league_1/2020/season.json"}]}}}

    result = compute_average_points_by_season_rank(data_dir, manifest)["league_1"]

    expected = pd.DataFrame(
        {
            "average_points": [2.0, 3.0],
            "std_event_results": [1.0, 1.0],
            "seasons": [1, 1],
        },
        index=pd.MultiIndex.from_tuples(
            [(2020, 1), (2020, 2)],
            names=["year", "season_rank"],
        ),
    )
    pd.testing.assert_frame_equal(result, expected)


def test_compute_average_points_by_season_rank_ignores_absent_events(tmp_path):
    data_dir = tmp_path / "data"
    result_file = data_dir / "youth" / "2026" / "season.json"
    result_file.parent.mkdir(parents=True)
    result_file.write_text(
        '{"club_a": {"events": [2, null, 4], "season": 1}}',
        encoding="utf-8",
    )
    manifest = {
        "competition": {
            "youth": {
                "seasons": [
                    {"year": 2026, "ranking_file": "youth/2026/season.json"}
                ]
            }
        }
    }

    result = compute_average_points_by_season_rank(data_dir, manifest)["youth"]

    assert result.loc[(2026, 1), "average_points"] == 3.0
    assert result.loc[(2026, 1), "std_event_results"] == 1.0


def test_compute_ranking_can_keep_youth_separate(tmp_path):
    data_dir = tmp_path / "data"
    clubs = {"club_a": {"short": "A", "color": "red"}}
    (data_dir).mkdir()
    (data_dir / "clubs.json").write_text(json.dumps(clubs), encoding="utf-8")
    manifest = {
        "clubs": "clubs.json",
        "competition": {
            league: {
                "seasons": [
                    {"year": 2026, "ranking_file": f"{league}/2026/season.json"}
                ]
            }
            for league in ("league_1", "league_2", "youth")
        },
    }
    for league, rank in (("league_1", 1), ("league_2", 1), ("youth", 3)):
        result_file = data_dir / league / "2026" / "season.json"
        result_file.parent.mkdir(parents=True)
        result_file.write_text(
            json.dumps({"club_a": {"events": [rank], "season": rank}}),
            encoding="utf-8",
        )

    combined = compute_ranking(data_dir, manifest)
    youth_only = compute_ranking(data_dir, manifest, league="youth")

    assert combined.loc["club_a", 2026] == 19
    assert youth_only.loc["club_a", 2026] == 3


def test_plot_worst_event_place_by_final_rank_uses_short_club_names_and_final_rank_order(tmp_path):
    data_dir = tmp_path / "data"
    clubs = {
        "club_a": {"short": "A", "color": "red"},
        "club_b": {"short": "B", "color": "blue"},
    }
    manifest = {
        "competition": {
            league: {
                "name": league,
                "seasons": [{"year": 2020, "ranking_file": f"{league}/2020/season.json"}],
            }
            for league in ("league_1", "league_2")
        }
    }
    for league in ("league_1", "league_2"):
        result_file = data_dir / league / "2020" / "season.json"
        result_file.parent.mkdir(parents=True, exist_ok=True)
        result_file.write_text(
            '{"club_b": {"events": [2, 4], "season": 2}, '
            '"club_a": {"events": [3, null], "season": 1}}',
            encoding="utf-8",
        )

    fig, axes = plot_worst_event_place_by_final_rank(data_dir, manifest, clubs, 2020)

    assert [tick.get_text() for tick in axes[0].get_xticklabels()] == ["A", "B"]
    assert list(axes[0].patches[0].get_height() for _ in [0]) == [3]
    assert list(axes[0].patches[1].get_height() for _ in [0]) == [4]
    assert axes[0].get_ylabel() == "Worst event place"
    fig.clear()
