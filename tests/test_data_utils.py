import json

from src.data_utils import create_seasons_from_file


def test_create_seasons_from_file_supports_youth_competition(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "clubs.json").write_text(
        json.dumps({"club_a": {"short": "A"}}),
        encoding="utf-8",
    )
    (data_dir / "manifest.json").write_text(
        json.dumps(
            {
                "competition": {
                    "youth": {
                        "seasons": [
                            {"year": 2027, "events": 4, "ranking_file": "unused.json"}
                        ]
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    config_path = tmp_path / "season-config.json"
    config_path.write_text(
        json.dumps({"year": 2027, "youth": ["club_a"]}),
        encoding="utf-8",
    )

    paths = create_seasons_from_file(config_path, data_dir=data_dir)

    assert paths == [data_dir / "youth" / "2027" / "season.json"]
    season = json.loads(paths[0].read_text(encoding="utf-8"))
    assert len(season["club_a"]["events"]) == 4
