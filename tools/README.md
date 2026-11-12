# Maintainer tools

Students don't need anything in this folder.

- `make_invoice.py` creates `sample-data/invoice.pdf`. Needs `pip install reportlab`.
- `make_sample_media.py` creates the audio, image, and video samples using your own
  Azure Speech and image model deployments, so every sample file is original to this
  project. Needs a filled-in `.env` file and `ffmpeg` on your PATH.

Run both from the repo root, review the output, and commit the files in `sample-data/`.
