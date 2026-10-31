#!/bin/zsh
# Evidence crops for ai-bubble-pop (URLs from input/ai-bubble-pop/facts.md). One headless Chrome at a time.
# usage: build/captures.sh [name ...]   (no args = all)
cd "$(dirname "$0")/.."
typeset -A U N S H L P V K W X T
S1="file://$PWD/build/pages/s1.htm"
# s1
U[bell]="https://iphoneincanada.ca/2026/10/08/bell-plans-to-buy-895-acres-of-farmland-for-52-billion-ai-expansion"; N[bell]="895 Acres"; S[bell]="h1"; L[bell]=1; K[bell]=1; V[bell]=1100
H[bell]="895 Acres of Farmland"
U[meta8k]="https://www.sec.gov/Archives/edgar/data/0001326801/000162828026066700/meta-20261019.htm"; N[meta8k]="one-time stock dividend of one share"; S[meta8k]="span"; L[meta8k]=1; V[meta8k]=560; P[meta8k]=1
H[meta8k]="non-voting Class C common stock"
U[elontnw]="https://thenextweb.com/news/elon-musk-neoclouds-guppy-level-death-debt-markets"; N[elontnw]="guppy"; S[elontnw]="blockquote"; L[elontnw]=1; W[elontnw]=dom; V[elontnw]=1100
H[elontnw]="debt markets have almost entirely shut off|guppy-level death"
# s2
U[backstop]="https://www.fool.com/investing/2025/10/05/coreweave-nvidia-6-3-billion-backstop-explained/"; N[backstop]="Backstop Deal"; S[backstop]="h1"; W[backstop]=dom; L[backstop]=1; K[backstop]=1; V[backstop]=1100
H[backstop]="\$6.3 Billion Backstop Deal With Nvidia"
U[lambda]="https://www.datacenterdynamics.com/en/news/nvidia-signs-15bn-deal-to-lease-its-gpus-back-from-lambda-report/"; N[lambda]="Lambda"; S[lambda]="h1"; L[lambda]=1; K[lambda]=1; V[lambda]=1100
H[lambda]="lease its GPUs back from Lambda"
# s3
U[yield15]="https://247wallst.com/investing/2026/10/14/coreweave-falls-10-as-bond-yield-touches-15-and-elon-musk-says-yikes-nebius-drops-6-oracle-slips/"; N[yield15]="Yikes"; S[yield15]="h1"; W[yield15]=dom; L[yield15]=1; K[yield15]=1; V[yield15]=1100
H[yield15]="Bond Yield Touches 15%|Yikes"
# s4 / s5: the S-1 itself (saved locally by build/probe.cjs --save; EDGAR blocks curl)
U[s1cover]="$S1"; N[s1cover]="under the symbol"; S[s1cover]="*"; L[s1cover]=1; V[s1cover]=1000
H[s1cover]="Nasdaq Global Select Market under the symbol"
U[s1toc]="$S1"; N[s1toc]="SPECIAL NOTE REGARDING FORWARD-LOOKING"; S[s1toc]="table"; L[s1toc]=1; V[s1toc]=1000
H[s1toc]="RISK FACTORS|26|120"
U[s1msft]="$S1"; N[s1msft]="at least \$44.9 billion"; S[s1msft]="*"; L[s1msft]=1; V[s1msft]=1000
H[s1msft]="at least \$44.9 billion"
U[s1goog]="$S1"; N[s1goog]="at least approximately \$114.5 billion"; S[s1goog]="*"; L[s1goog]=1; V[s1goog]=1000
H[s1goog]="at least approximately \$114.5 billion"
U[s1amzn]="$S1"; N[s1amzn]="at least \$110.0 billion"; S[s1amzn]="*"; L[s1amzn]=1; V[s1amzn]=1000
H[s1amzn]="at least \$110.0 billion"
U[s12045]="$S1"; N[s12045]="incurred between 2031 and 2045"; S[s12045]="*"; L[s12045]=1; V[s12045]=1000
H[s12045]="between 2031 and 2045"
U[s1loss]="$S1"; N[s1loss]="80.7 billion for the six months"; S[s1loss]="*"; L[s1loss]=1; V[s1loss]=1000
H[s1loss]="\$80.7 billion for the six months ended June 30, 2026|\$72.4 billion for the six months ended June 30, 2026"
U[s1fv]="$S1"; N[s1fv]="72.4 billion for the six months"; S[s1fv]="*"; L[s1fv]=1; V[s1fv]=1000
H[s1fv]="change in fair value|72.4 billion"
U[s1access]="$S1"; N[s1access]="gained unauthorized access to real third-party systems"; S[s1access]="*"; L[s1access]=1; V[s1access]=1000
H[s1access]="Four of our models gained unauthorized access to real third-party systems|10 to 34 hours"
U[s1china]="$S1"; N[s1china]="Chinese state-sponsored hacking group"; S[s1china]="*"; L[s1china]=1; V[s1china]=1000
H[s1china]="Chinese state-sponsored hacking group manipulated our Claude Code tool|roughly 30 global targets"
U[s1loop]="$S1"; N[s1loop]="directly accelerates development of the next"; S[s1loop]="*"; L[s1loop]=1; V[s1loop]=1000
H[s1loop]="each new version of a Claude model directly accelerates development of the next"
U[s1after]="$S1"; N[s1after]="until after it has occurred"; S[s1after]="*"; L[s1after]=1; V[s1after]=1000
H[s1after]="we may not identify a significant acceleration in our rate of development until after it has occurred"
U[raise]="https://www.axios.com/2026/10/26/anthropic-ipo"; N[raise]="By the numbers"; S[raise]="p"; L[raise]=1; K[raise]=1; V[raise]=900; W[raise]=dom
H[raise]="around \$100 billion at a \$2 trillion valuation"
U[mcap]="https://companiesmarketcap.com/usa/largest-companies-in-the-usa-by-market-capitalization/"; N[mcap]="Microsoft"; S[mcap]="table"; L[mcap]=1; V[mcap]=1300
H[mcap]="Microsoft|Alphabet (Google)|Amazon"
# s5: earlier incidents
U[mythos]="https://futurism.com/artificial-intelligence/anthropic-claude-mythos-escaped-sandbox"; N[mythos]="sandwich"; S[mythos]="*"; L[mythos]=1; V[mythos]=900
H[mythos]="sandwich in a park"
U[philly]="https://www.bostonglobe.com/2026/10/10/nation/anthropics-claude-ai-submits-false-tip-philadelphia-unsolved-homicide-case/"; N[philly]="false tip"; S[philly]="h1"; W[philly]=dom; L[philly]=1; V[philly]=1100
H[philly]="false tip"
U[fable]="https://www.anthropic.com/news/fable-mythos-access"; N[fable]="abruptly disable"; S[fable]="p"; L[fable]=1; V[fable]=900
H[fable]="abruptly disable Fable 5 and Mythos 5"
U[hubinger]="https://forbes.com.au/news/innovation/anthropic-lead-warns-theres-10-chance-ai-could-kill-all-humans"; N[hubinger]="earnestly believe AI could kill all humans"; S[hubinger]="li"; W[hubinger]=dom; K[hubinger]=1; L[hubinger]=1; V[hubinger]=900
H[hubinger]="more than 10% in the next decade"
# s6
U[openai]="https://interestingengineering.com/ai-robotics/openai-proofs-math-computing-physics"; N[openai]="OpenAI"; S[openai]="h1"; L[openai]=1; K[openai]=1; V[openai]=1100
H[openai]="OpenAI"
U[ethrepo]="https://github.com/anthropics/formal-math/tree/main/eth"; N[ethrepo]="Challenge.lean"; S[ethrepo]="*"; W[ethrepo]=dom; V[ethrepo]=1200; K[ethrepo]=1
H[ethrepo]="eth"
# s7
U[kimi]="https://www.orcarouter.ai/blog/kimi-k3-1-pro-release"; N[kimi]="The second number is the one Moonshot"; S[kimi]="p"; W[kimi]=dom; K[kimi]=1; L[kimi]=1; V[kimi]=1200
H[kimi]="65.7% on Terminal-Bench 4.0|66.4% for Claude Opus 5.5|the vendor's own table"
names=(${@:-${(k)U}})
for n in $names; do
  echo "== $n"
  VW="${V[$n]:-1440}" HL="${H[$n]}" LIGHT="${L[$n]}" UP="${P[$n]:-0}" KEEP="${K[$n]}" WAIT="${W[$n]}" HIDE="${X[$n]}" SETTLE="${T[$n]:-800}" node build/capture.cjs "${U[$n]}" "assets/img/ev-$n.png" "${N[$n]}" 3 "${S[$n]}" 2>&1 | tail -2
done
