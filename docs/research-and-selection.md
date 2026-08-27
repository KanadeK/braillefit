# Research and project selection

Research date: 2026-08-27

## Existing-project boundary

The local inventory under `D:\我的\GitHub` already covers developer tooling, physical layout and fabrication, media reconciliation, scheduling, education, route planning, tabletop games, and many specialized preflight tools. No local project accepts BRF braille files or evaluates their layout against braille devices. The new repository must be an independent nested repository and must not reuse the outer directory as a Git repository.

This is a scoped search, not proof that no similar project exists anywhere on GitHub.

## Candidates

| Candidate | Domain and real input | 60-second value | Main concern | Decision |
| --- | --- | --- | --- | --- |
| BrailleFit | Accessibility publishing; BRF + device profiles | See exactly which layouts clip a finished braille file and where | Must not imply linguistic or hardware certification | Selected |
| TumbleBatch | Lapidary; stones, hardness, size, and tumbler capacity | Produce compatible rock-tumbling batches | Sparse authoritative data and a narrow maintenance audience | Not selected |
| BioAgree | Bioacoustics; multiple Raven selection tables | Build consensus and adjudication queues | SongExplorer already measures congruence between human annotators | Not selected |
| LoomFit | Weaving; WIF draft + loom constraints | Flag shafts/treadles/tie-up incompatibilities | Existing design tools and WIF libraries cover much of the workflow | Not selected |

Earlier ideas were rejected after README review: FOLD flat-foldability auditing overlapped Crease Pattern Explorer and flat-folder; handbell assignment overlapped VibeBells; knitting stitch-count validation overlapped KnitScript; audio-description gap planning overlapped several authoring tools.

## Selection score

Scores are 1 (weak) to 5 (strong).

| Criterion | BrailleFit | TumbleBatch | BioAgree | LoomFit |
| --- | ---: | ---: | ---: | ---: |
| Clear user problem | 5 | 4 | 4 | 4 |
| Material difference from neighbors | 5 | 4 | 3 | 3 |
| Real processing, not a wrapper | 5 | 5 | 5 | 5 |
| Demonstrable in 60 seconds | 5 | 4 | 4 | 4 |
| Complete v0.1.0 scope | 5 | 4 | 4 | 3 |
| Simple install and legible result | 5 | 4 | 4 | 3 |
| Reasonable maintenance | 5 | 3 | 4 | 3 |
| **Total** | **35** | **28** | **28** | **25** |

## Evidence for the selected problem

The Library of Congress format description calls BRF a de facto, text-based format for finished braille pages and identifies the precise failure mode: layout anomalies arise when the target paper or device has a shorter line or page length than the file. It also documents Braille ASCII plus space, carriage return, line feed, and form feed as the relevant representation. This establishes a real, bounded problem without requiring BrailleFit to interpret the language encoded by the cells.

BRF is an unofficial format and real files are not uniform in letter case. BrailleBlaster's manual explicitly says some BRFs use uppercase ASCII while others use lowercase ASCII, and the public `brailletools/dataset` sample contains both. Because layout preflight counts cells rather than interpreting dot mappings, BrailleFit accepts printable ASCII in either case and rejects non-printable bytes other than the three layout controls.

- Library of Congress BRF description: https://www.loc.gov/preservation/digital/formats/fdd/fdd000551.shtml
- Liblouis manual, including explicit ASCII-braille display tables: https://liblouis.io/documentation/liblouis.html
- APH on the distinction between ASCII BRF and Unicode eBraille: https://www.aph.org/blog/setting-a-new-file-standard-with-ebraille/
- BrailleBlaster manual on upper/lowercase BRFs: https://docs.brailleblaster-ng.app/en/latest/#previewing-your-file-as-an-embossed-braille-document
- Public mixed-case BRF sample: https://github.com/brailletools/dataset/blob/main/brf/Sample%20Quiz.brf

## Closest repositories and material differences

The README or primary project page for each neighbor was read, not just a search snippet.

| Neighbor | What it does | Difference from BrailleFit |
| --- | --- | --- |
| [liblouis/liblouis](https://github.com/liblouis/liblouis) | Translates and back-translates braille through language and display tables | BrailleFit does no translation; it measures an already-finished BRF against multiple explicit line/page profiles |
| [aphtech/brailleblaster](https://github.com/aphtech/brailleblaster) | Full braille transcription and editing application | BrailleFit is a small, automation-friendly preflight CLI with deterministic JSON/HTML evidence, not an authoring environment |
| [OpenPrinting/braille-printer-app](https://github.com/OpenPrinting/braille-printer-app) | Exposes a braille embosser through CUPS/IPP and submits raw BRF jobs | BrailleFit never controls hardware or prints; it fails before submission and compares one file with several profiles |
| [braillerap/AccessBrailleRAP](https://github.com/braillerap/AccessBrailleRAP) | Translates text and drives the BrailleRAP embosser | BrailleFit accepts existing BRF bytes and is not tied to one embosser |
| [Bristol-Braille/canute-ui](https://github.com/Bristol-Braille/canute-ui) | User interface for the Canute multiline braille display | BrailleFit models any user-declared rectangular layout and emits a cross-profile matrix; it is not a device UI |
| [braillerap/BrailleRap](https://github.com/braillerap/BrailleRap) | Open hardware and firmware for a DIY braille embosser | BrailleFit is device-independent file analysis and contains no firmware, motion, or document generation |
| [liblouis/liblouisutdml](https://github.com/liblouis/liblouisutdml) | Converts XML, HTML, and text into formatted braille | BrailleFit starts after formatting and deliberately never creates or reflows BRF content |

The result is a distinct input/processing/output loop: finished BRF bytes + explicit device layouts -> structural parsing and per-profile overflow analysis -> terminal matrix plus machine-readable JSON and accessible HTML. The project does not claim that the braille translation is correct, that a profile describes every hardware constraint, or that a passing report is professional certification.
