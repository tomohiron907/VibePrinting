# VibePrinting

コーディングエージェントと人が一緒に 3D プリントを作るための skill です。
[gcoordinator](https://github.com/tomohiron907/gcoordinator) でノズルの経路を Python で書き、確かめ、3D で見てから印刷します。

- gcoordinator（ライブラリ）：事実を出す。G-code、レポート（大きさ・時間・警告）、画像、3D ビューア
- VibePrinting（この skill）：手順と判断。何を作るかを決め、確かめ、人に見せ、印刷してよいかを人に聞く

## 中身

```
skills/vibe-printing/SKILL.md                     skill 本体（エージェントが読む手順）
skills/vibe-printing/references/print-judgment.md 印刷しやすい形の目安
skills/vibe-printing/scripts/judge.py             その目安で印刷を見る道具
skills/vibe-printing/scripts/wipe.py              移動の糸引きを隠すワイプ
.claude-plugin/                                   Claude Code のプラグインとマーケットプレイスの情報
```

## 必要なもの

- [Claude Code](https://claude.com/claude-code)
- Python 3.10 以降

gcoordinator は、エージェントが作業の始めにプロジェクトの Python 環境を確かめ、入っていなければ入れ、古ければ最新版に更新します。
自分で入れるなら次のとおりです。

```bash
pip install -U gcoordinator      # または uv add gcoordinator
```

手元の gcoordinator を editable で入れている環境は、そのまま使います。

## 入れ方

Claude Code の中で、このリポジトリをマーケットプレイスとして足し、プラグインを入れます。

```
/plugin marketplace add tomohiron907/VibePrinting
/plugin install vibe-printing@vibe-printing
```

更新するときは `/plugin marketplace update vibe-printing` です。

プラグインにせずに使うなら、clone して読み込むか、skill のフォルダをコピーします。

```bash
git clone https://github.com/tomohiron907/VibePrinting.git
claude --plugin-dir ./VibePrinting
# または
cp -r VibePrinting/skills/vibe-printing ~/.claude/skills/
```

## 使い方

プロジェクトのフォルダで Claude Code を開き、作りたいものを話します（「直径 60 mm の花瓶を作りたい」など）。
エージェントがプリンターとフィラメントを聞き、スクリプトを書いて確かめます。
作り終えたときと直したときは、必ずブラウザの 3D ビューアで結果を見せます（VS Code で見たいときは、そう伝えてください）。
ビューアでは、パスをクリックして「ここ」を指したり、右上の「Color」で速度や吐出量ごとに色分けしたりできます。
印刷するファイルは、人がよいと言ってから書き出します。プリンターへは送りません。

## ライセンス

MIT License（[LICENSE](LICENSE)）
