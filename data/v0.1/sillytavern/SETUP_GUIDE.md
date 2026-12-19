# SillyTavern Setup Guide — Fogrexon-RP-26B-JA (v0.1) (`Fogrex/fogrexon-rp-26b-ja`)

## 日本語セットアップ手順

`Fogrexon-RP-26B-JA (v0.1)` は、`google/gemma-4-26B-A4B-it`（公式 QAT Q4_0 GGUF）に LoRA（`model/fogrexon-rp-26b-ja-v0.1-lora.gguf`）を適用して動作する日本語ロールプレイ向けモデルです。SillyTavern の **Chat Completion モード（推奨）** と **Text Completion（Instruct）モード** の両方に対応しています。

### 0. バックエンド（`llama-server`）の起動

```bash
llama-server \
  -m /path/to/gemma4-26b-a4b-it-qat-q4_0.gguf \
  --lora /path/to/model/fogrexon-rp-26b-ja-v0.1-lora.gguf \
  --chat-template-file /path/to/model/gemma4_chat_template.jinja \
  --jinja --reasoning off \
  -ngl 99 -c 8192 -np 1 -ctk q8_0 -ctv q8_0 \
  --host 127.0.0.1 --port 8080
```

- 推奨 GPU: VRAM 16 GB 以上（RTX 5060 Ti 16 GB で `-ngl 99` 全載せ動作確認済み）
- `--reasoning off` と `gemma4_chat_template.jinja` の指定により、思考トークン漏れを防ぎ安定した散文出力を得られます。

---

### 1. Chat Completion モードでの設定（推奨）

1. SillyTavern の **API Connections** を開く。
   - **API**: `Chat Completion`
   - **Chat Completion Source**: `Custom (OpenAI-compatible)`
   - **Custom Endpoint (Base URL)**: `http://127.0.0.1:8080/v1`
   - **Custom Model ID**: `fogrexon-rp-26b-ja-v0.1`（任意文字列可）
   - **Connect** をクリックして接続確認。
2. **AI Response Configuration（左上のスライダーアイコン）** を開き、プリセットインポートから以下を読み込む：
   - `presets/fogrexon_rp_26b_v01_chat_completion.json`
3. **Characters** タブからサンプル V2 キャラカード（`cards/*.json`）をインポート：
   - `cards/card_01_genzo_bakumatsu.json`（時代劇・幕末ミステリ：源蔵）
   - `cards/card_02_celestia_ruins.json`（低魔力ファンタジー・推理：セレスティア）
   - `cards/card_03_minato_coastal_cafe.json`（現代文芸・港町喫茶：湊）
4. **User Settings（Persona）** にユーザー名と簡潔な設定を登録すると、システムプロンプトの `【対話相手（ユーザー）の設定】` に自動展開されます。

---

### 2. Text Completion モード（Instruct 形式）での設定

`llama-server` の `/completion` エンドポイントを直接使う場合（または KoboldCpp / oobabooga 等の Text Completion バックエンドを使う場合）は、以下の 3 ファイルを読み込みます：

1. **API Connections**: `Text Completion` → `llama.cpp` → `http://127.0.0.1:8080` へ接続。
2. **Advanced Formatting（A アイコン）**:
   - **Context Template** に `presets/fogrexon_rp_26b_v01_text_completion_context.json` をインポート。
   - **Instruct Mode** を ON にし、`presets/fogrexon_rp_26b_v01_text_completion_instruct.json` をインポート。
   - ※ Gemma 4 固有トークン（`<|turn>system` / `<|turn>user` / `<|turn>model
<|channel>thought
<channel|>` / `<turn|>`）が正確に設定されます。旧 Gemma 2/3 用の `<start_of_turn>` は使用しないでください。
3. **AI Response Configuration**:
   - **Sampler Preset** に `presets/fogrexon_rp_26b_v01_text_completion_sampler.json` をインポート。

---

### 3. 推奨サンプリング設定

| パラメータ | 推奨値 | 備考 |
|---|---:|---|
| `temperature` | **0.7** | 表現の豊かさと論理整合の最適点 |
| `top_p` | **0.95** | 語彙多様性維持 |
| `repeat_penalty` | **1.15** | 長距離対話での言い回し反復を抑制 |
| `max_tokens` (`max_length`) | **512** | 日本語 250〜450 字前後で完結・途中切れ防止 |
| `context_size` | **8192** | 長距離ロールプレイ推奨コンテキスト長 |
| `stop` (Text Completion) | `<turn|>`, `<|turn>user` | ユーザー発言の先取り生成を遮断 |

### 4. 学習プロンプトと SillyTavern フィールドの対応

| 学習時セクション | SillyTavern マクロ／フィールド |
|---|---|
| キャラクター名 | `{{char}}` (`data.name`) |
| `【キャラクター設定・世界観】` | `{{description}}` + `{{personality}}` + `{{scenario}}` |
| `【対話相手（ユーザー）の設定】` | `{{user}}` + `{{persona}}` |
| `【描写方針】` | Preset Main System Prompt |
| 補助アンカー（Depth 0） | `data.post_history_instructions`（未設定時はプリセット側アンカーを使用） |

---

## English Quick Setup Guide

**Fogrexon-RP-26B-JA (v0.1)** (`Fogrex/fogrexon-rp-26b-ja`) is a Japanese literary role-play LoRA adapter built on `google/gemma-4-26B-A4B-it`. Both **Chat Completion** (recommended) and **Text Completion (Instruct)** presets are included.

1. **Start `llama-server`** with the base `gemma4-26b-a4b-it-qat-q4_0.gguf`, `--lora model/fogrexon-rp-26b-ja-v0.1-lora.gguf`, `--chat-template-file model/gemma4_chat_template.jinja`, `--jinja --reasoning off`, and `-c 8192`.
2. **Chat Completion Mode (Recommended)**:
   - Connect SillyTavern to `Custom (OpenAI-compatible)` at `http://127.0.0.1:8080/v1`.
   - Import `presets/fogrexon_rp_26b_v01_chat_completion.json`.
   - Import any Character Card V2 JSON from `cards/`.
3. **Text Completion Mode (Gemma 4 Instruct)**:
   - Connect SillyTavern `Text Completion` (`llama.cpp`) to `http://127.0.0.1:8080`.
   - Import `presets/fogrexon_rp_26b_v01_text_completion_context.json`, `presets/fogrexon_rp_26b_v01_text_completion_instruct.json`, and `presets/fogrexon_rp_26b_v01_text_completion_sampler.json`.
   - **Important**: Use Gemma 4 turn tokens (`<|turn>user`, `<|turn>model
<|channel>thought
<channel|>`, `<turn|>`), not legacy Gemma 2/3 `<start_of_turn>` tags.
4. **Recommended Sampling**: `temperature=0.7`, `top_p=0.95`, `repeat_penalty=1.15`, `max_tokens=512`, `context=8192`.
