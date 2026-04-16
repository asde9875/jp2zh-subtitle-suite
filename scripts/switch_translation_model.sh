#!/usr/bin/env bash
set -euo pipefail

ENV_FILE=".env"

print_help() {
  cat <<'EOF'
Usage:
  scripts/switch_translation_model.sh <preset>
  scripts/switch_translation_model.sh custom <huggingface_model_id> [batch_size]
  scripts/switch_translation_model.sh --show
  scripts/switch_translation_model.sh --list

Presets:
  nllb-600m   -> facebook/nllb-200-distilled-600M
  nllb-1.3b   -> facebook/nllb-200-distilled-1.3B
  nllb-3.3b   -> facebook/nllb-200-3.3B
EOF
}

ensure_env() {
  if [[ ! -f "$ENV_FILE" ]]; then
    cp .env.example "$ENV_FILE"
  fi
}

update_env_key() {
  local key="$1"
  local value="$2"
  local tmp_file
  tmp_file="$(mktemp)"

  awk -v k="$key" -v v="$value" '
    BEGIN { done = 0 }
    $0 ~ "^" k "=" {
      print k "=" v
      done = 1
      next
    }
    { print }
    END {
      if (!done) print k "=" v
    }
  ' "$ENV_FILE" > "$tmp_file"

  mv "$tmp_file" "$ENV_FILE"
}

show_current() {
  ensure_env
  local model mode batch
  model="$(grep '^TRANSLATION_MODEL=' "$ENV_FILE" | head -n1 | cut -d= -f2- || true)"
  mode="$(grep '^TRANSLATION_MODE=' "$ENV_FILE" | head -n1 | cut -d= -f2- || true)"
  batch="$(grep '^TRANSLATION_BATCH_SIZE=' "$ENV_FILE" | head -n1 | cut -d= -f2- || true)"

  echo "Current translation settings:"
  echo "  TRANSLATION_MODE=${mode:-<unset>}"
  echo "  TRANSLATION_MODEL=${model:-<unset>}"
  echo "  TRANSLATION_BATCH_SIZE=${batch:-<unset>}"
}

set_preset() {
  local preset="$1"
  local model=""
  local batch_size=""

  case "$preset" in
    nllb-600m)
      model="facebook/nllb-200-distilled-600M"
      batch_size="2"
      ;;
    nllb-1.3b)
      model="facebook/nllb-200-distilled-1.3B"
      batch_size="1"
      ;;
    nllb-3.3b)
      model="facebook/nllb-200-3.3B"
      batch_size="1"
      ;;
    *)
      echo "Unknown preset: $preset" >&2
      print_help
      exit 1
      ;;
  esac

  ensure_env
  update_env_key "TRANSLATION_MODE" "local_nllb"
  update_env_key "TRANSLATION_MODEL" "$model"
  update_env_key "TRANSLATION_BATCH_SIZE" "$batch_size"

  echo "Switched translation preset to '$preset'"
  show_current
}

set_custom() {
  local model_id="${1:-}"
  local batch_size="${2:-2}"
  if [[ -z "$model_id" ]]; then
    echo "Missing custom model id." >&2
    print_help
    exit 1
  fi

  ensure_env
  update_env_key "TRANSLATION_MODE" "local_nllb"
  update_env_key "TRANSLATION_MODEL" "$model_id"
  update_env_key "TRANSLATION_BATCH_SIZE" "$batch_size"

  echo "Switched translation model to custom id."
  show_current
}

main() {
  local cmd="${1:-}"
  case "$cmd" in
    --help|-h|"")
      print_help
      ;;
    --list)
      print_help
      ;;
    --show)
      show_current
      ;;
    custom)
      shift
      set_custom "${1:-}" "${2:-2}"
      ;;
    nllb-600m|nllb-1.3b|nllb-3.3b)
      set_preset "$cmd"
      ;;
    *)
      echo "Unknown command: $cmd" >&2
      print_help
      exit 1
      ;;
  esac
}

main "$@"
