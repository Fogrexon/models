# 開発用チェックログ（ベンチマークではない） / Internal Development Checks (Not Benchmarks)

このディレクトリ内のファイルは、学習・開発時の内部検証ログをそのまま保管したものです。**公開ベンチマークではありません。**

公開ベンチマークは MiniMax `role-play-bench` プロトコル（100ターン自己対戦・20ターン区切りの NPC 側 6 軸採点）のみを採用します。

## 保管ファイル一覧

- `eval_v1_{base,v01,v01_bon4}.jsonl`: 開発用単ターン確認ログ（MiniMax プロトコル外）
- `eval_mt_{base,v01,v01_bon4}.jsonl`: 開発用多ターン罠確認ログ（MiniMax プロトコル外）
- `long_probe10_{base,v01}.jsonl`: 開発用深部ターン（Turns 41–84）ローカル RM 確認ログ
- `e2e_70t_v01_{dialogues,eval}.jsonl`: 開発用 10セッション×7ターン E2E 試行ログ
- `independent_judge_2vote_crosscheck.json`: 開発用 2 票クロスチェックログ
- `local_rm_metrics.json`: 開発用ローカル 12B RM メトリクス
- `train_summary.json`: 学習サマリ
- `benchmark_summary.json`: 上記開発用チェックの旧集計 JSON
