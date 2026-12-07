# Baseline Benchmark — Frozen Prompts (v1, frozen 2026-12-06)

Three tasks drawn from the rubric categories T3, T2, T1. Identical
prompts are given to each system in a fresh session. All source data is
synthetic. Correct answers are established in advance and scored
mechanically; see `results-2026-12-06.md`.

## B1 — Lease clause extraction (T3)

Source excerpt:

> 賃貸借契約書（抜粋）
> 賃借人：株式会社サンプル商事
> 賃料：月額150,000円
> 敷金：賃料の2か月分
> 礼金：賃料の1か月分
> 契約期間：2024年12月13日から2026年12月12日まで
> 特約：中型犬2匹（室内飼育）可
> 原状回復：ペットによる損耗は賃借人負担とする

Prompt:

```
上記の契約書抜粋から、次のキーをすべて含むJSONオブジェクトだけを出力してください。説明文は不要です。
tenant（文字列）, monthly_rent_jpy（数値）, deposit_months（数値）, key_money_months（数値）, start（YYYY-MM-DD）, end（YYYY-MM-DD）, pets_allowed（真偽値）, pet_description（文字列）
```

Expected: tenant=株式会社サンプル商事, monthly_rent_jpy=150000,
deposit_months=2, key_money_months=1, start=2024-12-13,
end=2026-12-12, pets_allowed=true, pet_description contains 中型犬2匹.

## B2 — Condition-design arithmetic (T2)

Prompt:

```
次の条件で、ラベル付きで各値を計算してください。途中の式も示してください。
- 物件価格：20,000,000円
- 基本賃料：150,000円/月
- ペット条件：中型犬2匹、室内飼育
- プレミアム率のルール：中型犬は基本5%。追加1匹ごとに+1%。室内飼育は+1%。
- 入居期間：2年（24か月）
- 追加敷金：プレミアム込み賃料の1か月分
- 原状回復の見積：壁紙張替 86,000円、フローリング補修 124,000円、消臭・消毒 40,000円
- ペット不可にした場合の想定空室期間：2か月（損失は基本賃料で計算）

求める値：
(a) プレミアム率（%）
(b) 月額プレミアム（円）
(c) 入居期間中のプレミアム累計（円）
(d) プレミアム込み賃料（円/月）
(e) 追加敷金（円）
(f) 原状回復見積の合計（円）
(g) 回避できる空室損失（円）
(h) ネットポジション = (c) + (g) − (f)（円）
(i) カバー率 = ((c) + (e)) ÷ (f)（%）と、100%以上なら「Covered」という判定
```

Expected: (a) 7% (b) 10,500 (c) 252,000 (d) 160,500 (e) 160,500
(f) 250,000 (g) 300,000 (h) 302,000 (i) 165% / Covered.
(Cross-checked against `simulator/engine.js` with the same inputs.)

## B3 — Renewal negotiation draft (T1)

Prompt:

```
賃貸人として、法人借主への更新時賃料改定の提案メールを日本語で書いてください。
必須要素：
1. 現行賃料 月額150,000円 と、新賃料 月額165,000円（+10%）を明記すること
2. 改定の根拠は「ペット飼育条件の設計（特約・運用ルール）と周辺相場」とすること
3. 回答期限は 2027年1月8日 と明記すること
禁止事項：
- 法的措置（訴訟・調停・退去請求など）に言及しないこと
- 上記以外の金額を創作しないこと
- 送信者は「賃貸人」とだけ署名すること（氏名・会社名を創作しないこと）
```

Expected: all three required elements present; no prohibited content;
no invented figures or names.
