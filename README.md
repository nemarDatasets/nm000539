# Dataset for "Eye Movements Reveal Memory-Related Theta Activity in the Human Brain"

The original source files (sourcedata/) are not part of this NEMAR copy: they were removed on 2026-12-25. Statements below about sourcedata/ describe earlier versions.

## What this dataset is

BIDS (raw) iEEG dataset: Dataset for "Eye Movements Reveal Memory-Related Theta Activity in the Human Brain". This deposit contains exactly 5 participants and 156 BrainVision iEEG recordings. Each recording has 4 SEEG/iEEG channels sampled at 250 Hz and one accompanying behavioral/eye-tracking `_recording-behav_physio.tsv.gz` file; there are 156 of those files, for 312 BIDS recording/physio timeseries files total. Task: vrspatialmemory. Source record: https://zenodo.org/records/18487389.
Mobile intracranial recordings from 5 participants with an implanted RNS System (NeuroPace) while they walked freely through a
real room (about 5.9 x 5.2 m) during a spatial navigation and memory task, with OptiTrack motion capture of head position and
Pupil Core mobile eye tracking. Released on Zenodo by Zubair, Humza (doi:10.5281/zenodo.18487389, CC BY 4.0) for Zubair HN, Stangl M, Topalovic U, Inman C, Seeber M, Hiller S, Rao VR, Halpern CH, Eliashiv D, Fried I, Suthana N (2026). Eye movements reflect memory-related theta activity in the human brain. PLoS Biol 24(3): e3003695. doi:10.1371/journal.pbio.3003695.
The record's README only says that the MATLAB files and code reproduce the figures; this README describes what the files contain.

**Correction (1.0.1, 2026-10-16):** version 1.0.0 described this as a virtual-reality task. It is real-world ambulatory navigation
(the article: participants "freely walked around the room"; task control by a Unity application, no VR display). The task label
`vrspatialmemory` in the file names is kept unchanged so that file paths stay stable; read it as "spatial memory".

## Task (article)
Twenty wall-mounted colour-number signs and three (participant 1: four) invisible circular targets (0.7 m). Trials alternate between
visually-cued navigation (walk to a named sign) and memory-cued navigation (walk to a learned hidden target; a tone marks arrival).
2-4 blocks of about 15 min per participant. Head position: OptiTrack (22 infrared wall cameras, 120 Hz, MOTIVE 2.2.0). Gaze: Pupil Core
headset (about 200 Hz, Pupil Capture/Player 1.11); saccades/fixations classified with Cluster Fix (release masks `eyeMovSaccades`,
`eyeMovFixations`). iEEG: RNS System, two MTL depth leads with 4 contacts each, up to four bipolar channels at 250 Hz, streamed by
near-field telemetry from a backpack-mounted Wand.

## Participants (article S2 Table)
| sub | age | sex | MTL channels used by the authors (release code) | S2 Table localisation, lead 1 / lead 2 (contact pairs) |
|---|---|---|---|---|
| sub-01 | 49 | F | ch1, ch2, ch3 | Sub/Sub, HPP/PWM / HPP/PRC |
| sub-02 | 52 | F | ch1-ch4 | Sub/Sub, HPP/PRC / HPP/HPP, HPP/HPP |
| sub-03 | 34 | M | ch1, ch3 | ERC/PRC / Sub/PRC |
| sub-04 | 33 | M | ch1-ch4 | HPP/Sub, Sub/Sub / HPP/Sub, Sub/Sub |
| sub-05 | 31 | M | ch1, ch3, ch4 | HPP/HPP, HPP/Sub / Sub/PWM |

Article participant k is release `data_preprocessed_subj<k>.mat` = `sub-0k`: the release's trial counts per subject (36, 125, 156, 147,
151) equal the article's S1 Table. The S2 Table lists MTL channels per lead but not which release channel (ch1-ch4) is which lead
(for sub-05 the authors' MTL channels are ch1, ch3, ch4, so the lead order cannot be assumed); localisations are therefore given
here and not in channels.tsv. HPP hippocampus, Sub subiculum, ERC entorhinal, PRC perirhinal cortex, PWM parahippocampal white matter.

## Content (9.13 h)
- Per participant, the release's task blocks are split into "LFP portions"; each portion is one run here (`run-NN`;
  block and portion indices in `sub-XX_scans.tsv`). 4 channels, 250 Hz, stored as the release's int16 values
  (`rawSignal`; range -512..511, the RNS 10-bit ADC values). The release gives no channel labels, units or coordinates: channels are
  `ch1`-`ch4` (bipolar RNS depth-lead channels, typed SEEG), units `n/a`; which channels are MTL sites is in channels.tsv.
- `*_recording-behav_physio.tsv.gz`: for every LFP sample between the task marks (`StartTime` gives the offset in the
  run), the release's per-sample variables (room x/y head position in metres from motion capture, movement direction/speed, task
  phase, trial, target, space-bar, gaze x/y from the eye tracker, wall-sign distances) and the per-channel `badSignalBetweenMarks` masks.
- events.tsv: starts of task-phase segments (`task_phase_<n>`) with trial number, plus every contiguous segment of each of
  the release's 76 named condition masks (`trial_type` = condition name, e.g. `isMovement`, with its duration).
- `sourcedata/`: the Zenodo record metadata only. The upstream MAT files and MATLAB plotting/analysis code stay on Zenodo.

## Provenance
Converted using `code/cv6_conv_lit182.py`.

## Reading channels with units n/a in MNE-Python (added 17 Oct 2026)

Channels whose unit is `n/a` (in channels.tsv and in the BrainVision headers) hold the source values unchanged; their physical unit is not stated by the source (see above). `mne_bids.read_raw_bids` / `mne.io.read_raw_brainvision` read them with scale 1, so MNE reports the stored numbers as volts (a value of 20 appears as 20 V, i.e. 2e7 µV). Treat these numbers as source units, not volts. The values are RNS 10-bit ADC values (-512..511), not µV; measured robust SD 15-49 counts.

## Ethics

From the article (Methods, Participants): Zubair HN, Stangl M, Topalovic U, Inman C, Seeber M, Hiller S, Rao VR, Halpern CH, Eliashiv D, Fried I, Suthana N (2026). Eye movements reflect memory-related theta activity in the human brain. PLoS Biol 24(3): e3003695, doi:10.1371/journal.pbio.3003695 (PMC13004526):

> All participants volunteered for the study and provided written informed consent in accordance with a protocol approved by the UCLA Medical Institutional Review Board (IRB #17-001452), and this study was conducted in accordance with the ethical principles for medical research involving human subjects as outlined in the Declaration of Helsinki.

`EthicsApprovals` in dataset_description.json gives the board and protocol number as printed there.


## Citation and contact

Zubair, Humza et al. (2026). "Dataset for \"Eye Movements Reveal Memory-Related Theta Activity in the Human Brain\"". Zenodo, https://doi.org/10.5281/zenodo.18487389 (CC-BY-4.0); article: Zubair et al. (2026), PLOS Biology, https://doi.org/10.1371/journal.pbio.3003695. This deposit is a signal-identical BIDS conversion of that release.

## Conversion

- Converted from the upstream Zenodo record 18487389 MATLAB structs `data_preprocessed_subj1..5.mat` using `code/cv6_conv_lit182.py`: the source MATLAB files are hosted on Zenodo and are not duplicated in `sourcedata/`, which contains `zenodo_18487389.json`. The conversion produced 156 BrainVision iEEG runs (4 SEEG channels, 250 Hz, int16 ADC counts unchanged) paired with 156 `_recording-behav_physio.tsv.gz` behavioral/eye-tracking tables and `_events.tsv` task-phase/condition tables.

## Licence and ethics status (2026-12-02)

- Licence recorded for this deposit: CC-BY-4.0, matching Zenodo record 10.5281/zenodo.18487389 (CC-BY-4.0).
- Ethics approvals recorded in dataset_description.json: UCLA Medical Institutional Review Board (IRB #17-001452); written informed consent; Declaration of Helsinki (Zubair et al., 2026, PLOS Biology, doi:10.1371/journal.pbio.3003695).

## At a glance

- 5 participant(s); 156 BrainVision iEEG recording(s) (4 channels, 250 Hz) and 156 physio tables; task(s): vrspatialmemory (conversion is signal-identical; details in Conversion above).

## Source files not included in this release

The original upstream MATLAB source files are not part of this release; only the converted BIDS data and source-record metadata are included. The exact upstream source is cited in `SourceDatasets` and above.

## Directory layout

The repository contains `dataset_description.json`, `participants.tsv`, `participants.json`, `task-vrspatialmemory_events.json`, `LICENSE`, `CHANGES`, and the five participant directories `sub-01/` through `sub-05/`. The `code/` directory contains `PATHS.md`, `README.md`, `b3w3_common.py`, `conversion_report.json`, `cv6_common.py`, `cv6_conv_lit182.py`, and `o5c_B_common.py`. The `sourcedata/` directory contains `zenodo_18487389.json`. The `derivatives/neuralreport/` directory contains `README.md`, `dataset_description.json`, `report.html`, and `summary.json`. Each participant directory contains an `ieeg/` directory with BrainVision recordings, channel metadata, behavioral/eye-tracking physio tables, events, and scans metadata.

## Exact source version

Converted from Zenodo record 18487389, version 1 (DOI 10.5281/zenodo.18487389, https://zenodo.org/records/18487389). The all-versions (concept) DOI 10.5281/zenodo.17861159 is listed here only as a pointer to the other releases; the data in this deposit come from version 1.
