FROM ubuntu:24.04

RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    clang llvm lld build-essential bc bison flex libssl-dev libelf-dev libncurses-dev \
    dwarves device-tree-compiler cpio kmod python3 git ca-certificates \
    zstd lz4 zsh m4 alsa-utils erofs-utils rsync pkg-config file \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /out
