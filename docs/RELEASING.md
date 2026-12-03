# Building and verifying version 0.1.0

The software repository is [invarianti/theta-certificate-lab](https://github.com/invarianti/theta-certificate-lab).
The source manifest records the size and SHA-256 of every other tracked file.
The dated records under `reports/` describe the original preparation.

Use the build environment and fixed ZIP timestamp in the CI workflow to reproduce
the wheel. In a fresh virtual environment outside the checkout, install the
resulting wheel with `python -m pip install --no-index --no-deps /path/to/file.whl`.
Run the installed commands from that directory:

```sh
theta-cert about
theta-cert reference --cells 8192 --output reference.json
theta-cert verify reference.json --output replay.json
```

Compare the complete replay JSON with `reports/demo/source_replay.json`.
Release acceptance requires the GitHub Actions runs on the exact candidate,
comparison of its remote tree and downloaded assets, and the approved
repository visibility. Version 0.1.0 is released in the private repository. Record the actual publication date in the citation when releasing.
Attach the source archive, wheel, successor verification receipt and SHA-256
checksums. The MIT scope and article attribution are in LICENSE and NOTICE.
