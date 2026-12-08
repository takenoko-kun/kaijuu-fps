# COLOSSUS HUNTER — 巨獣の大地
怪獣討伐オープンワールド FPS RPG。PC ブラウザを基準に、Android 版も同じコードベースから提供することを目指す。

## 現在の状態
- `index.html` は v1.4 の単一 HTML 原本（初回コミット 019d39c）。ブラウザで直接開ける。変更せず保管する。
- `babylon.html` は Babylon.js への移行検証用エントリ。既存ゲームロジックを再利用し、描画を Babylon.js のアダプターに接続した。Tone.js もローカル npm 依存として読み込む。
- 新しい描画アダプターは未ビルド・未実機検証。旧版と同等の見た目・性能はまだ保証しない。Havok、GLB 敵置換、Android 実機検証も未完了。
- 草原甲虫の GLB バイナリは別途保管中。本コミットには含まない。

## 開発
Node.js 22.12 以上（22 LTS 推奨）と npm を使用。

```sh
npm install
npm run dev
```

開発サーバーの /index.html が旧版、/babylon.html が移行版。初回 npm install はインターネット接続が必要だが、ビルド後のゲームは CDN に依存させない方針。
`npm run typecheck` / `npm run build` / `npm run preview` で検証する。初回 npm install 後は package-lock.json をコミットすること。

## Android（移行版の検証用）
Android Studio、Android SDK、対応する JDK を用意する。最初だけ `npm run android:add`、以後 `npm run android:sync`、`npm run android:open`。Android の初回セットアップや署名・AAB 生成は未実施。Capacitor は WebView 方式。
`npm run build:android` は dist の入口を babylon.html に変更する。通常の Web ビルドは既存の index.html を維持する。

## 採用技術
Babylon.js / TypeScript / Tone.js / Havok / Vite / Capacitor / GLB / GitHub

## 重要な仕様
- 10地域、通常敵20種・ボス10種、無限レベル成長、能力ポイント5・スキルポイント1。
- 素材収集、武器・防具・乗り物製造、ボス部位破壊、死亡時の拠点帰還。
- 最新の v1.4 バランスを維持：徒歩7〜45km/h、乗り物45〜120km/h。町、既存セーブキー colossus-hunter-v1 を維持。
- 通常敵の LOD 目標：4,000 / 1,500 / 400 Tris。ボスは画面上のサイズに応じて別予算。
- モデル制作はコンセプト画像 → 高精細GLB＋6モーション → LODセット → 比較 → 組込み → 負荷計測。
- 高精細原本・制作画像は配布アプリには含めない。

詳細な移行順序と受入条件は [docs/MIGRATION.md](docs/MIGRATION.md) と [AGENTS.md](AGENTS.md) を参照。
