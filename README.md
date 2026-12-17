# VibePrinting

コーディングエージェントと人が一緒に 3D プリントを作るための skill です。
[gcoordinator](https://github.com/tomohiron907/gcoordinator) でノズルの経路を Python で書き、確かめ、3D で見てから印刷します。

- gcoordinator（ライブラリ）：事実を出す。G-code、レポート（大きさ・時間・警告）、画像、3D ビューア
- VibePrinting（この skill）：手順と判断。何を作るかを決め、確かめ、人に見せ、印刷してよいかを人に聞く

## 中身

```
skills/vibe-printing/SKILL.md   skill 本体（エージェントが読む手順）
.claude-plugin/plugin.json      Claude Code のプラグインとして入れるための情報
```

## 使い方（試すとき）

gcoordinator 1.0 以降が入った Python 環境で：

```bash
# Claude Code で、このリポジトリをプラグインとして読み込む
claude --plugin-dir ~/Documents/VibePrinting
```

または `skills/vibe-printing/` を `~/.claude/skills/` にコピーします。
