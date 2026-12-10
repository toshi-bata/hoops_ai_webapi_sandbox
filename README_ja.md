<!-- This file is the Japanese translation of README.md. When you change either README, update the other so both languages stay in sync. -->

# hoops_ai_webapi_sandbox

**言語 / Languages:** [English](README.md) | 日本語

HOOPS AI WebAPI の機能を検証するための、最小構成の FastAPI サンドボックスです。

このサンドボックスの背景と設計上の判断 — なぜ WebAPI なのか、何を重視したのか、何がまだ未検証なのか — については、フォーラム記事 [Wrapping HOOPS AI as a REST API with FastAPI](https://forum.techsoft3d.com/t/wrapping-hoops-ai-as-a-rest-api-with-fastapi/5168) を参照してください。

## 概要

| エンドポイント | 説明 |
|---|---|
| `POST /cad/load` | CAD ファイルをアップロードして BRep の面／エッジ属性を受け取ります（HOOPSLoader 経由で Exchange を検証） |
| `POST /mfr/inference` | CAD ファイルをアップロードして面ごとの MFR フィーチャー予測を受け取ります |
| `GET /` | ヘルスチェック |

> **これはサンプルコードであり、製品ではありません。** 認証、リクエストの
> キューイング、スケーリング、アップロードサイズの制限はいずれもありません。
> そのまま公開サーバーとして公開しないでください。

## 含まれないもの

MIT ライセンスが対象とするのは、このリポジトリのコードだけです。次のものは
含まれておらず、このリポジトリで再配布もされません。

- HOOPS AI SDK（各自の HOOPS AI ライセンスキーを使って別途インストールします）
- 学習済みの MFR チェックポイント（`ts3d_162k_mfr.ckpt`）
- CAD データ

HOOPS AI SDK および学習済みモデルは、各自の Tech Soft 3D との契約に従います。
再配布できる範囲はその契約条件によりますので、条件を確認してください。

## 前提条件

- Python 3.12
- `hoops_ai` パッケージ（有効なライセンスとともに別途インストールが必要です）
- HOOPS AI ライセンスキー
- 動作確認済みの版: HOOPS AI 1.2.0（1.1 でも動作します）

## セットアップ

### 1. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

> `hoops_ai` は `requirements.txt` には含まれていません。Tech Soft 3D のインストール手順に従って別途インストールしてください。

### 2. 環境変数の設定

`.env.example` を `.env` にコピーして、各自の値を記入します。

```bash
cp .env.example .env
```

| 変数 | 必須 | 説明 |
|---|---|---|
| `HOOPS_AI_LICENSE` | ✅ | HOOPS AI ライセンスキー |
| `HOOPS_AI_TUTORIALS_DIR` | MFR のみ | [HOOPS-AI-tutorials](https://github.com/techsoft3d/HOOPS-AI-tutorials)（`notebooks`）とそのデータパッケージ（`packages`）を置いたフォルダーの絶対パス。`packages` が `notebooks` の隣に来るように置きます。チェックポイントは `packages/trained_ml_models` から読み、MFR の出力は `notebooks/out` に書きます。例: `C:/SDK/HOOPS_AI/V1.2/HOOPS-AI-tutorials`。これが未設定のときは、以前の `HOOPS_AI_NOTEBOOK_DIR`（`notebooks` フォルダー自体を指す）も読みます（非推奨。警告がログに出ます）。 |
| `HOOPS_AI_MFR_MODEL_NAME` | MFR のみ | `packages/trained_ml_models/` 以下の学習済みモデルのファイル名（例: `ts3d_162k_mfr.ckpt`） |

MFR エンドポイントを使う場合、学習済みモデルは次の場所に存在する必要があります。

```
<HOOPS_AI_TUTORIALS_DIR>/packages/trained_ml_models/<HOOPS_AI_MFR_MODEL_NAME>
```

[HOOPS AI のチュートリアルリポジトリ](https://github.com/techsoft3d/HOOPS-AI-tutorials)
を取得し、そこにチュートリアル用データを展開して、`packages` フォルダーが
`notebooks` フォルダーの隣に来るようにしてください。チュートリアル用データには、
`packages/trained_ml_models/` 以下に `ts3d_162k_mfr.ckpt` が含まれています。
[HOOPS AI チュートリアルのドキュメント](https://docs.techsoft3d.com/hoops/ai/tutorials/index.html)
も参照してください。

## サーバーの起動

HOOPS AI の仮想環境（venv）の Python インタープリターを使用します。

**Windows**
```powershell
C:\path\to\hoops_ai\.venv\Scripts\python.exe main.py
```

**Linux / macOS**
```bash
/path/to/hoops_ai/.venv/bin/python main.py
```

オプション:

**Windows**
```powershell
C:\path\to\hoops_ai\.venv\Scripts\python.exe main.py --host 0.0.0.0 --port 8000 --reload
```

**Linux / macOS**
```bash
/path/to/hoops_ai/.venv/bin/python main.py --host 0.0.0.0 --port 8000 --reload
```

> **VS Code を使う場合:** HOOPS AI の venv を Python インタープリターとして選択してください（`Ctrl+Shift+P` → *Python: Select Interpreter*）。その後は統合ターミナルが自動的に venv を有効化し、フルパスなしで `python main.py` を実行できます。
>
> **Linux で systemd を使う場合:** `ExecStart` にはフルパスを指定してください。下の systemd の例を参照してください。

起動すると、対話型の API ドキュメント（Swagger UI）が `http://localhost:8000/docs` で利用できます。

### Linux の systemd サービスとして実行する

`ExecStart` には HOOPS AI の venv のインタープリターのフルパスを使用します。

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

HOOPS AI を Linux 上で headless で動かす手順については、フォーラム記事 [I tried running HOOPS AI v1.1 headless on Ubuntu 24.04 (EC2)](https://forum.techsoft3d.com/t/i-tried-running-hoops-ai-v1-1-headless-on-ubuntu-24-04-ec2/5165) を参照してください。

## 注意事項

### 同時リクエスト

すべての HOOPS 呼び出し（CAD の読み込みと MFR 推論）は 1 つのロックで直列化
されているため、サーバーは一度に 1 リクエストずつ処理します。別のリクエストの
処理中に到着したリクエストは、順番待ちになります。HOOPS の並行利用はここでは
検証していないため、これは意図的に安全側に倒した選択です。スループットが必要な
場合は、複数のプロセスに分けて実行してください。

### Windows の電力スロットリング

Windows 11 では、サーバーのコンソールウィンドウが隠れていたり最小化されていたり
すると、OS が EcoQoS の電力スロットリングを適用し、処理を効率コアにスケジュール
することがあり、処理が遅くなる場合があります。これを無効化する方法の一例は
[`power_throttling.py`](https://github.com/toshi-bata/hoops_ai_similarity_search_server/blob/f7211a4/power_throttling.py)
を参照してください。

## ターミナルからのテスト

リモートマシンからテストする場合は、`localhost` をサーバーの IP アドレスに
置き換えてください。あらかじめサーバーのファイアウォールでポート `8000` が
開いていることを確認してください。

### ヘルスチェック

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

> `http://localhost:8000/docs` の Swagger UI を使って対話的にテストすることもできます。

## エンドポイントの詳細

### `POST /cad/load`

CAD ファイル（例: STEP, IGES）をアップロードします。ファイルは `HOOPSLoader` で読み込まれ、BRep の面／エッジ属性が返されます。

> STL はここではサポートしていません。STL は B-rep を持たないメッシュのみの形式のため、`BrepEncoder` は面／エッジ属性を取り出せません。

**Request:** CAD ファイルを含む `file` フィールドを持つ `multipart/form-data`。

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

CAD ファイルをアップロードします。学習済みの `GraphNodeClassification` モデルを使って MFR 推論を実行し、面ごとのフィーチャーのラベル ID と名前を返します。

既定のモデル `ts3d_162k_mfr.ckpt` は HOOPS AI のチュートリアル用データ（`packages/trained_ml_models/`）に含まれています。HOOPS AI 1.1 のチュートリアル（`5a_infer_features_using_cad_as_input.ipynb`）によれば、公開データセットの CADSynth と MFInstSeg から作ったデータで学習されています。HOOPS AI 1.2 では、同じモデルの説明が `10_recognize_machining_features.ipynb` にあります。

> Zhang, Shuming (2024). CADSynth: A Dataset for Machining Feature Recognition in B-rep Models. V1.
> Science Data Bank. https://doi.org/10.57760/sciencedb.17011
>
> MFInstSeg: https://aistudio.baidu.com/datasetdetail/211864?lang=en

**Request:** CAD ファイルを含む `file` フィールドを持つ `multipart/form-data`。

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

## プロジェクト構成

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
