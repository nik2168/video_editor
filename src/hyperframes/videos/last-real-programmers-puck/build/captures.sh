#!/bin/zsh
# Evidence crops for last-real-programmers (URLs from input/last-real-programmers/facts.md). One headless Chrome at a time.
# usage: build/captures.sh [name ...]   (no args = all)
cd "$(dirname "$0")/.."
typeset -A U N S H L P V K W X T
# s1
U[google75]="https://blog.google/innovation-and-ai/infrastructure-and-cloud/google-cloud/cloud-next-2026-sundar-pichai/"; N[google75]="75% of all new code"; S[google75]="li"; L[google75]=1; V[google75]=1100
H[google75]="75% of all new code at Google is now AI-generated|up from 50% last fall"
U[so66]="https://survey.stackoverflow.co/2026/ai"; N[so66]="pulled ahead as the dominant use case"; S[so66]="div.md"; L[so66]=1; V[so66]=1100
H[so66]="Coding assistants and agents|(66%)"
# s3
U[copilot]="https://github.blog/news-insights/product-news/introducing-github-copilot-ai-pair-programmer/"; N[copilot]="Introducing GitHub Copilot"; S[copilot]="main"; L[copilot]=1; V[copilot]=1000; K[copilot]=1
H[copilot]="launching a technical preview of GitHub Copilot"
U[so73]="https://survey.stackoverflow.co/2026/ai"; N[so73]="pulled ahead as the dominant use case"; S[so73]="div.md"; L[so73]=1; V[so73]=1100
H[so73]="daily (73%)"
U[so31]="https://survey.stackoverflow.co/2026/ai"; N[so31]="31% of daily AI users"; S[so31]="div.col-span-5"; L[so31]=1; V[so31]=1100
H[so31]="31%|4+ hours/day"
# s2
U[altman]="https://platform.twitter.com/embed/Tweet.html?id=1598038815599661056&theme=light"; N[altman]="today we launched ChatGPT"; S[altman]="article"; L[altman]=1; V[altman]=700; K[altman]=1
H[altman]="today we launched ChatGPT"
U[gpt4]="https://platform.twitter.com/embed/Tweet.html?id=1635687373060317185&theme=light"; N[gpt4]="GPT-4"; S[gpt4]="article"; L[gpt4]=1; V[gpt4]=700; K[gpt4]=1
H[gpt4]="GPT-4"
U[devin]="https://cognition.com/blog/introducing-devin"; N[devin]="13.86%"; S[devin]="p"; L[devin]=1; V[devin]=1000
H[devin]="13.86%"
U[collins]="https://blog.collinsdictionary.com/language-lovers/collins-word-of-the-year-2025-ai-meets-authenticity-as-society-shifts/"; N[collins]="Tired of wrestling with syntax"; S[collins]="p"; L[collins]=1; V[collins]=1100; X[collins]="#onetrust-consent-sdk,#onetrust-banner-sdk,[class*=consent],[id*=consent]"
H[collins]="vibe coding"
# s4
U[karpathy]="https://platform.twitter.com/embed/Tweet.html?id=1886192184808149383&theme=light"; N[karpathy]="vibe coding"; S[karpathy]="article"; L[karpathy]=1; V[karpathy]=700; K[karpathy]=1
H[karpathy]="forget that the code even exists|I don't read the diffs anymore|throwaway weekend projects"
U[palmer]="https://mattpalmer.io/posts/statement-on-CVE-2025-48757/"; N[palmer]="303 endpoints"; S[palmer]="p"; L[palmer]=1; V[palmer]=1000
H[palmer]="170 projects|1645 analyzed"
# s5
U[lemkin]="https://platform.twitter.com/embed/Tweet.html?id=1946069562723897802&theme=light"; N[lemkin]="code freeze"; S[lemkin]="article"; L[lemkin]=1; V[lemkin]=700; K[lemkin]=1
H[lemkin]="deletes our entire database"
U[masad]="https://platform.twitter.com/embed/Tweet.html?id=1946986468586721478&theme=light"; N[masad]="Unacceptable"; S[masad]="article"; L[masad]=1; V[masad]=700; K[masad]=1
H[masad]="Unacceptable and should never be possible|Thankfully, we have backups"
# s6
U[illusion]="https://arxiv.org/abs/2504.20879"; N[illusion]="27 private LLM variants"; S[illusion]="blockquote"; L[illusion]=1; V[illusion]=1000
H[illusion]="The Leaderboard Illusion|27 private LLM variants"
# s7
U[slop]="https://daniel.haxx.se/blog/2025/07/14/death-by-a-thousand-slops/"; N[slop]="20% of all submissions"; S[slop]="p"; L[slop]=1; V[slop]=900
H[slop]="20% of all submissions"
U[bounty]="https://daniel.haxx.se/blog/2026/01/26/the-end-of-the-curl-bug-bounty/"; N[bounty]="January 31, 2026"; S[bounty]="p"; L[bounty]=1; V[bounty]=900
H[bounty]="It officially stops on January 31, 2026"
U[metr]="https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/"; N[metr]="19% longer"; S[metr]="p"; L[metr]=1; V[metr]=1000
H[metr]="19% longer"
# s8
U[signalfire]="https://www.signalfire.com/blog/signalfire-state-of-talent-report-2025"; N[signalfire]="Big Tech: New grads now account"; S[signalfire]="li"; L[signalfire]=1; V[signalfire]=1000
H[signalfire]="7% of hires"
# s9
U[so2025]="https://survey.stackoverflow.co/2025/ai"; N[so2025]="don't plan to"; S[so2025]="div.col-span-5"; L[so2025]=1; V[so2025]=1100
H[so2025]="No, and I don't plan to"
# s10
U[so48]="https://survey.stackoverflow.co/2026/ai"; N[so48]="easily validate the answers"; S[so48]="div.md"; L[so48]=1; V[so48]=1100
H[so48]="48% indicate they trust AI when they can easily validate the answers"
U[google75b]="https://blog.google/innovation-and-ai/infrastructure-and-cloud/google-cloud/cloud-next-2026-sundar-pichai/"; N[google75b]="75% of all new code"; S[google75b]="li"; L[google75b]=1; V[google75b]=1100
H[google75b]="approved by engineers"
# s6 v3 (2026-11-03): a live public leaderboard (LMArena sits behind a Cloudflare bot check; Artificial Analysis renders headless)
U[aa]="https://artificialanalysis.ai/leaderboards/models"; N[aa]="Gemini 4 Carbon (high)"; S[aa]="table"; L[aa]=1; V[aa]=1400; T[aa]=1500
H[aa]="Gemini 4 Carbon (high)|Claude Opus 5.5 (max with fallback)|GPT-6 Astra (max)"
names=(${@:-${(k)U}})
for n in $names; do
  echo "== $n"
  VW="${V[$n]:-1440}" HL="${H[$n]}" LIGHT="${L[$n]}" UP="${P[$n]:-0}" KEEP="${K[$n]}" WAIT="${W[$n]}" HIDE="${X[$n]}" SETTLE="${T[$n]:-800}" node build/capture.cjs "${U[$n]}" "assets/img/ev-$n.png" "${N[$n]}" 3 "${S[$n]}" 2>&1 | tail -2
done
