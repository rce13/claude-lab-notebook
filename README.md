# claude-lab-notebook

Claude Codeのセッション履歴からWet lab notebook風の研究ノートを自動生成するプラグイン。

> **Detailed Guide**: [日本語](docs/guide-ja.md) | [English](docs/guide-en.md)

## なぜ Lab Notebook？

研究やコーディングで重要なのは、成功だけでなく**失敗の記録**です。

- 何を試みたか（Objective）
- どう実行したか（Methods）
- 何が起きたか（Results）
- 何が失敗したか、なぜか（Errors & Troubleshooting）
- 何を学んだか（Lessons Learned）

Claude Codeのセッション履歴には全てのtrial-and-errorが記録されています。このプラグインはそれを研究ノート形式に変換します。

## 機能

- **Trial & Error記録**: ツール呼び出し、エラー、リトライのパターンを自動検出
- **エラー分析**: 失敗したコマンドとその解決方法を対応付け
- **タイムライン生成**: セッション全体の作業フローを時系列で記録
- **統計情報**: ツール使用回数、エラー数、プロンプト数の集計

## インストール

```bash
git clone https://github.com/ytongu/claude-lab-notebook.git ~/.claude/plugins/claude-lab-notebook
```

## 使い方

Claude Code内で:

```
/lab-notebook              # 今日のセッション
/lab-notebook last         # 最新のセッション
/lab-notebook 2026-03-01   # 特定の日付
```

## 出力例

```markdown
# Lab Notebook: 2026-03-03

**Project**: `lustre10/home/ytongu`
**Time**: 13:37 - 14:30 UTC

## Summary Statistics
| Metric | Count |
|--------|-------|
| User prompts | 6 |
| Tool calls | 101 |
| Errors encountered | 3 |

## Trial & Error Record

### Trial 1 [OK]
**Objective**: ntfy.sh通知の設定
**Steps**: Read settings.json → Edit settings → Test notification
**Result**: 設定完了、テスト通知成功

### Trial 3 [OK]
**Objective**: Remote Control自動起動設定
**Steps**: grep source code → Find config key → Edit ~/.claude.json
**Errors**:
- settings.json validation failed (remoteControlAtStartup is not in schema)
**Result**: ~/.claude.json に設定追加で解決
```

## 設定

デフォルトではノートは `~/lab-notebooks/` に保存されます。

## ライセンス

MIT
