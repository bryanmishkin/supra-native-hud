#!/usr/bin/env python3
"""Compare a HUD-only coding run with the matching stock both-display controls.

The coding change and native proof belong to the separate enclosing run receipt.
This audit verifies saved pixels, source identity and actual normal B006 requests.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

DISPLAYS = ("hud", "cluster")
KEYS = ("wide-016", "wide-018")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rgb(path):
    return Image.open(path).convert("RGB")


def difference(left, right):
    assert left.size == right.size
    return np.any(np.asarray(left) != np.asarray(right), axis=2)


def verify_phase(folder, result, phase, source, baseline):
    key = phase["sources"][0]
    assert phase["sources"] == [key]
    assert phase["stable_observations"] >= 3
    assert phase["observed_seconds"] >= 2
    verified = {}
    for display in DISPLAYS:
        capture = phase["captures"][display]
        path = folder / capture["file"]
        assert sha(path.read_bytes()) == capture["png_sha256"]
        actual = rgb(path)
        assert sha(actual.tobytes()) == capture["rgb_sha256"]
        assert list(actual.size) == capture["size"]
        mask = difference(actual, baseline[display])
        count = int(mask.sum())
        assert count == phase["differences_from_factory"][display]["pixels"]
        rectangles = phase["complete_source_matches"][display][key]
        for rectangle in rectangles:
            image = actual.crop(rectangle)
            assert image.size == source.size
            assert image.tobytes() == source.tobytes()
            left, top, right, bottom = rectangle
            mask[top:bottom, left:right] = False
        outside = int(mask.sum())
        assert outside == phase["pixels_changed_outside_complete_sources"][display]
        verified[display] = {
            "complete_source_rectangles": rectangles,
            "full_baseline_difference_pixels": count,
            "outside_source_difference_pixels": outside,
            "capture_sha256": capture["png_sha256"],
        }
    return verified


def phase_requests(folder, result, case_name, phase_index):
    rows = [row for row in result["transactions"]
            if row["case"] == case_name and row["phase"] == phase_index]
    requests = []
    for row in rows:
        data = (folder / f"request-{row['sequence']:04d}.bin").read_bytes()
        fields = struct.unpack(">HHIHHBBBB", data[:16])
        assert fields[0] == 0xb006 and fields[1] == row["method"]
        assert fields[2] == len(data) - 8
        assert sha(data[16:]) == row["body_sha256"]
        response = (folder / f"response-{row['sequence']:04d}.bin").read_bytes()
        assert response[:4] == data[:4] and response[8:14] == data[8:14]
        assert response[14:16] == b"\x80\0"
        requests.append((row["method"], data[16:]))
    return requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--stock-run", type=Path, required=True)
    parser.add_argument("--frames", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("Refusing existing output")
    variant_bytes = (args.run / "result.json").read_bytes()
    stock_bytes = (args.stock_run / "result.json").read_bytes()
    variant = json.loads(variant_bytes)
    stock = json.loads(stock_bytes)
    assert variant["execution_pass"] and stock["execution_pass"]
    assert variant["hud_only_demonstrated"] is True
    assert len(variant["cases"]) == len(stock["cases"]) == 1
    case = variant["cases"][0]
    stock_case = stock["cases"][0]
    assert case["name"] == "factory-coding-variant-hud-only"
    assert stock_case["name"] == "continuous-width-230-231-230"
    assert len(case["phases"]) == 2 and len(stock_case["phases"]) == 3
    assert case["goal_met"] is True
    identity_fields = ("profile_sha256", "client_source_sha256",
                       "source_generation_receipt_sha256", "codec_sources_sha256",
                       "factory_reference_png_sha256")
    assert all(variant[key] == stock[key] for key in identity_fields)
    baseline = {d: rgb(args.run / ("baseline-" + d + ".png")) for d in DISPLAYS}
    stock_baseline = {d: rgb(args.stock_run / ("baseline-" + d + ".png")) for d in DISPLAYS}
    assert all(int(difference(baseline[d], stock_baseline[d]).sum()) == 0 for d in DISPLAYS)
    phases = []
    roads = []
    request_summaries = []
    for index, key in enumerate(KEYS):
        phase = case["phases"][index]
        control = stock_case["phases"][index * 2]
        assert phase["sources"] == control["sources"] == [key]
        assert phase["goal"] == "hud_only" and phase["goal_met"] is True
        assert phase["classification"] == "hud_only"
        assert control["classification"] == "both"
        identity = variant["source_frames"][key]
        assert identity == stock["source_frames"][key]
        raw = (args.frames / (key + ".bgra")).read_bytes()
        encoded = (args.frames / (key + ".rle")).read_bytes()
        assert sha(raw) == identity["raw_sha256"]
        assert sha(encoded) == identity["rle_sha256"]
        assert (int(identity["row"]["width"]), int(identity["row"]["height"])) == (230, 36)
        source = Image.frombytes("RGBA", (230, 36), raw, "raw", "BGRA").convert("RGB")
        assert sha(source.tobytes()) == identity["rgb_sha256"]
        actual = verify_phase(args.run, variant, phase, source, baseline)
        previous = verify_phase(args.stock_run, stock, control, source, stock_baseline)
        assert all(previous[d]["complete_source_rectangles"] for d in DISPLAYS)
        assert actual["hud"]["complete_source_rectangles"]
        assert actual["hud"]["outside_source_difference_pixels"] == 0
        assert actual["cluster"]["full_baseline_difference_pixels"] == 0
        assert not actual["cluster"]["complete_source_rectangles"]
        requests = phase_requests(args.run, variant, case["name"], index)
        stock_requests = phase_requests(args.stock_run, stock, stock_case["name"], index * 2)
        if index == 0:
            assert requests == stock_requests
        else:
            assert [method for method, body in requests] == [2, 3, 2, 14, 8, 2]
        selection = [body for method, body in requests if method == 14]
        stock_selection = [body for method, body in stock_requests if method == 14]
        assert len(selection) == len(stock_selection) == 1
        assert len(selection[0]) == len(stock_selection[0]) == 38
        normalized = lambda body: body[:32] + b"\0\0\0\0" + body[36:]
        assert normalized(selection[0]) == normalized(stock_selection[0])
        roads.append(selection[0])
        request_summaries.append({"phase": index, "methods": [m for m, b in requests],
                                  "selection_body_sha256": sha(selection[0])})
        phases.append({"phase": index, "source_key": key, "source_raw_sha256": sha(raw),
                       "classification": phase["classification"],
                       "stable_observations": phase["stable_observations"],
                       "observed_seconds": phase["observed_seconds"],
                       "variant_displays": actual, "stock_control_displays": previous})
    assert normalized(roads[0]) == normalized(roads[1])
    assert [struct.unpack_from(">I", body, 32)[0] for body in roads] == [0x01000009, 0x01000008]
    assert len({row["source_raw_sha256"] for row in phases}) == 2
    cleanup = {}
    for display in DISPLAYS:
        cleared = rgb(args.run / ("final-cleared-" + display + ".png"))
        cleanup[display] = int(difference(cleared, baseline[display]).sum())
        assert cleanup[display] == 0 and variant["whole_display_restored"][display]
    assert variant["final_cleanup"]["resources_absent"]
    assert not variant["cleanup_errors"] and not variant["final_cleanup"]["errors"]
    proof = {
        "saved_pixel_and_request_comparison_pass": True,
        "variant_result_sha256": sha(variant_bytes),
        "stock_result_sha256": sha(stock_bytes),
        "unchanged_source_client_profile_codecs_and_references": True,
        "whole_factory_baselines_identical_between_runs": True,
        "first_phase_request_bodies_identical_to_stock_control": True,
        "all_non_resource_RoadInfo_fields_identical_to_stock_controls": True,
        "no_graph_withdrawal_between_variant_phases": True,
        "phases": phases,
        "phase_request_methods": request_summaries,
        "full_display_cleanup_difference_pixels": cleanup,
        "owned_resources_absent_after_cleanup": True,
        "original_results_preserved": True,
        "scope": "Saved pixels and normal B006 requests establish two exact 230x36 source images on the HUD with the complete cluster unchanged. The same images previously appeared on both displays under stock prepared inputs. Attribution to isolated synthetic factory coding depends on the separately recorded native proof, bounded prepared-image change, input hashes and enclosing run health. This is not an application display selector, tach-specific factory setting, vehicle result, or deployable product feature.",
    }
    args.output.write_text(json.dumps(proof, indent=2) + "\n")
    print(json.dumps({key: value for key, value in proof.items()
                      if key not in ("phases", "phase_request_methods")}))


if __name__ == "__main__":
    main()
