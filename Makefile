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

# make upload
SLUG       ?=
TITLE      ?=
THUMB      ?=
PUBLISH_AT ?=
PRIVATE    ?=
LONG       ?=
PLAYLIST   ?=
DRY        ?=
FORCE      ?=
VIDEO_ID   ?=

HF_MODELS := \
	mlx-community/chatterbox-fp16 \
	mlx-community/S3TokenizerV2 \
	mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit \
	mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit
HF_CACHE := $(HOME)/.cache/huggingface/hub

.DEFAULT_GOAL := help
.PHONY: help setup ming-setup playground stop-playground clone voices models upload upload-all fill comment series

help: ## Show the commands
	@echo "Usage: make <target> [VAR=value ...]"
	@echo
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'
	@echo
	@echo "clone options: VOICE=<name in src/assets/voices/ | audio/video file>  MODEL=chatterbox|qwen"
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
	if [ $$missing = 1 ]; then echo "Run 'make models' to download what is missing."; fi

playground: stop-playground ## Start the TTS playground (http://127.0.0.1:8000, PORT=... to change)
	@(sleep 3 && open "http://127.0.0.1:$(PORT)") >/dev/null 2>&1 &
	TTS_PORT=$(PORT) $(UV) run --group youtube python src/tools/tts-playground/server.py

stop-playground: ## Stop a playground left running on PORT
	@pids=$$(lsof -tiTCP:$(PORT) -sTCP:LISTEN 2>/dev/null); \
	if [ -n "$$pids" ]; then echo "stopping old server on :$(PORT) ($$pids)"; kill $$pids; sleep 1; fi

clone: ## Clone VOICE with MODEL and speak TEXT -> output/voice-tests/
	$(UV) run src/tools/voice/clone.py "$(VOICE)" --model $(MODEL) \
	  $(if $(TEXT),--text "$(TEXT)") $(if $(TEXT_FILE),--text-file "$(TEXT_FILE)") \
	  $(if $(TEMP),--temp $(TEMP)) $(if $(NAME),--name "$(NAME)") $(if $(SEED),--seed $(SEED)) \
	  $(if $(PLAY),--play)

voices: ## List the voice library (src/assets/voices/)
	@for w in src/assets/voices/*.wav; do \
	  n=$$(basename "$$w" .wav); d=$$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$$w"); \
	  t=$$( [ -s "src/assets/voices/$$n.txt" ] && echo "transcript" || echo "no transcript"); \
	  printf "  %-24s %5.1fs  %s\n" "$$n" "$$d" "$$t"; done

ming-setup: ## Set up Ming-3.0-tts for the playground (own torch venv in src/tools/ming-tts, ~3 GB weights)
	@[ -d src/tools/ming-tts/repo ] || git clone --depth 1 https://github.com/inclusionAI/Ming-3.0-tts src/tools/ming-tts/repo
	@[ -x src/tools/ming-tts/.venv/bin/python ] || $(UV) venv -q --python 3.10 src/tools/ming-tts/.venv
	VIRTUAL_ENV=src/tools/ming-tts/.venv $(UV) pip install -q -r src/tools/ming-tts/repo/requirements.txt
	src/tools/ming-tts/.venv/bin/hf download inclusionAI/Ming-3.0-tts-0.5b

models: ## Download any missing TTS model (Hugging Face)
	@for m in $(HF_MODELS); do \
	  d="$(HF_CACHE)/models--$${m//\//--}"; \
	  if [ -z "$$(find -L "$$d/snapshots" -name '*.safetensors' -size +1k -print -quit 2>/dev/null)" ]; then \
	    echo "downloading $$m"; $(UV) run hf download "$$m"; fi; done
	@mkdir -p $(HOME)/.cache/kokoro-onnx; \
	for f in kokoro-v1.0.onnx voices-v1.0.bin; do \
	  [ -s "$(HOME)/.cache/kokoro-onnx/$$f" ] || { echo "downloading kokoro $$f"; \
	    curl -L -o "$(HOME)/.cache/kokoro-onnx/$$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$$f"; }; done
	@echo "all models present"

upload: ## Upload output/SLUG to YouTube, scheduled for the next 7:30 PM (TO=yt,fb,ig FB= IG= TITLE= THUMB= PUBLISH_AT= PRIVATE=1 LONG= DRY=1)
	@[ -n "$(SLUG)" ] || { echo "usage: make upload SLUG=<folder in output/> [DRY=1]"; exit 1; }
	$(UV) run --group youtube src/tools/youtube-upload/upload.py "$(SLUG)" \
	  $(if $(TITLE),--title $(TITLE)) $(if $(THUMB),--thumb "$(THUMB)") \
	  $(if $(PUBLISH_AT),--publish-at "$(PUBLISH_AT)") $(if $(PRIVATE),--private) $(if $(LONG),--long "$(LONG)") \
	  $(if $(PLAYLIST),--playlist "$(PLAYLIST)") $(if $(DRY),--dry-run) $(if $(FORCE),--force) \
	  $(if $(TO),--to "$(TO)") $(if $(FB),--fb $(FB)) $(if $(IG),--ig $(IG))

upload-all: ## Upload output/SLUG to YouTube + Facebook (both scheduled) + Instagram (now) (same options as upload)
	@$(MAKE) --no-print-directory upload TO=yt,fb,ig

fill: ## Fill in a video you dragged into Studio, scheduled for the next 7:30 PM (VIDEO_ID= TITLE= THUMB= PUBLISH_AT= PRIVATE=1 LONG= DRY=1)
	@[ -n "$(SLUG)" ] || { echo "usage: make fill SLUG=<folder in output/> [VIDEO_ID=<id>] [DRY=1]"; exit 1; }
	$(UV) run --group youtube src/tools/youtube-upload/upload.py fill "$(SLUG)" \
	  $(if $(VIDEO_ID),--video-id "$(VIDEO_ID)") $(if $(TITLE),--title $(TITLE)) $(if $(THUMB),--thumb "$(THUMB)") \
	  $(if $(PUBLISH_AT),--publish-at "$(PUBLISH_AT)") $(if $(PRIVATE),--private) $(if $(LONG),--long "$(LONG)") \
	  $(if $(PLAYLIST),--playlist "$(PLAYLIST)") $(if $(DRY),--dry-run) $(if $(FORCE),--force)

comment: ## Post the kit's pinned comment on an uploaded, public video (SLUG=)
	@[ -n "$(SLUG)" ] || { echo "usage: make comment SLUG=<folder in output/>"; exit 1; }
	$(UV) run --group youtube src/tools/youtube-upload/upload.py comment "$(SLUG)"

series: ## Sync a series' SEO titles, description links + playlists (NAME=system-design APPLY=1)
	$(UV) run --group youtube src/tools/youtube-upload/series.py $(or $(NAME),system-design) $(if $(APPLY),--apply)
