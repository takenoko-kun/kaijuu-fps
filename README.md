# COLOSSUS HUNTER — 巨獣の大地
怪獣討伐オープンワールド FPS RPG。まずブラウザゲーム公開を目指す。Android は将来の構想で、今回の開発には含めない。

## 現在の状態
- index.html：既存v1.4単一HTML原本（初回コミット 019d39c）。比較・ロールバック用。
- babylon.html と src/：Babylon.js 移行基盤。ビルド・実描画・完全移行は未検証。
- 敵30種のうち No.01 草原甲虫は高精細原本＋アニメ付き3LOD制作済。No.02 緑野蟻はアニメ付き高精細原本まで済、LODは静止試作で未完成。どちらもゲーム未組込み。
- 大容量モデルは transfer/ 以下に分割保存。復元手順は下記。別添引き継ぎZIPには元のコンセプト画像、試作LOD、元GLB・プレビュー等も収録。
- Android設定（Capacitor）は将来用のまま保持する。

## 開発開始
Node.js 22.12 以上と Python 3 を用意する。
```sh
python tools/restore_creatures.py
npm install
npm run typecheck
npm run build
npm run dev
```
初回 npm install にはネット接続が必要。実行時のゲームは外部CDNに依存させない。初回インストール後は package-lock.json をコミット。/index.html は旧版、/babylon.html は移行版。復元済みと元のGLBの両方がある場合、上書きせず比較して選ぶ。

## 開発ルール
Babylon.js / TypeScript / Tone.js / Havok / Vite / GLB / GitHub。全30敵をコンセプト画像→高精細モデルとアニメ→LOD→比較→組込みの順で更新し、ブラウザ公開版を作る。10地域、戦闘、育成、武器、町、セーブを維持する。

- [Dots 引き継ぎ](docs/DOTS_HANDOFF.md)
- [全30敵制作台帳](docs/ENEMY_CATALOG.md)
- [移行計画](docs/MIGRATION.md)
- [開発ルール](AGENTS.md)
