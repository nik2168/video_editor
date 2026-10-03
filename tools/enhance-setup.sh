#!/usr/bin/env bash
# One-time setup for `tools/voice-clean.sh --enhance`: Resemble Enhance (MIT) in tools/.venv-enhance.
# Needs uv (brew install uv). Downloads PyTorch (~1 GB) and the 713 MB model weights from Hugging Face
# directly (the package's own downloader needs git-lfs).
set -euo pipefail
TOOLS="$(cd "$(dirname "$0")" && pwd)"
VENV="$TOOLS/.venv-enhance"
[[ -x "$VENV/bin/python" ]] || uv venv -p 3.11 "$VENV"
VIRTUAL_ENV="$VENV" uv pip install resemble-enhance
REPO="$("$VENV/bin/python" -c 'import resemble_enhance,os;print(os.path.join(os.path.dirname(resemble_enhance.__file__),"model_repo"))')"
if [[ ! -d "$REPO/.git" ]]; then
  GIT_LFS_SKIP_SMUDGE=1 git clone https://huggingface.co/ResembleAI/resemble-enhance "$REPO"
fi
W="$REPO/enhancer_stage2/ds/G/default/mp_rank_00_model_states.pt"
if [[ $(wc -c < "$W") -lt 1000000 ]]; then
  curl -L -o "$W" "https://huggingface.co/ResembleAI/resemble-enhance/resolve/main/enhancer_stage2/ds/G/default/mp_rank_00_model_states.pt"
fi
echo "ready: $VENV/bin/resemble-enhance"
