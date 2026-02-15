# Biomni Environment Setup

This directory contains the conda environment configuration for Biomni.

## Setup

```bash
conda env create -f environment.yml
conda activate biomni_e1
```

This installs Python 3.11 and core packages (numpy, pandas, langchain, anthropic, claude-agent-sdk, etc.).

## OncoPathology Tools (Docker)

OncoPathology pipeline tools run via Docker and are auto-pulled on first use. To pre-pull on Mac (ARM64):

```bash
docker pull labsyspharm/mcquant:arm64-local
docker pull labsyspharm/unmicst:arm64-local
docker pull labsyspharm/scimap:arm64-local
```
