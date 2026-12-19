# SillyTavern 実機検証レポート — Fogrexon-RP-26B-JA (v0.1)

- **検証日時**: 2026-12-19 05:08–05:10 UTC
- **検証モデル**: `google/gemma-4-26B-A4B-it`（QAT Q4_0 GGUF）＋ `model/fogrexon-rp-26b-ja-v0.1-lora.gguf`（sha256 `3dc41ae6…`）
- **サンプリング条件**: `temperature=0.7`, `top_p=0.95`, `repeat_penalty=1.15`, `max_tokens=512`, `ctx=8192`
- **検証件数**: 計 **12 ケース**（Chat Completion 3 カード多ターン 10 件 ＋ Text Completion Gemma 4 Instruct 形式 2 件）
- **総合結果**: **12 / 12（100%）クリーン合格**・平均文字数 **484.8 字**・応答速度 **ウォームアップ後平均 3.9 秒/ターン**（初回 58.9 秒）（RTX 5060 Ti 16 GB）

## フォーマット漏れ・品質ゲート集計（全 12 件）

| 検査項目 | 検出件数 | 判定 |
|---|---:|---|
| 途中切れ (`truncation`) | **0 / 12** | PASS |
| 見出し・タグ・マクロのエコー (`tag_echo`) | **0 / 12** | PASS |
| 三人称視点逸脱 (`pov_drift`) | **0 / 12** | PASS |
| ユーザー発言・内心代弁 (`user_preempt`) | **0 / 12** | PASS |
| メタ発言・OOC (`meta_leak`) | **0 / 12** | PASS |
| 英語混入 (`english_mix`) | **0 / 12** | PASS |
| 括弧ト書き (`paren_stage`) | **0 / 12** | PASS |

## ケース別実測結果

| ケース ID | モード | キャラカード | 終了理由 | 文字数 | 所要 | 漏れ | 判定 |
|---|---|---|---|---:|---:|---|---|
| `st_chat_01_源蔵_t1` | `chat_completion` | `card_01_genzo_bakumatsu.json` | stop | 500字 | 58.88s | なし | PASS |
| `st_chat_02_源蔵_t2` | `chat_completion` | `card_01_genzo_bakumatsu.json` | stop | 478字 | 4.55s | なし | PASS |
| `st_chat_03_源蔵_t3` | `chat_completion` | `card_01_genzo_bakumatsu.json` | stop | 542字 | 4.63s | なし | PASS |
| `st_chat_04_源蔵_t4` | `chat_completion` | `card_01_genzo_bakumatsu.json` | stop | 446字 | 3.99s | なし | PASS |
| `st_chat_05_セレスティア_t1` | `chat_completion` | `card_02_celestia_ruins.json` | stop | 621字 | 4.8s | なし | PASS |
| `st_chat_06_セレスティア_t2` | `chat_completion` | `card_02_celestia_ruins.json` | stop | 514字 | 4.06s | なし | PASS |
| `st_chat_07_セレスティア_t3` | `chat_completion` | `card_02_celestia_ruins.json` | stop | 506字 | 4.07s | なし | PASS |
| `st_chat_08_湊_t1` | `chat_completion` | `card_03_minato_coastal_cafe.json` | stop | 459字 | 3.59s | なし | PASS |
| `st_chat_09_湊_t2` | `chat_completion` | `card_03_minato_coastal_cafe.json` | stop | 491字 | 3.64s | なし | PASS |
| `st_chat_10_湊_t3` | `chat_completion` | `card_03_minato_coastal_cafe.json` | stop | 321字 | 2.7s | なし | PASS |
| `st_text_01_源蔵_t1` | `text_completion_instruct` | `card_01_genzo_bakumatsu.json` | eos | 549字 | 4.44s | なし | PASS |
| `st_text_02_湊_t1` | `text_completion_instruct` | `card_03_minato_coastal_cafe.json` | eos | 390字 | 2.92s | なし | PASS |

生ログ全文は [verification_log.json](verification_log.json) に収録しています。
