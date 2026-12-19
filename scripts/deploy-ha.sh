#!/usr/bin/env bash

set -euo pipefail

usage() {
    echo "Usage: $(basename "$0") [--dry-run] [--env FILE]"
    echo
    echo "Options:"
    echo "  --env FILE   Use a deployment configuration file (default: deploy-ha.env next to this script)"
    echo "  --dry-run    Show what would be deployed without making changes"
    echo "  -h, --help   Show this help"
}

DRY_RUN=false
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$SCRIPT_DIR/deploy-ha.env"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --env)
            if [[ $# -lt 2 || -z "${2:-}" ]]; then
                echo "Error: --env requires a file path"
                echo
                usage
                exit 1
            fi
            ENV_FILE="$2"
            shift 2
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "Error: unknown option: $1"
            echo
            usage
            exit 1
            ;;
    esac
done

if [[ ! -f "$ENV_FILE" ]]; then
    echo "Error: environment file not found:"
    echo "  $ENV_FILE"
    if [[ "$ENV_FILE" == "$SCRIPT_DIR/deploy-ha.env" ]]; then
        echo "Copy deploy-ha.env.example to deploy-ha.env and configure its paths."
    else
        echo "Check the path passed to --env."
    fi
    exit 1
fi

source "$ENV_FILE"

for VAR in SOURCE TARGET; do
    if [[ -z "${!VAR:-}" ]]; then
        echo "Error: $VAR is not set in:"
        echo "  $ENV_FILE"
        exit 1
    fi
done

if [[ ! -f "$SOURCE" ]]; then
    echo "Error: blueprint source file not found:"
    echo "  $SOURCE"
    exit 1
fi

case "$SOURCE" in
    *.yaml|*.yml)
        ;;
    *)
        echo "Error: blueprint must be a .yaml or .yml file:"
        echo "  $SOURCE"
        exit 1
        ;;
esac

RSYNC_TARGET="${TARGET%/}/"

echo "Deploying blueprint..."
echo
echo "Source: $SOURCE"
echo "Target: $RSYNC_TARGET"

if [[ "$DRY_RUN" == true ]]; then
    echo "Mode: dry-run"
    if [[ ! -d "$TARGET" ]]; then
        echo "Would create target folder: $TARGET"
        echo "Would copy $SOURCE to $RSYNC_TARGET"
        exit 0
    fi
    RSYNC_ARGS=(--archive --verbose --dry-run)
else
    mkdir -p "$TARGET"
    RSYNC_ARGS=(--archive --verbose)
fi

echo

rsync "${RSYNC_ARGS[@]}" "$SOURCE" "$RSYNC_TARGET"

echo
echo "Deployment completed successfully."
