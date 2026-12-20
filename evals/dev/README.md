# Dev set

Reference summaries approved by the user: `data/videos/breakfast.json`, `rice.json`, `pasta.json`.
`rice/source.txt` and `pasta/source.txt` hold the transcript lines with numbers plus verified on-screen notes, used by `check_fidelity.py` on the references. In eval runs the source is the fresh `work/<id>/transcript.txt`.

Regression run (after any change to the skill):
```
/new-video FcrAweFVE-I rice eval
/new-video SWXttLdjHrQ pasta eval
/new-video BhVxmfr_lrs breakfast eval
```
Targets: coverage >= 90% of reference items, colour agreement 100%, fidelity 0 open failures, every screen value confirmed.
Run each video at least twice: if results differ between runs, report the variance, not one run.
