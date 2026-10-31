#!/bin/zsh
# Evidence crops for tech-job-2027 (URLs from input/tech-job-2027/facts.md). One headless Chrome at a time.
# usage: build/captures.sh [name ...]   (no args = all)
cd "$(dirname "$0")/.."
typeset -A U N S H L P V K W X T
HN="https://news.ycombinator.com/item?id=49922569"
# s1
U[msblog]="https://blogs.microsoft.com/blog/2026/10/26/introducing-a-voluntary-exit-offer/"; N[msblog]="Introducing a Voluntary Exit Offer"; S[msblog]="h1"; L[msblog]=1; P[msblog]=1; K[msblog]=1; V[msblog]=1100
H[msblog]="Introducing a Voluntary Exit Offer"
U[tc]="https://techcrunch.com/2026/10/26/microsoft-offers-buyouts-to-around-60000-employees-reports-say/"; N[tc]="around 60,000 employees, the company confirmed"; S[tc]="p"; L[tc]=1; V[tc]=900
H[tc]="Microsoft is offering buyouts to around 60,000 employees|headcount as of the end of June was 223,000"
U[tchead]="https://techcrunch.com/2026/10/26/microsoft-offers-buyouts-to-around-60000-employees-reports-say/"; N[tchead]="Microsoft offers buyouts to around 60,000 employees"; S[tchead]="h1"; L[tchead]=1; V[tchead]=1100
H[tchead]="Microsoft offers buyouts to around 60,000 employees"
U[ts]="https://www.techspot.com/news/111343-ibm-triple-entry-level-hiring-roles-told-ai.html"; N[ts]="IBM says it will triple"; S[ts]="h1"; L[ts]=1; V[ts]=1000; K[ts]=1; P[ts]=1
H[ts]="triple entry-level hiring"
U[tsrole]="https://www.techspot.com/news/111343-ibm-triple-entry-level-hiring-roles-told-ai.html"; N[tsrole]="less time on routine coding"; S[tsrole]="p"; L[tsrole]=1; V[tsrole]=800
H[tsrole]="less time on routine coding and more time on interacting with customers"
# s2 / s4: the HN thread and real posts
U[hn]="$HN"; N[hn]="Ask HN: Who is hiring? (October 2026)"; S[hn]="table.fatitem"; L[hn]=1; K[hn]=1; V[hn]=1200
H[hn]="Ask HN: Who is hiring? (October 2026)"
U[hnai]="https://news.ycombinator.com/item?id=49930868"; N[hnai]="production code is AI-generated"; S[hnai]="*"; L[hnai]=1; K[hnai]=1; V[hnai]=1000; P[hnai]=1
H[hnai]="~90–95% of production code is AI-generated"; X[hnai]=".hnuser,.age,.navs,.comhead"
U[hnnative]="https://news.ycombinator.com/item?id=49923163"; N[hnnative]="AI native engineering team"; S[hnnative]="*"; L[hnnative]=1; K[hnnative]=1; V[hnnative]=1000; P[hnnative]=1
H[hnnative]="We're an AI native engineering team"; X[hnnative]=".hnuser,.age,.navs,.comhead"
U[hnjr]="https://news.ycombinator.com/item?id=49927692"; N[hnjr]="new grads or junior engineers"; S[hnjr]="*"; L[hnjr]=1; K[hnjr]=1; V[hnjr]=1000; P[hnjr]=1
H[hnjr]="we're particularly interested in new grads or junior engineers"; X[hnjr]=".hnuser,.age,.navs,.comhead"
# s3 / s6
U[simplify]="file://$PWD/build/pages/simplify.html"; N[simplify]="Browse 536"; S[simplify]="article"; L[simplify]=1; V[simplify]=1100
H[simplify]="Browse 536 New Grad Roles|Software Engineering|(308)"
# s4
U[indeed]="https://hiringlab.indeed.com/2026/07/08/ai-and-job-postings-from-destruction-to-creation"; N[indeed]="came from senior roles"; S[indeed]="p"; L[indeed]=1; V[indeed]=800
H[indeed]="71% of the increase in Software Development job postings"
U[pwc]="https://www.pwc.com/gx/en/news-room/press-releases/2026/pwc-2026-ai-jobs-barometer.html"; N[pwc]="seven times more likely"; S[pwc]="p"; L[pwc]=1; V[pwc]=800
H[pwc]="seven times more likely to require traditionally senior-level"
# s5
U[ghbench]="https://www.greenhouse.com/recruiting-benchmarks"; N[ghbench]="per job"; S[ghbench]=".ths_chart_container"; L[ghbench]=1; V[ghbench]=1100
H[ghbench]="116|244"; T[ghbench]=5000
U[gh63]="https://www.greenhouse.com/newsroom/63-of-job-seekers-have-faced-an-ai-interview-most-havent-had-a-good-one-yet"; N[gh63]="have now been interviewed by an AI"; S[gh63]="p"; L[gh63]=1; V[gh63]=800
H[gh63]="have now been interviewed by an AI"
U[canva]="https://www.canva.dev/blog/engineering/yes-you-can-use-ai-in-our-interviews/"; N[canva]="during our technical interviews"; S[canva]="p"; L[canva]=1; V[canva]=800
H[canva]="use AI tools like Copilot, Cursor, and Claude during our technical interviews"
U[wired]="https://www.wired.com/story/meta-ai-job-interview-coding/"; N[wired]="Meta"; S[wired]="h1"; L[wired]=1; V[wired]=1100; W[wired]=dom; K[wired]=1
H[wired]="Meta"
U[anth]="https://www.anthropic.com/candidate-ai-guidance"; N[anth]="no AI assistance unless we indicate otherwise"; S[anth]="*"; L[anth]=1; V[anth]=800
H[anth]="no AI assistance unless we indicate otherwise"
# s6
U[ashby]="https://www.ashbyhq.com/talent-trends-report/reports/referrals"; N[ashby]="7 in 1000"; S[ashby]="*"; L[ashby]=1; V[ashby]=900; P[ashby]=0
H[ashby]="7 in 1000 to 2 in 1000"
U[ashby40]="https://www.ashbyhq.com/talent-trends-report/reports/referrals"; N[ashby40]="40% of referred candidates"; S[ashby40]="*"; L[ashby40]=1; V[ashby40]=900; P[ashby40]=1
H[ashby40]="40% of referred candidates"
names=(${@:-${(k)U}})
for n in $names; do
  echo "== $n"
  VW="${V[$n]:-1440}" HL="${H[$n]}" LIGHT="${L[$n]}" UP="${P[$n]:-0}" KEEP="${K[$n]}" WAIT="${W[$n]}" HIDE="${X[$n]}" SETTLE="${T[$n]:-800}" node build/capture.cjs "${U[$n]}" "assets/img/ev-$n.png" "${N[$n]}" 3 "${S[$n]}" 2>&1 | tail -2
done
