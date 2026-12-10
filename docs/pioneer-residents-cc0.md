# 開拓者の町の住人に使用したCC0素材

以下の6点は配布元の個別ページで **CC0 1.0 Universal** と確認。作者・配布元は Mint です。配布時はポーズ付き静止モデルです。開発版では9関節を追加し、歩行アニメーションで動かしています。

| ゲーム用 | 配布元の素材 |
| --- | --- |
| 整備士 | [Auto Mechanic Character](https://mint.gg/free-3d-models/auto-mechanic-character) |
| 年長の住人 | [Realistic Old Man](https://mint.gg/free-3d-models/realistic-old-man) |
| 診療所風の住人 | [Female Doctor Character](https://mint.gg/free-3d-models/female-doctor-character) |
| 農家 | [Female Farmer Character](https://mint.gg/free-3d-models/female-farmer-character) |
| 工房の住人 | [Female Mechanic](https://mint.gg/free-3d-models/female-mechanic) |
| 旅人 | [Man in Bomber Jacket](https://mint.gg/free-3d-models/man-in-bomber-jacket) |

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/)。配布元の各モデルにはテクスチャが含まれます。Browser版は足元中央と人の身長を整え、メッシュとテクスチャを軽くしたGLBのみ同梱します。素材の配布サイトへ実行時通信はしません。素材のハッシュは `pioneer-residents/manifest.json` に記録します。

制作原本と最適化済みファイルは開発版の非配信ソースに世代保管しています。完全ビルドは最適化済み6点と manifest を `asset_sources/pioneer-residents/` に置いて `npm run build:workspace`。原本から再作成する場合、ファイル名を `data/pioneer-residents.json` の slug と合わせ、次の順で作ります。

```sh
blender -b --python tools/prepare_resident_models.py -- ORIGINALS NORMALIZED
python3 tools/pack_resident_models.py NORMALIZED STATIC_PACK ORIGINALS
python3 tools/rig_pioneer_residents.py STATIC_PACK asset_sources/pioneer-residents
node tools/copy_pioneer_residents.mjs
```


## 町の暮らし

6人がそれぞれの立ち寄り先を順不同で選び、広場・診療所・工房の周辺などを歩きます。建物の当たり判定を使って迂回し、目の前の通行人には道を譲ります。歩行の周期は移動距離に合わせます。近くで住人を見ると「話す」が出ます。PCは **F**、タッチでは表示をタップ。会話中はプレイヤーの操作を止め、相手は立ち止まってこちらを向きます。終了は **F / Esc** または「会話を終える」。台詞は各3件で、店舗・診療の取引、クエストやセーブには影響しません。

`node tools/verify_pioneer_resident_life.mjs` で散策・会話候補・PC/タッチの操作を確認できます。既存の応急処置 **E** はそのままです。
