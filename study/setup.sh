#!/bin/sh
# Fetch the pinned graders and install what they need. Safe to run again.
# About 1.5 GB on disk. No containers, models or paid services.
set -eu
cd "$(dirname "$0")"

# fetch <folder> <github repo> <commit> [sparse paths...]
fetch() {
  name=$1 repo=$2 commit=$3
  shift 3
  [ -d "vendor/$name/.git" ] || git init -q "vendor/$name"
  if [ $# -gt 0 ]; then
    git -C "vendor/$name" sparse-checkout set --no-cone "$@"
  fi
  if ! git -C "vendor/$name" cat-file -e "$commit^{commit}" 2>/dev/null; then
    git -C "vendor/$name" fetch -q --depth 1 --filter=blob:none "https://github.com/$repo" "$commit"
  fi
  # Sparse clones fetch missing files on demand and need a remote for that.
  git -C "vendor/$name" remote get-url origin >/dev/null 2>&1 ||
    git -C "vendor/$name" remote add origin "https://github.com/$repo"
  git -C "vendor/$name" config remote.origin.promisor true
  git -C "vendor/$name" checkout -q --detach "$commit"
}

mkdir -p vendor data/nltk_data/tokenizers

fetch human-eval openai/human-eval b9453e8f1865df0a0057a1383767caa400acfbcf
fetch evalplus evalplus/evalplus 26d6d00bb1fd0fa37f39c99d5290da67891d1c5e
fetch grade-school-math openai/grade-school-math 3101c7d5072418e28b9008a6636bde82a006892c
fetch math hendrycks/math 985bdc1696e88e8643f081a0ff4719da39f2ae2a \
  /modeling/ /LICENSE /README.md
fetch google-research google-research/google-research b58316bfe718ba898b4a6f332624186b17140061 \
  /instruction_following_eval/ /LICENSE /README.md
fetch gorilla ShishirPatil/gorilla 6ea57973c7a6097fd7c5915698c54c17c5b1b6c8 \
  /berkeley-function-call-leaderboard/ /LICENSE /README.md
fetch allennlp-models allenai/allennlp-models b1f372248c17ad12684d344955fbcd98e957e77e \
  /allennlp_models/rc/tools/ /test_fixtures/rc/drop.json /LICENSE /README.md
fetch squad-explorer rajpurkar/SQuAD-explorer eee5fdbf62f8613a7812b03419e6b29617b74fd1 \
  /evaluate-v2.0.py /dataset/dev-v2.0.json /LICENSE /README.md
fetch triviaqa mandarjoshi90/triviaqa ca43b5820b107f3970cf4b7d67f7db7a98117b79
fetch tau-bench sierra-research/tau-bench 59a200c6d575d595120f1cb70fea53cef0632f6b
fetch webarena web-arena-x/webarena dce04686a56253aefba7b18a4fa0937cf1dc987b
fetch cruxeval facebookresearch/cruxeval 190faf16d175b5847b0af05d937872b1fb395942
# Round two.
fetch livecodebench LiveCodeBench/LiveCodeBench 28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24 \
  /lcb_runner/ /LICENSE /README.md /ERRATA.md
fetch simple-evals openai/simple-evals 652c89d0ca9df547706735883097e9537d40dc47
fetch arc-agi-benchmarking arcprize/arc-agi-benchmarking 82d20e6859f5e1bf7ebca20870d74d6929d9714f \
  /src/arc_agi_benchmarking/ /cli/ /main.py /LICENSE.md /README.md
fetch arc-agi fchollet/ARC-AGI 399030444e0ab0cc8b4e199870fb20b863846f34 \
  /data/evaluation/ /LICENSE /README.md
fetch inspect_evals UKGovernmentBEIS/inspect_evals 4a585c76ec67397e99b6331ef4aad1dd2060bb74 \
  '/src/inspect_evals/*.py' /src/inspect_evals/utils/ /src/inspect_evals/agent_threat_bench/ \
  /LICENSE /README.md

# download <url> <file> <sha256>
download() {
  [ -f "$2" ] || curl -fsSL -o "$2" "$1"
  echo "$3  $2" | shasum -a 256 -c - >/dev/null
}

download https://github.com/evalplus/mbppplus_release/releases/download/v0.2.0/MbppPlus.jsonl.gz \
  data/MbppPlus.jsonl.gz af43697e8791c4c149bdfd6b489d8b5412507551ac20e28a439f650b8225db63
download https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/tokenizers/punkt.zip \
  data/punkt.zip 51c3078994aeaf650bfc8e028be4fb42b4a0d177d41c012b6a983979653660ec
download https://huggingface.co/datasets/livecodebench/test_generation/resolve/6f3ac40bbecf81eba15899139d279b077f2816fd/test.parquet \
  data/lcb_test_generation.parquet 4826aa00c059d6d47a099606ceed2d0e51d3aeeb1868f1bcf349a038bb64b4b1
download https://huggingface.co/datasets/livecodebench/execution-v2/resolve/ff6ea0e2a638001006ddcc41259eff23a4283fb2/data/test-00000-of-00001.parquet \
  data/lcb_execution.parquet c54e4377642f689758c2ee8664457af1b95ba95813a18208003c7a5a1efa410f
simple_evals=https://openaipublic.blob.core.windows.net/simple-evals
download $simple_evals/mmlu.csv \
  data/simple_evals_mmlu.csv 15b6785d49e0012602e089558a7a0dfb916baf97e9295aa25b48062f13c6afbb
download $simple_evals/drop_v0_dev.jsonl.gz \
  data/simple_evals_drop_v0_dev.jsonl.gz 7a58d35552dc476699d87ee8af0254f63e9f00f5a7f6b8b033e11c933157e186
download $simple_evals/mgsm_en.tsv \
  data/simple_evals_mgsm_en.tsv 50021d0f28cc957edcb44e7806425b1c7fbd648ddcb9e0a8ec689d10e57d40fa
unzip -q -o data/punkt.zip -d data/nltk_data/tokenizers

[ -d .venv ] || uv venv -q --python 3.11 .venv
uv pip sync -q --python .venv/bin/python requirements.txt
# BFCL and WebArena pin versions that conflict with the others and with each other.
# inspect_evals is kept apart so that it cannot change the shared versions.
for name in bfcl webarena inspect_evals; do
  [ -d ".deps/$name" ] ||
    uv pip install -q --python .venv/bin/python --target ".deps/$name" -r "requirements-$name.txt"
done
