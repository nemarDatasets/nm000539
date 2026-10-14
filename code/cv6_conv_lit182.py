"""convert_20261014 slice 6: src-literature-182 (Zenodo 18487389, 'Dataset for "Eye Movements Reveal Memory-Related Theta Activity
in the Human Brain"', CC-BY-4.0) -> iEEG-BIDS.
Release: 'Data and Analysis Codes.zip' with data_preprocessed_subj{1..5}.mat: data.taskBlock(k).LFP_portion(m) with
rawSignal int16 [4 x n] at samplingRate 250 Hz (channels unlabelled; integer range -512..511), markIdsInLFPdata [a b] (the
task segment inside the portion), per-LFP-sample behavioural/eye variables for samples a..b (virtual position, movement,
task phase, trial, target, pupil x/y, ...), per-channel badSignalBetweenMarks masks and 76 named condition masks.
Here: one run per LFP portion (run order = block, portion; both kept in scans.tsv), BrainVision INT_16 copy of rawSignal
(resolution 1, units not stated -> n/a), the per-sample variables and masks as a physio TSV (recording-behav, StartTime =
(a-1)/250 s), events at task-phase changes. Original MAT files copied to sourcedata (text-header date day -> 01).
Usage: python cv6_conv_lit182.py src-literature-182"""
import glob, gzip, json, os, re, sys, urllib.request
import numpy as np
import scipy.io as sio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cv6_common import *  # noqa

CID = sys.argv[1] if len(sys.argv) > 1 else "src-literature-182"
X = glob.glob(os.path.join(src_dir(CID), "_x", "*.zip.d"))[0]; OUT = fresh_out(CID); REP = rep_dir(CID)
REC = "18487389"; URL = f"https://zenodo.org/records/{REC}"; DOI = f"10.5281/zenodo.{REC}"
CONV = "harness/cv6_conv_lit182.py (ieeg-nemar-20261005 campaign, convert_20261014 slice 6)"
try:
    zr = json.load(urllib.request.urlopen(f"https://zenodo.org/api/records/{REC}", timeout=60))
except Exception as e:
    zr = {"error": repr(e)}
md = zr.get("metadata", {})
lic_id = (md.get("license") or {}).get("id", "")
assert lic_id.lower() in ("cc-by-4.0", ""), lic_id
LIC = "CC-BY-4.0"
authors = [c.get("name") for c in md.get("creators", [])] or ["n/a"]
title = md.get("title", 'Dataset for "Eye Movements Reveal Memory-Related Theta Activity in the Human Brain"')
wjson(os.path.join(OUT, "sourcedata", f"zenodo_{REC}.json"), zr)

PHYS = [("xPositionPerLFPtimepoint", "x_position"), ("yPositionPerLFPtimepoint", "y_position"), ("pupilXperLFPtimepoint", "pupil_x"), ("pupilYperLFPtimepoint", "pupil_y"),
        ("movDirPerLFPtimepoint", "movement_direction"), ("movSpeedPerLFPtimepoint", "movement_speed"), ("taskPhasePerLFPtimepoint", "task_phase"),
        ("trialNrPerLFPtimepoint", "trial_number"), ("currentTargetLocNrPerLFPtimepoint", "current_target_location"), ("spacebarKeypressPerLFPtimepoint", "spacebar_keypress"),
        ("tSinceLastTargetSearchStart", "time_since_target_search_start"), ("detourDuringTargetSearchTrial_percent", "detour_percent"),
        ("nextWallSignNr", "next_wall_sign"), ("distanceToNextWallSign", "distance_to_next_wall_sign")]
pub = {"cand_id": CID, "converter": CONV, "license_written": LIC, "zenodo_license": lic_id, "subjects": []}
part = []
for f in sorted(glob.glob(os.path.join(X, "data_preprocessed_subj*.mat"))):
    sn = int(re.search(r"subj(\d+)", f).group(1)); sub = f"{sn:02d}"
    m = sio.loadmat(f, simplify_cells=True)
    tb = m["data"]["taskBlock"]; tb = tb if isinstance(tb, list) else [tb]
    run = 0; scans = []; srec = {"sub": sub, "runs": []}
    Dd = os.path.join(OUT, f"sub-{sub}", "ieeg")
    for bi, b in enumerate(tb):
        lp = b["LFP_portion"]; lp = lp if isinstance(lp, list) else [lp]
        for pi, q in enumerate(lp):
            run += 1
            fs = float(q["samplingRate"]); sig = np.asarray(q["rawSignal"]); assert sig.dtype == np.int16 and sig.shape[0] == 4
            a, bb = [int(v) for v in np.atleast_1d(q["markIdsInLFPdata"])]
            nseg = bb - a + 1
            ent = f"sub-{sub}_task-vrspatialmemory_run-{run:02d}"
            names = [f"ch{c + 1}" for c in range(4)]
            write_bv(os.path.join(Dd, f"{ent}_ieeg"), sig.T, fs, names, ["n/a"] * 4, "INT_16", [1.0] * 4, f"{CONV}; int16 copy of rawSignal (block {bi + 1}, portion {pi + 1})")
            write_channels(os.path.join(Dd, f"{ent}_channels.tsv"), names, ["SEEG"] * 4, ["n/a"] * 4, fs,
                           extra=[{"description": "intracranial channel as released (unlabelled; the release calls the signal LFP; units and electrode type not stated)"} for _ in names])
            cols = {}
            for k, nm in PHYS:
                v = np.asarray(q.get(k, []), dtype=float).ravel()
                cols[nm] = v if v.size == nseg else np.full(nseg, np.nan)
            chs = q["ch"]; chs = chs if isinstance(chs, list) else [chs]
            for c, ch in enumerate(chs):
                v = np.asarray(ch.get("badSignalBetweenMarks_logicalIds", []), dtype=float).ravel()
                cols[f"bad_signal_ch{c + 1}"] = v if v.size == nseg else np.full(nseg, np.nan)
            conds = q.get("condition", []); conds = conds if isinstance(conds, list) else [conds]
            cond_names = []; cond_ev = []
            for cd in conds:
                nm = str(cd["name"]); cond_names.append(nm)
                v = np.asarray(cd["logicalIds"]).ravel().astype(np.int8)
                if v.size != nseg:
                    continue
                dv = np.diff(np.concatenate([[0], v, [0]]))
                st = np.where(dv == 1)[0]; en = np.where(dv == -1)[0]
                for s_, e_ in zip(st, en):
                    cond_ev.append([round((a - 1 + s_) / fs, 6), round((e_ - s_) / fs, 6), int(a - 1 + s_), nm, "n/a"])
            keys = list(cols.keys())
            import pandas as pd
            pd.DataFrame({k: cols[k] for k in keys}).to_csv(os.path.join(Dd, f"{ent}_recording-behav_physio.tsv.gz"), sep="\t", header=False, index=False,
                                                             na_rep="n/a", float_format="%.6g", compression={"method": "gzip", "mtime": 0})
            wjson(os.path.join(Dd, f"{ent}_recording-behav_physio.json"), {"SamplingFrequency": fs, "StartTime": round((a - 1) / fs, 6), "Columns": keys,
                  **{k: {"Description": f"release variable for each LFP sample between the task marks ({k})"} for k in keys}})
            # events at task-phase changes
            ph = cols["task_phase"]; tn = cols["trial_number"]
            ev = []
            prev = None
            for i in range(nseg):
                if np.isnan(ph[i]):
                    continue
                if ph[i] != prev:
                    ev.append([round((a - 1 + i) / fs, 6), "n/a", a - 1 + i, f"task_phase_{int(ph[i])}", int(tn[i]) if not np.isnan(tn[i]) else "n/a"])
                    prev = ph[i]
            # durations = until next change / segment end
            for j in range(len(ev)):
                end = ev[j + 1][0] if j + 1 < len(ev) else round((bb) / fs, 6)
                ev[j][1] = round(end - ev[j][0], 6)
            ev = sorted(ev + cond_ev, key=lambda r: (r[0], r[3]))
            wtsv(os.path.join(Dd, f"{ent}_events.tsv"), ["onset", "duration", "sample", "trial_type", "trial_number"], ev)
            wjson(os.path.join(Dd, f"{ent}_ieeg.json"), ieeg_sidecar(
                "vrspatialmemory", fs, sig.shape[1] / fs, ["SEEG"] * 4, "n/a", "n/a (not stated in the release)", manufacturer="n/a",
                TaskDescription="Virtual-reality spatial navigation/memory task with eye tracking (release variables: target search, wall signs, task phases 1-3); see the associated article.",
                Instructions="n/a", InstitutionName="n/a", SoftwareFilters="n/a", HardwareFilters="n/a",
                ElectricalStimulation=False, RecordingType="continuous", iEEGPlacementScheme="n/a (channels unlabelled in the release)"))
            scans.append([f"ieeg/{ent}_ieeg.vhdr", bi + 1, pi + 1])
            srec["runs"].append({"run": run, "block": bi + 1, "portion": pi + 1, "n": sig.shape[1], "marks": [a, bb], "n_cond": len(cond_names), "n_events": len(ev)})
            print(ent, sig.shape, "marks", a, bb, "cond", len(cond_names), "ev", len(ev), flush=True)
    wtsv(os.path.join(OUT, f"sub-{sub}", f"sub-{sub}_scans.tsv"), ["filename", "task_block", "lfp_portion"], scans)
    wjson(os.path.join(OUT, f"sub-{sub}", f"sub-{sub}_scans.json"), {"task_block": {"Description": "index k of data.taskBlock(k) in the release"}, "lfp_portion": {"Description": "index m of taskBlock(k).LFP_portion(m)"}})
    # sourcedata original with MAT header date day -> 01
    b0 = open(f, "rb").read(); nb, _ = scrub_mat_header(b0)
    dst = os.path.join(OUT, "sourcedata", os.path.basename(f)); os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, "wb").write(nb)
    srec["hours"] = sum(r["n"] for r in srec["runs"]) / 250 / 3600
    pub["subjects"].append(srec); part.append([f"sub-{sub}", "n/a", "n/a"])
add_electrodes_na(OUT, "No electrode coordinates or labels are released. x, y, z = n/a.", types=("SEEG",))
wtsv(os.path.join(OUT, "participants.tsv"), ["participant_id", "age", "sex"], part)
wjson(os.path.join(OUT, "participants.json"), {"age": {"Description": "not in the release"}, "sex": {"Description": "not in the release"}})
wjson(os.path.join(OUT, "task-vrspatialmemory_events.json"), {"trial_type": {"Description": "task_phase_<n>: segment where the release's taskPhase variable equals n (1-3; meaning defined in the article, not in the release); any other value: a contiguous segment where the release condition mask of that name is 1"},
      "trial_number": {"Description": "release trialNr at the segment start"}})
hours = sum(s["hours"] for s in pub["subjects"])
wjson(os.path.join(OUT, "dataset_description.json"), dataset_description(
    title, authors, LIC, URL, [f"https://doi.org/{DOI}"], f"Cite the Zenodo record doi:{DOI} ({', '.join(authors)}) and the associated article.",
    [{"Name": "cv6_conv_lit182.py", "Description": "rawSignal int16 per LFP portion -> BrainVision INT_16; behavioural/eye/mask variables -> physio TSV; events at task-phase changes. Code in code/."}],
    doi=DOI, keywords=["iEEG", "eye movements", "theta", "spatial memory", "virtual reality"]))
open(os.path.join(OUT, "README"), "w").write(f"""# {title} (Zenodo {REC})

Intracranial recordings from {len(part)} participants during a virtual-reality spatial memory task with eye tracking,
released on Zenodo by {', '.join(authors)} (doi:{DOI}, CC BY 4.0). The record's README only says that the MATLAB files
and code reproduce the figures; this README describes what the files contain.

## Content ({hours:.2f} h)
- Per participant, the release's task blocks are split into "LFP portions"; each portion is one run here (`run-NN`;
  block and portion indices in `sub-XX_scans.tsv`). 4 channels, 250 Hz, stored as the release's int16 values
  (`rawSignal`; range -512..511). The release gives no channel labels, units, electrode type or locations: channels are
  `ch1`-`ch4`, typed SEEG as intracranial channels, units `n/a`.
- `*_recording-behav_physio.tsv.gz`: for every LFP sample between the task marks (`StartTime` gives the offset in the
  run), the release's per-sample variables (virtual x/y position, movement direction/speed, task phase, trial, target,
  space-bar, pupil x/y, wall-sign distances) and the per-channel `badSignalBetweenMarks` masks.
- events.tsv: starts of task-phase segments (`task_phase_<n>`) with trial number, plus every contiguous segment of each of
  the release's 76 named condition masks (`trial_type` = condition name, e.g. `isMovement`, with its duration).
- `sourcedata/`: the release MAT files (content unchanged; MAT text-header save date set to day 01) and the Zenodo record
  metadata. The release's MATLAB plotting/analysis code stays on Zenodo.

## Provenance
Converted by the ieeg-nemar-20261005 campaign (convert_20261014, slice 6) with `code/cv6_conv_lit182.py`.
""")
copy_code(CID, ["cv6_conv_lit182.py", "cv6_common.py"])
bidsignore(OUT, ["sourcedata/", "code/"])
import mne
vh = sorted(glob.glob(os.path.join(OUT, "sub-01", "ieeg", "*run-01_ieeg.vhdr")))[0]
raw = mne.io.read_raw_brainvision(vh, preload=True, verbose="error")
m = sio.loadmat(sorted(glob.glob(os.path.join(X, "data_preprocessed_subj*.mat")))[0], simplify_cells=True)
tb = m["data"]["taskBlock"]; tb = tb if isinstance(tb, list) else [tb]; lp = tb[0]["LFP_portion"]; lp = lp if isinstance(lp, list) else [lp]
ref = np.asarray(lp[0]["rawSignal"], dtype=float)
x = raw.get_data()
sc = np.median(np.abs(x[ref != 0] / ref[ref != 0])) if np.any(ref != 0) else 1.0
d = float(np.max(np.abs(x / sc - ref)))
pub["roundtrip"] = {"scale": float(sc), "max_abs_diff_counts": d, "shape_ok": x.shape == ref.shape}
ok = d < 1e-6 and x.shape == ref.shape
pub["hours"] = hours; pub["n_subjects"] = len(part)
report(CID, pub)
print(json.dumps(pub["roundtrip"]))
print("CONVERT_OK" if ok else "CONVERT_ROUNDTRIP_FAIL")
sys.exit(0 if ok else 5)
