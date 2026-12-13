# Separate venvs (never one shared env)

Old pins conflict (audit/official-availability.md cross-cutting §1). One venv
per method on the pod; record `pip freeze` + Python/CUDA per venv in the run
record. A40 = Ampere (sm_86, 48GB): torch 1.12/1.13 cu11x wheels support it;
do not "upgrade" a method's pins silently — any deviation is recorded and the
result is labelled accordingly (official inference vs adapted).

| venv | Python | Base pins (from audit; verify on pod) |
|---|---|---|
| .venv-ufd | 3.11 | modern torch/torchvision matching pod CUDA; UFD official requirements after review |
| .venv-bfree | 3.11 | modern torch; B-Free official requirements after review |
| .venv-ss | 3.10/3.11 | extractor only; official repo built on py3.8/torch1.12/cu11.3 — try modern torch first, record deviation |
| .venv-treering | 3.10/3.11 | torch==1.13.0, transformers==4.23.1, diffusers==0.11.1 (official pins; higher diffusers may break DDIM inversion) |
| .venv-waves | 3.10/3.11 | torch==2.1.0+cu118, diffusers==0.23.1, xformers cu118 build (official requirements_all.txt) |

The requirements-*.txt files here are starting points ONLY. Before installing,
diff them against the pinned official repo's requirements and update + record.
Installs happen only via ../scripts/setup_venvs.sh --execute --approve-install
on the pod (never from these stubs on a dev box, never with sudo).
