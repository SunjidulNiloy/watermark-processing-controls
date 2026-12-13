import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aiwstudy.q1.config import Q1Config
from aiwstudy.q1.data import caption_group, split_of_group
from aiwstudy.q1.scoring import work_list


def test_caption_group_normalises():
    assert caption_group("A  Cat   Sits") == caption_group("a cat sits")
    assert caption_group("a cat") != caption_group("a dog")


def test_split_is_deterministic_and_complete():
    cfg = Q1Config()
    splits = {split_of_group(caption_group(f"caption {i}"), cfg.seed)
              for i in range(500)}
    assert splits == {"fit", "tune", "calibrate", "test"}
    g = caption_group("same caption")
    assert split_of_group(g, cfg.seed) == split_of_group(g, cfg.seed)


def test_work_list_arms_and_resume():
    cfg = Q1Config()
    manifest = [
        {"source_id": "r1", "label": 0},
        {"source_id": "a1", "label": 1},
    ]
    work = work_list(manifest, cfg, done=set())
    # real: 1 arm x 4 views; AI: 2 arms x 4 views
    assert len(work) == 4 + 8
    done = {("r1", "real", "identity")}
    assert len(work_list(manifest, cfg, done)) == 11


def test_config_json_roundtrip(tmp_path=None):
    import json, tempfile, os
    cfg = Q1Config()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "cfg.json")
        with open(p, "w") as fh:
            json.dump({"n_real": 10, "seed": 7}, fh)
        loaded = Q1Config.from_json(p)
    assert loaded.n_real == 10 and loaded.seed == 7
    assert loaded.payload == cfg.payload
