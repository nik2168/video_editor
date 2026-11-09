#!/bin/zsh
# Evidence crops for layoffs-2026 (URLs from input/layoffs-2026/facts.md). One headless Chrome at a time.
# usage: build/captures.sh [name ...]   (no args = all)
cd "$(dirname "$0")/.."
typeset -A U N S H L P V K W X T
# s1 / s2
U[fortune]="https://fortune.com/2026/11/06/canva-layoffs-severance-package-praised-melanie-perkins/"; N[fortune]="1,271 employees, or 22%"; S[fortune]="p"; L[fortune]=1; V[fortune]=1000; P[fortune]=1; W[fortune]=dom; T[fortune]=4000
H[fortune]="1,271 employees, or 22%"
U[fortune2]="https://fortune.com/2026/11/06/canva-layoffs-severance-package-praised-melanie-perkins/"; N[fortune2]="slowed this year for the first time"; S[fortune2]="p"; L[fortune2]=1; V[fortune2]=1000; P[fortune2]=1; W[fortune2]=dom; T[fortune2]=4000
H[fortune2]="slowed this year for the first time in a decade|simplifying layers, consolidating overlapping responsibilities"
U[fortune3]="https://fortune.com/2026/11/06/canva-layoffs-severance-package-praised-melanie-perkins/"; N[fortune3]="at least six months"; S[fortune3]="p"; L[fortune3]=1; V[fortune3]=1000; P[fortune3]=1; W[fortune3]=dom; T[fortune3]=4000
H[fortune3]='six months|12 months|one-on-one coaching|10,000 grants'
U[fortunehead]="https://fortune.com/2026/11/06/canva-layoffs-severance-package-praised-melanie-perkins/"; N[fortunehead]="master"; S[fortunehead]="h1"; L[fortunehead]=1; V[fortunehead]=1100; W[fortunehead]=dom; T[fortunehead]=4000; K[fortunehead]=1
H[fortunehead]="how to handle layoffs"
# s4
U[chall]="https://www.challengergray.com/blog/october-layoffs-at-three-year-low-seasonal-hiring-plans-up-26/"; N[chall]="130,531"; S[chall]="p"; L[chall]=1; V[chall]=1000; P[chall]=1
H[chall]="With 130,531 cuts so far this year, Market/Economic Conditions has overtaken Artificial Intelligence (AI) as the leading reason"
U[challai]="https://www.challengergray.com/blog/october-layoffs-at-three-year-low-seasonal-hiring-plans-up-26/"; N[challai]="121,401"; S[challai]="p"; L[challai]=1; V[challai]=1000; P[challai]=1
H[challai]="AI has been cited in 121,401 job cut announcements so far in 2026, approximately 20% of all cuts"
# s5
U[pmq2]="https://www.peoplematters.in/amp/news/business/indian-it-hiring-in-q2-hcltech-adds-6450-employees-as-wipro-loses-6716-52954"; N[pmq2]="HCLTech"; S[pmq2]="h1"; L[pmq2]=1; V[pmq2]=1000; W[pmq2]=dom; T[pmq2]=2500; K[pmq2]=1
H[pmq2]="HCLTech adds 6,450 employees as Wipro loses 6,716"
U[innodata]="https://www.peoplematters.in/news/strategic-hr/innodata-lays-off-nearly-550-employees-in-india-job-cuts-reported-in-the-philippines-53002"; N[innodata]="nearly 550 employees in India"; S[innodata]="p"; L[innodata]=1; V[innodata]=1000; W[innodata]=dom; T[innodata]=2500
H[innodata]="nearly 550 employees in India"
names=(${@:-${(k)U}})
for n in $names; do
  echo "== $n"
  VW="${V[$n]:-1440}" HL="${H[$n]}" LIGHT="${L[$n]}" UP="${P[$n]:-0}" KEEP="${K[$n]}" WAIT="${W[$n]}" HIDE="${X[$n]}" SETTLE="${T[$n]:-800}" node build/capture.cjs "${U[$n]}" "assets/img/ev-$n.png" "${N[$n]}" 3 "${S[$n]}" 2>&1 | tail -2
done
