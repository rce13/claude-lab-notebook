# claude-lab-notebook 導入ガイド

## 背景: なぜセッションを研究ノートにするのか

Claude Codeで作業していると、こんな経験はありませんか？

- 「あの問題、前に解決したはずだけどどうやったっけ？」
- 「このエラー、前にも見たことがある。前回の解決策は何だった？」
- 「昨日のセッションで何をしたか思い出せない」

Claude Codeのセッション履歴（`~/.claude/projects/` 以下のJSONLファイル）には、すべてのやり取り、ツール呼び出し、エラーが記録されています。しかし、生のJSONLを読むのは非現実的です。

**claude-lab-notebook** は、この履歴をWet lab notebook（実験ノート）形式に変換します。研究ノートと同様に、成功だけでなく**失敗と試行錯誤のプロセス**を重視して記録します。

## インストール

### 1. プラグインの取得

```bash
git clone https://github.com/ytongu/claude-lab-notebook.git ~/.claude/plugins/claude-lab-notebook
```

### 2. 動作確認

Claude Codeを起動して:

```
/lab-notebook last
```

最新のセッションからノートが生成されれば成功です。

## 使い方

### 基本コマンド

```
/lab-notebook              # 今日のすべてのセッション
/lab-notebook last         # 最新のセッション1つ
/lab-notebook 2026-03-01   # 特定の日付のセッション
/lab-notebook e4322930     # セッションIDを指定（先頭8文字でOK）
```

### 出力される内容

生成されるノートには以下が含まれます：

#### 1. メタデータ
- プロジェクト名、日時、セッションID、使用モデル

#### 2. Summary Statistics
- ユーザープロンプト数、ツール呼び出し数、エラー数
- ツール使用の内訳（Bash, Read, Write等）

#### 3. Trial & Error Record（最重要）

各ユーザー入力を1つの「Trial」として記録：

- **[OK]**: 目的を達成
- **[FAIL]**: エラーで失敗
- **[WARN]**: 部分的にエラーがあったが続行
- **[?]**: 結果不明

各Trialには：
- **Objective**: 何をしようとしたか
- **Steps**: 実行したツール呼び出しの一覧
- **Errors**: 発生したエラーメッセージ
- **Result**: 最終的な結果

#### 4. Session Timeline
- 全イベントの時系列リスト
- エラーは**太字**で強調

### 出力先

ノートは `~/lab-notebooks/` に保存されます：

```
~/lab-notebooks/
├── 2026-03-01_e4322930.md
├── 2026-03-02_89373ada.md
└── 2026-03-03_3cdbb8ed.md
```

## 活用例

### 研究日誌として

毎日の作業終了時に `/lab-notebook today` を実行して、その日の作業記録を自動生成。チームメンバーや指導教員との共有にも使えます。

### デバッグの振り返り

複雑なバグ修正セッションの後に `/lab-notebook last` を実行。何を試して、何が失敗して、最終的にどう解決したかの記録を残します。

### 週報・月報の素材

日々のノートを蓄積して、週報や月報のドラフトに活用。cc-session-toolsの`/weekly-report` と組み合わせると効果的です。

## Pythonパーサーの直接使用

スキル経由でなく、Pythonスクリプトとして直接使うこともできます：

```bash
# Markdown出力
python3 ~/.claude/plugins/claude-lab-notebook/scripts/parse_session.py \
  ~/.claude/projects/-lustre10-home-ytongu/e4322930-fb40-40b0-a1c8-11ea65c44c61.jsonl

# JSON出力（他のツールとの連携用）
python3 ~/.claude/plugins/claude-lab-notebook/scripts/parse_session.py \
  ~/.claude/projects/-lustre10-home-ytongu/e4322930-fb40-40b0-a1c8-11ea65c44c61.jsonl json
```

## アンインストール

```bash
rm -rf ~/.claude/plugins/claude-lab-notebook
```

## ライセンス

MIT
