# Hugging Face Spaces runs this image directly.
#
# Two things this file exists to satisfy, both Spaces-specific:
#   - the app must listen on 7860, which is what the Space's proxy forwards to
#     (declared again as app_port in the README's frontmatter, and the two have
#     to agree)
#   - the container runs as uid 1000, not root, so anything written at runtime
#     has to live somewhere that user owns
#
# Everything else is an ordinary small Python image.

FROM python:3.12-slim

# Spaces runs as this user. Creating it here rather than relying on the
# default means the paths below are owned by whoever actually runs the app.
RUN useradd -m -u 1000 user
USER user
ENV PATH="/home/user/.local/bin:$PATH"

WORKDIR /app

# Requirements first, so a code change does not reinstall the dependencies.
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --upgrade -r requirements.txt

COPY --chown=user . .

# No --reload: that is for development and it watches the filesystem.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
