#!/bin/bash

# Activate conda environment

# Anthropic API configuration
# export ANTHROPIC_BASE_URL="http://34.13.73.248:3888/v1"
# export ANTHROPIC_AUTH_TOKEN="sk-u5GBM2rdLUQkCFZYzh8pBg1X8EzTUv2rxU9EC8eJfD1VH6Gz"

# Singularity container paths
export ASHLAR_SIF="$GROUP_HOME/$USER/simg/ashlar_latest.sif"
export BASIC_ILLUMINATION_SIF="$GROUP_HOME/$USER/simg/basic-illumination_latest.sif"
export BACKGROUND_SUBTRACTION_SIF="$GROUP_HOME/$USER/simg/background_subtraction_latest.sif"
export UNETCOREOGRAPH_SIF="$GROUP_HOME/$USER/simg/unetcoreograph_latest.sif"
export UNMICST_SIF="$GROUP_HOME/$USER/simg/unmicst_latest.sif"
export S3SEGMENTER_SIF="$GROUP_HOME/$USER/simg/s3segmenter_latest.sif"
export MCQUANT_SIF="$GROUP_HOME/$USER/simg/quantification_latest.sif"
export SCIMAP_SIF="$GROUP_HOME/$USER/simg/scimap_latest.sif"

