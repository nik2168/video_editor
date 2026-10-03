# Code Nik video workspace: Python tooling (uv) for TTS, voice cloning and the playground.
# Make can't take --flags, so options are VAR=value:
#   make clone VOICE=elevenlabs MODEL=qwen TEXT="Hello there."

SHELL := /bin/bash
UV    ?= uv
PORT  ?= 8000

VOICE     ?= elevenlabs
MODEL     ?= chatterbox
TEXT      ?=
TEXT_FILE ?=
TEMP      ?=
NAME      ?=
SEED      ?=
PLAY      ?=

HF_MODELS := \
	mlx-community/chatterbox-turbo-fp16 \
	mlx-community/S3TokenizerV2 \
	mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16 \
	mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16
HF_CACHE := $(HOME)/.cache/huggingface/hub

.DEFAULT_GOAL := help
.PHONY: help setup playground stop-playground clone voices models enhance-setup

help: ## Show the commands
	@echo "Usage: make <target> [VAR=value ...]"
	@echo
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'
	@echo
	@echo "clone options: VOICE=<name in voices/ | audio/video file>  MODEL=chatterbox|qwen"
	@echo "               TEXT=\"...\" | TEXT_FILE=path  TEMP=0.8  NAME=<library name>  SEED=1  PLAY=1"
	@echo "examples:"
	@echo "  make clone VOICE=elevenlabs MODEL=qwen TEXT=\"Claude Code just got mods.\" PLAY=1"
	@echo "  make clone VOICE=~/Downloads/someone.mp4 MODEL=chatterbox TEXT_FILE=input/x/script.txt"

setup: ## Create/refresh the uv env (.venv) and check the models are downloaded
	$(UV) sync
	@missing=0; for m in $(HF_MODELS); do \
	  d="$(HF_CACHE)/models--$${m//\//--}"; \
	  if [ -d "$$d/snapshots" ] && [ -n "$$(find -L "$$d/snapshots" -name '*.safetensors' -size +1k -print -quit)" ]; then \
	    echo "  ok       $$m"; else echo "  missing  $$m"; missing=1; fi; done; \
	for f in tools/kokoro/kokoro-v1.0.onnx tools/kokoro/voices-v1.0.bin; do \
	  if [ -s "$$f" ]; then echo "  ok       $$f"; else echo "  missing  $$f"; missing=1; fi; done; \
	if [ $$missing = 1 ]; then echo "Run 'make models' to download what is missing."; fi

playground: stop-playground ## Start the TTS playground (http://127.0.0.1:8000, PORT=... to change)
	@(sleep 3 && open "http://127.0.0.1:$(PORT)") >/dev/null 2>&1 &
	TTS_PORT=$(PORT) $(UV) run python tools/tts-playground/server.py

stop-playground: ## Stop a playground left running on PORT
	@pids=$$(lsof -tiTCP:$(PORT) -sTCP:LISTEN 2>/dev/null); \
	if [ -n "$$pids" ]; then echo "stopping old server on :$(PORT) ($$pids)"; kill $$pids; sleep 1; fi

clone: ## Clone VOICE with MODEL and speak TEXT -> output/voice-tests/
	$(UV) run tools/voice/clone.py "$(VOICE)" --model $(MODEL) \
	  $(if $(TEXT),--text "$(TEXT)") $(if $(TEXT_FILE),--text-file "$(TEXT_FILE)") \
	  $(if $(TEMP),--temp $(TEMP)) $(if $(NAME),--name "$(NAME)") $(if $(SEED),--seed $(SEED)) \
	  $(if $(PLAY),--play)

voices: ## List the voice library (voices/)
	@for w in voices/*.wav; do \
	  n=$$(basename "$$w" .wav); d=$$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$$w"); \
	  t=$$( [ -s "voices/$$n.txt" ] && echo "transcript" || echo "no transcript"); \
	  printf "  %-24s %5.1fs  %s\n" "$$n" "$$d" "$$t"; done

models: ## Download any missing TTS model (Hugging Face + Kokoro)
	@for m in $(HF_MODELS); do \
	  d="$(HF_CACHE)/models--$${m//\//--}"; \
	  if [ -z "$$(find -L "$$d/snapshots" -name '*.safetensors' -size +1k -print -quit 2>/dev/null)" ]; then \
	    echo "downloading $$m"; $(UV) run hf download "$$m"; fi; done
	@mkdir -p tools/kokoro
	@[ -s tools/kokoro/kokoro-v1.0.onnx ] || curl -L -o tools/kokoro/kokoro-v1.0.onnx \
	  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
	@[ -s tools/kokoro/voices-v1.0.bin ] || curl -L -o tools/kokoro/voices-v1.0.bin \
	  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
	@echo "all models present"

enhance-setup: ## One-time install of Resemble Enhance for voice-clean.sh --enhance
	tools/enhance-setup.sh
