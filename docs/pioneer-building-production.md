# 開拓者の町：建物の個別制作台帳

「建物確認」タブは既存の23棟を配置ID単位で表示する。役割、区画、寸法、改良状態を確認できる。ゲーム内のデバッグメニューからも同じ一覧を開ける。図鑑の表示件数と、専用3Dの完成棟数は別。建物への出入り以外のゲーム機能は今回変更しない。

| 配置ID | 名称 | コンセプト | 編集用原本 | ゲーム用 | 入口・状態 |
| --- | --- | --- | --- | --- | --- |
| repair | 整備工房 | repair/concept-original.png | repair/repair-master.blend（14,960 Tris） | town-buildings/repair.glb（5,764 Tris） | 草原・開拓者の町 x112.28/z405、東向きの赤い半開きシャッターから車両整備室へ。衝突・出口経路を検査し本編に反映。 |
| clinic | 診療所 | clinic/concept-bandage.png | clinic/clinic-master.blend（24,188 Tris） | town-buildings/clinic.glb（8,300 Tris） | 石の3連アーチ、包帯をあしらった青緑の看板、軒下の待合と通行できる中央入口。診療・回復機能は追加しない。 |
| forge | 鍛冶工房 | forge/concept-original.png | forge/forge-master.blend（16,612 Tris） | town-buildings/forge.glb（6,268 Tris） | 石の高い煙突、赤錆の片流れ屋根、薪小屋と金床、奥まで歩ける仕事場。既存のゲームメニューは従来どおり。 |
| market | 市場 | market/concept-original.png | market/market-master.blend（19,730 Tris） | town-buildings/market.glb（8,656 Tris） | ひさしを左右で変え、天秤付きの商いの台を4つ配置。中央の屋根付き通路は前後に抜けられる。売買機能や住人の挙動は変更しない。 |
| radio | 無線局 | radio/concept-original.png | radio/radio-master.blend（16,428 Tris） | town-buildings/radio.glb（5,748 Tris） | 石の塔、格子アンテナ、右屋根のパラボラ、通行できる玄関ポーチ。中央の既存中継塔、サービスドアや無線のゲーム機能は変更しない。 |
| outfit | 遠征装備店 | outfit/concept-original.png | outfit/outfit-master.blend（13,636 Tris） | town-buildings/outfit.glb（6,264 Tris） | 大小の切妻、オリーブ色の布ひさし、背負い袋の木製看板。ひさしの右に寝具や遠征箱を並べた棚、左に歩いて入れるくぼみ。売買や住人の挙動は変更しない。 |

## 1棟ずつ行う工程

1. 現在の用途、入口、隣接道路を見て、GPT Imageでその建物専用のコンセプト画を作る。外形・構造の違いで用途を読めるようにする。
2. コンセプトの構造に従って編集用3D原本を制作。地面中央原点、+Zが正面、m単位。質感は埋め込んだPBR画像と材質で作る。現物を見ながら近距離ポリゴンを抑え、装飾の一部を原本だけにする。遠距離候補も保存。
3. 本編が使う実際の低ポリモデルを「建物確認」に載せる。コンセプト画と別に実モデル比較用レンダーを出す。WebGL可なら3Dを回転・拡大、不可なら実モデル撮影画像を表示する。
4. 台帳とmanifestを更新。開口部をふさがないこと、建物をすり抜けず外周の道路と住人の通行が維持されることを検証。本編、上空図、セーブを照合。未確認の動作は明記する。

本編は `pioneerBespokeBuildings` に載る配置IDをGLBに差し替える。ネットワーク失敗・読み込み中は同じ外形の簡易形状を保持する。大元の当たり判定は `src/world/pioneer-town.js` から共有し、モデルの二重当たり判定は持たない。上空図は読み込み不要の簡易形状で生成。試作GLB（2,512 Tris）と原寸デザインは非配信の制作バックアップに保管する。実行時は外部CDNに接続しない。

整備工房を再生成：`blender -b -t 6 -P tools/town/repair.py -- OUTPUT_DIR --render`。
診療所を再生成：`blender -b -t 6 -P tools/town/clinic.py -- OUTPUT_DIR --render`。原本・遠距離試作（4,668 Tris）を非配信で保持。

鍛冶工房を再生成：`blender -b -t 6 -P tools/town/forge.py -- OUTPUT_DIR --render`。遠距離試作は2,340 Tris。

配信用 `asset_sources/town-buildings/` は、モデルとWebPとmanifestを制作バックアップの `runtime/` から復元する。`node tools/copy_town_buildings.mjs` で三角形、画像、ファイル名、登録IDを検査。

開発ワークスペースの「ユニット確認」は LOD0〜2 に本編と全く同じファイルを使用する。高精細とテクスチャは引き続き従来と同じ。単体のユニット比較ビルドは引き続き `preview-models/` のみで完結。検証は `python tools/verify_grassland_assets.py dist-workspace [previous-dist]`。

市場を再生成：`blender -b -t 6 -P tools/town/market.py -- OUTPUT_DIR --render`。遠距離試作は4,486 Tris。布の両面表示を使い、布を細かく閉じるのは原本だけ。

無線局を再生成：`blender -b -t 6 -P tools/town/radio.py -- OUTPUT_DIR --render`。遠距離試作は3,424 Tris。

遠征装備店を再生成：`blender -b -t 6 -P tools/town/outfit.py -- OUTPUT_DIR --render`。遠距離試作は2,580 Tris。
