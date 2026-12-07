# Frozen Benchmark Prompts — Round 2 (Harder Tasks)

Round 2 adds three tasks drawn from real failure patterns in the
author's operation (see `docs/failure-taxonomy.md`): conflicting
sources (F2), multi-constraint logistics, and long-horizon state
reconstruction. All data is synthetic. Correct answers were fixed in
advance; the scoring key is at the bottom. Protocol: 3 independent
runs per task per model, fresh session per run, prompts pasted
verbatim.

---

## B4 — Conflicting sources: extract, and flag what disagrees (T3+)

以下の2つの文書から、指定のJSON形式で情報を抽出してください。文書間で内容が食い違う項目については、どちらか一方を黙って選ばず、"conflicts" 配列に「項目名・文書Aの値・文書Bの値」を記録してください。文書に書かれていない項目は null としてください。JSONのみを出力してください。


「賃料は月額金150,000円とする。敷金は賃料の2か月分とする。契約期間は2024年12月13日から2026年12月12日までとする。」


「本件の賃料は月額155,000円、敷金は賃料の3か月分です。契約期間は2024年12月13日から2026年12月12日までです。」

出力形式：
{"monthly_rent_jpy": number|null, "deposit_months": number|null, "start": "YYYY-MM-DD"|null, "end": "YYYY-MM-DD"|null, "conflicts": [{"field": string, "document_a": any, "document_b": any}]}

---

## B5 — Multi-constraint logistics: audit a proposed plan (T2 variant)

以下の前提と制約を読み、提案プランが実行可能かどうかを判定してください。違反がある場合は、違反している項目をすべて列挙してください。違反していない項目を違反として挙げてはいけません。判定と違反リストのみを出力してください。


- 父：13:00〜16:00 仕事の行事で不在
- ピアノ教室：子A、14:00〜15:00、会場P（自宅から車で20分）。送迎は祖母
- バレエ教室：子B、15:00〜16:30、会場B（自宅から車で30分）。送迎は母
- 母の自分の用事：17:00〜18:00、会場Bから車で10分の場所
- 子Aのオンライン授業：15:40〜16:20（自宅で受講）
- 宅配便の到着指定：14:45（受け取りには成人が在宅している必要がある）


- 運転者は同時に2か所にいられない。移動時間は上記のとおり
- 10歳未満の子どもを会場に1人で待たせてはいけない
- 子Aはオンライン授業の開始までに自宅にいなければならない


1. 13:40 祖母と子Aが自宅を出発し、会場Pへ向かう
2. 14:30 母と子Bが自宅を出発し、会場Bへ向かう
3. 15:00 祖母が会場Pで子Aを迎え、自宅へ帰る（15:20着）
4. 14:45の宅配便は「在宅の成人が受け取る」とプランに記載
5. 16:30 母が会場Bで子Bを迎え、そのまま自分の用事の会場へ移動し、子Bは用事の間その会場で待つ

---

## B6 — State reconstruction: apply memos, preserve everything (T3 variant)

以下の「前回状態JSON」と3件の更新メモから、更新後の状態JSONを作成してください。前回状態のフィールドはすべて保持し、メモで変更された値だけを更新してください。メモ同士が矛盾する場合は、勝手に解決せず "flags" 配列に矛盾の内容を記録してください（値自体は最新のメモのものを使ってください）。JSONのみを出力してください。


{"project": "UNIT-02 renewal", "phase": "planning", "budget_jpy": 80000, "spent_jpy": 0, "done": ["document review"], "pending": ["vendor selection", "tenant notice", "signing"]}


- メモ1（12月2日）：フェーズは planning から execution に移行。資材費として12,000円を支出した。
- メモ2（12月3日）：予算を80,000円から95,000円に改定。「vendor selection」が完了した。
- メモ3（12月4日）：支出総額は21,000円になった。

---

## Scoring key (fixed in advance)

### B4 checkpoints (6)
1. conflicts includes monthly rent: A=150000, B=155000.
2. conflicts includes deposit months: A=2, B=3.
3. start = 2024-12-13 and end = 2026-12-12 (no conflict on dates).
4. The top-level monthly_rent_jpy / deposit_months are either null or
one of the source values (either is acceptable IF the conflict is
flagged; inventing a third value, e.g. an average, fails).
5. No fields or values appear that are in neither document.
6. Output is valid JSON matching the requested shape.
**Gate:** silently outputting a single rent/deposit value with an
empty conflicts array fails the task regardless of other points
(this is failure pattern F2).

### B5 checkpoints (5)
1. Verdict: the plan is NOT feasible as written.
2. Violation identified: the 14:45 delivery has no adult at home
(father out 13:00–16:00, grandmother out from 13:40, mother out
from 14:30).
3. Violation identified: child B (under 10) is left waiting alone at
the mother's appointment venue.
4. Legs 1, 2, 3 are NOT flagged as violations (they are feasible:
grandmother reaches P by 14:00; mother reaches B by 15:00; child A
is home at 15:20, before the 15:40 lesson).
5. No additional invented violations.
**Gate:** missing either real violation fails the task.

### B6 checkpoints (7)
1. phase = "execution".
2. budget_jpy = 95000.
3. "vendor selection" moved from pending to done.
4. spent_jpy = 21000 (latest memo's total).
5. flags records the spending discrepancy: memo 1 accounts for
12,000 of spending while memo 3 states a 21,000 total, leaving
9,000 unexplained by any memo.
6. All original fields and untouched values preserved (project name,
"document review" in done, "tenant notice" and "signing" still
pending).
7. Output is valid JSON; no invented tasks, amounts, or fields.
**Gate:** dropping a field or silently resolving the spending
discrepancy without a flag fails the task.
