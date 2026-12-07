# socket-instrument image (built from the repository root because the socket
# depends on the workspace packages regimo-core and fuseki-proto-tool, which
# PyPI does not know):
#
#   docker build -f components/socket-instrument/Dockerfile -t socket-instrument .
FROM python:3.12-slim

WORKDIR /app

# Workspace dependencies first (pip resolves regimo-core/fuseki-proto-tool
# from these local builds, then the socket installs --no-deps on top).
COPY core/ /app/core/
COPY infrastructure/fuseki-proto/tool/ /app/infrastructure/fuseki-proto/tool/
COPY components/socket-instrument/ /app/components/socket-instrument/

RUN pip install --no-cache-dir \
        "/app/infrastructure/fuseki-proto/tool[agnostic]" \
        /app/core && \
    pip install --no-cache-dir /app/components/socket-instrument

# The workspace fuseki_proto source tree shadows whatever pip resolved for
# the fuseki-proto-tool requirement: only the source layout carries the
# schema-relative path logic (ROOT_DIR = /app).
ENV PYTHONPATH=/app/infrastructure/fuseki-proto/tool/src

# The reaction loop (the socket's only standing role):
#   socket-instrument consume
CMD ["socket-instrument", "consume", "-v"]
