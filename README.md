# COLOSSUS HUNTER — 巨獣の大地
怪獣討伐オープンワールド FPS RPG。まずブラウザゲーム公開を目指す。Android は将来の構想で、今回の開発には含めない。

## 現在の状態
- index.html：既存v1.4単一HTML原本（初回コミット 019d39c）。比較・ロールバック用。
- babylon.html と src/：Babylon.js 移行基盤。ビルド・基本プレイは確認済み。完全移行は継続中。
- 敵30種のうち No.01 草原甲虫と No.02 緑野蟻は、高精細原本と関節アニメ付き3LODをユニット確認で比較可能。どちらもゲーム本編への組込みはまだ。
- 大容量モデルは transfer/ 以下に分割保存。復元手順は下記。別添引き継ぎZIPには元のコンセプト画像、試作LOD、元GLB・プレビュー等も収録。
- Android設定（Capacitor）は将来用のまま保持する。

## 開発開始
Node.js 22.12 以上と Python 3 を用意する。
```sh
python tools/restore_creatures.py
npm ci
npm run build:workspace
node node_modules/vite/bin/vite.js preview --config vite.workspace.config.ts
```
初回の npm ci にはネット接続が必要。実行時は外部CDNに依存しない。開発画面のビルド出力は dist-workspace/。この出力だけで「ゲーム」「ユニット確認」を切り替えられる。FPS操作中は上部タブが隠れ、Esc でマウスを解放すると表示される。ユニット確認中は対戦・描画・音を止める。ゲームに戻って、メニューが開いている場合は「ゲームに戻る」、それ以外はゲーム画面をクリックするとFPS操作を再開できる。

この出力は制作原本を含むので、本人限定の開発版にのみ使用する。リポジトリの index.html は引き継ぎ前の試作原本をそのまま保存するためのファイルであり、今回の入口ではない。GitHub はコードと許可済みランタイム素材のバックアップ先とし、開発画面の配信先にはしない。制作原本や本人限定のビルド出力を新たに public GitHub へ追加しない。

## 開発ルール
Babylon.js / TypeScript / Tone.js / Havok / Vite / GLB / GitHub。全30敵をコンセプト画像→高精細モデルとアニメ→LOD→比較→組込みの順で更新し、ブラウザ公開版を作る。10地域、戦闘、育成、武器、町、セーブを維持する。

- [Dots 引き継ぎ](docs/DOTS_HANDOFF.md)
- [全30敵制作台帳](docs/ENEMY_CATALOG.md)
- [移行計画](docs/MIGRATION.md)
- [開発ルール](AGENTS.md)
