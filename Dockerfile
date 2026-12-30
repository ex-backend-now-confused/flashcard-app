# What this file is: a recipe for building the image Hugging Face Spaces runs.
# Each instruction produces one layer, layers are cached, and a layer is rebuilt
# only if it or something above it changed. That caching is why the order of
# the lines below is not arbitrary.

# The starting point: an official image with Python 3.12 already installed.
# "slim" is the same Python on a stripped-down Debian - no compilers, no docs,
# a few hundred MB smaller. Enough for a pure-Python app like this one.
FROM python:3.12-slim

# Spaces runs the container as uid 1000, never as root.
# The user has to exist before we switch to it, and -m gives it a home
# directory, which the next two lines depend on.
RUN useradd -m -u 1000 user

# Everything after this line runs as `user` instead of root - including pip.
# Order matters: installing as root and then switching would leave root-owned
# files that `user` cannot write.
USER user

# pip, running as a non-root user, installs into /home/user/.local/bin, which
# is not on PATH by default. Without this the packages install fine and then
# `uvicorn` is "not found" at startup.
ENV PATH="/home/user/.local/bin:$PATH"

# The directory the following commands run in, created if missing.
WORKDIR /app

# Requirements copied on their own, BEFORE the application code.
# This is the layer-caching trick: dependencies change rarely and code changes
# constantly, so keeping them in separate layers means editing main.py does not
# reinstall FastAPI. Copy everything at once and every build reinstalls.
#
# --chown=user is needed because COPY writes files as root even when USER is
# set. It is the surprising one.
COPY --chown=user requirements.txt .

# torch first, and from PyTorch's CPU index rather than PyPI.
#
# The PyPI wheel bundles CUDA libraries - several GB of GPU driver code that
# cannot run here, because this Space has no GPU. The cpu index serves the
# same torch without them. This is the single biggest thing keeping the image
# down, and it is a separate layer so that editing requirements.txt below does
# not re-download it.
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Installed at BUILD time, so the running container starts with them present.
# --no-cache-dir skips pip's download cache, which would otherwise be baked
# into the image and never used again.
#
# pip sees the torch above already satisfies docling's requirement and leaves
# it alone - the CPU build is what gets used.
RUN pip install --no-cache-dir --upgrade -r requirements.txt

# Where the downloaded tokenizer table is kept. The files themselves are
# fetched at startup, by app/warmup.py.
ENV TIKTOKEN_CACHE_DIR=/home/user/.cache/tiktoken

# Now the code. Anything matched by .dockerignore is skipped.
COPY --chown=user . .

# CMD is what runs when the container STARTS - RUN above happened while
# building. There is exactly one CMD and this is it.
#
# --host 0.0.0.0 is load-bearing. The default binds to 127.0.0.1, which inside
# a container means "reachable only from inside this container" - the Space's
# proxy would get connection refused and the page would never load.
#
# --port 7860 is what Spaces forwards to, and it has to match app_port in the
# README frontmatter.
#
# No --reload: that watches the filesystem for changes and is for development.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
