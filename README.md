<!-- A Japanese translation is maintained in README_ja.md. When you change either README, update the other so both languages stay in sync. -->

# hoops_ai_webapi_sandbox

**Languages:** English | [日本語](README_ja.md)

A minimal FastAPI sandbox for verifying HOOPS AI WebAPI capabilities.

For the background and the design decisions behind this sandbox — why a WebAPI, what mattered, and what is still unverified — see the forum post [Wrapping HOOPS AI as a REST API with FastAPI](https://forum.techsoft3d.com/t/wrapping-hoops-ai-as-a-rest-api-with-fastapi/5168).

## Overview

| Endpoint | Description |
|---|---|
| `POST /cad/load` | Upload a CAD file and receive BRep face/edge attributes (tests Exchange via HOOPSLoader) |
| `POST /mfr/inference` | Upload a CAD file and receive per-face MFR feature predictions |
| `GET /` | Health check |

> **This is sample code, not a product.** It has no authentication, no request
> queuing, no scaling, and no limit on upload size. Do not expose it as-is as a
> public server.

## What is not included

The MIT license covers only the code in this repository. Not included, and not
redistributed by this repository:

- the HOOPS AI SDK (installed separately with your own HOOPS AI license key);
- the pretrained MFR checkpoint (`ts3d_162k_mfr.ckpt`);
- any CAD data.

The HOOPS AI SDK and the trained models are governed by your own agreement with
Tech Soft 3D; what you may redistribute depends on those terms.

## Prerequisites

- Python 3.12
- `hoops_ai` package (must be installed separately with a valid license)
- HOOPS AI license key
- Tested with HOOPS AI 1.2.0 (also works with 1.1)

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

> `hoops_ai` is not included in `requirements.txt`. Install it separately following the Tech Soft 3D installation instructions.

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

| Variable | Required | Description |
|---|---|---|
| `HOOPS_AI_LICENSE` | ✅ | HOOPS AI license key |
| `HOOPS_AI_TUTORIALS_DIR` | MFR only | Absolute path to the folder where you placed [HOOPS-AI-tutorials](https://github.com/techsoft3d/HOOPS-AI-tutorials) (`notebooks`) and its data package (`packages`), so that `packages` sits next to `notebooks`. Checkpoints are read from `packages/trained_ml_models` and MFR output is written to `notebooks/out`. E.g. `C:/SDK/HOOPS_AI/V1.2/HOOPS-AI-tutorials`. The former `HOOPS_AI_NOTEBOOK_DIR` (the `notebooks` folder itself) is still read when this is unset (deprecated; a warning is logged). |
| `HOOPS_AI_MFR_MODEL_NAME` | MFR only | Trained model filename under `packages/trained_ml_models/` (e.g. `ts3d_162k_mfr.ckpt`) |

When using the MFR endpoint, the trained model must exist at:

```
<HOOPS_AI_TUTORIALS_DIR>/packages/trained_ml_models/<HOOPS_AI_MFR_MODEL_NAME>
```

Clone the [HOOPS AI tutorials repository](https://github.com/techsoft3d/HOOPS-AI-tutorials)
and extract the tutorial data into it so that the `packages` folder sits next to
the `notebooks` folder. The tutorial data includes `ts3d_162k_mfr.ckpt` under
`packages/trained_ml_models/`. See also the
[HOOPS AI tutorials documentation](https://docs.techsoft3d.com/hoops/ai/tutorials/index.html).

## Running the server

Use the Python interpreter from the HOOPS AI virtual environment:

**Windows**
```powershell
C:\path\to\hoops_ai\.venv\Scripts\python.exe main.py
```

**Linux / macOS**
```bash
/path/to/hoops_ai/.venv/bin/python main.py
```

Options:

**Windows**
```powershell
C:\path\to\hoops_ai\.venv\Scripts\python.exe main.py --host 0.0.0.0 --port 8000 --reload
```

**Linux / macOS**
```bash
/path/to/hoops_ai/.venv/bin/python main.py --host 0.0.0.0 --port 8000 --reload
```

> **VS Code users:** Select the HOOPS AI venv as the Python interpreter (`Ctrl+Shift+P` → *Python: Select Interpreter*). The integrated terminal will then activate it automatically, and `python main.py` will work without a full path.
>
> **Linux systemd users:** Use the full path in `ExecStart` — see the systemd example below.

Once started, the interactive API docs (Swagger UI) are available at `http://localhost:8000/docs`.

### Running as a Linux systemd service

Use the full interpreter path from the HOOPS AI venv in `ExecStart`:

```ini
# /etc/systemd/system/hoops-ai-webapi.service
[Unit]
Description=HOOPS AI WebAPI Sandbox
After=network.target

[Service]
WorkingDirectory=/path/to/hoops_ai_webapi_sandbox
ExecStart=/path/to/hoops_ai/.venv/bin/python main.py --host 0.0.0.0 --port 8000
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now hoops-ai-webapi
```

For running HOOPS AI headless on Linux, see the forum post [I tried running HOOPS AI v1.1 headless on Ubuntu 24.04 (EC2)](https://forum.techsoft3d.com/t/i-tried-running-hoops-ai-v1-1-headless-on-ubuntu-24-04-ec2/5165).

## Notes

### Concurrent requests

All HOOPS calls (CAD loading and MFR inference) are serialized with a single
lock, so the server processes one request at a time; requests that arrive while
another is running simply wait their turn. Concurrent use of HOOPS has not been
verified here, so this is a deliberate safe-side choice. If you need throughput,
run several processes instead.

### Windows power throttling

On Windows 11, if the server's console window is hidden or minimized, the OS may
apply EcoQoS power throttling and schedule the work onto the efficiency cores,
which can slow processing down. For one way to opt out, see
[`power_throttling.py`](https://github.com/toshi-bata/hoops_ai_similarity_search_server/blob/f7211a4/power_throttling.py).

## Testing from the terminal

Replace `localhost` with the server's IP address when testing from a remote machine.
Make sure port `8000` is open on the server's firewall beforehand.

### Health check

```bash
curl http://localhost:8000/
```

### `POST /cad/load`

**Linux / macOS**
```bash
curl -X POST http://localhost:8000/cad/load -F "file=@/path/to/part.stp"
```

**Windows (PowerShell)**
```powershell
curl.exe -X POST http://localhost:8000/cad/load -F "file=@C:\path\to\part.stp"
```

### `POST /mfr/inference`

**Linux / macOS**
```bash
curl -X POST http://localhost:8000/mfr/inference -F "file=@/path/to/part.stp"
```

**Windows (PowerShell)**
```powershell
curl.exe -X POST http://localhost:8000/mfr/inference -F "file=@C:\path\to\part.stp"
```

> You can also use the Swagger UI at `http://localhost:8000/docs` to test interactively.

## Endpoint details

### `POST /cad/load`

Upload a CAD file (e.g. STEP, IGES). The file is loaded with `HOOPSLoader` and BRep face/edge attributes are returned.

> STL is not supported here: it is a mesh-only format with no B-rep, so `BrepEncoder` cannot extract face/edge attributes from it.

**Request:** `multipart/form-data` with a `file` field containing the CAD file.

**Response example:**

```json
{
  "filename": "part.stp",
  "faces": {
    "count": 24,
    "types": [...],
    "areas": [...],
    "centroids": [...],
    "loops": [...],
    "types_description": [...]
  },
  "edges": {
    "count": 48,
    "types": [...],
    "lengths": [...],
    "dihedrals": [...],
    "convexities": [...],
    "types_description": [...]
  }
}
```

### `POST /mfr/inference`

Upload a CAD file. MFR inference is run using a pre-trained `GraphNodeClassification` model, returning per-face feature label IDs and names.

The default model `ts3d_162k_mfr.ckpt` comes with the HOOPS AI tutorial data (`packages/trained_ml_models/`); according to the HOOPS AI 1.1 tutorial (`5a_infer_features_using_cad_as_input.ipynb`) it was trained on data built from the public CADSynth and MFInstSeg datasets. In HOOPS AI 1.2, the same model is described in `10_recognize_machining_features.ipynb`.

> Zhang, Shuming (2024). CADSynth: A Dataset for Machining Feature Recognition in B-rep Models. V1.
> Science Data Bank. https://doi.org/10.57760/sciencedb.17011
>
> MFInstSeg: https://aistudio.baidu.com/datasetdetail/211864?lang=en

**Request:** `multipart/form-data` with a `file` field containing the CAD file.

**Response example:**

```json
{
  "filename": "part.stp",
  "face_count": 24,
  "predictions": [0, 17, 17, 23, 15, ...],
  "feature_names": ["no-label", "through_hole", "through_hole", "blind_hole", "chamfer", ...],
  "probabilities": [[0.91, 0.02, ...], ...]
}
```

## Project structure

```
hoops_ai_webapi_sandbox/
├── main.py              # FastAPI application entry point
├── core.py              # Shared helpers (.env loading, HOOPS init, BRep/MFR logic)
├── routers/
│   ├── cad.py           # POST /cad/load
│   └── mfr.py           # POST /mfr/inference
├── tests/
│   └── test_tutorials_dir.py  # SDK-free tests for HOOPS_AI_TUTORIALS_DIR
├── requirements.txt
├── .env.example
├── README.md
└── README_ja.md
```
