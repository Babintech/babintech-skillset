---
name: container-hygiene
description: Write and audit Dockerfiles and container configs for non-root execution, pinned bases/dependencies, lean multi-stage builds, healthchecks, and zero baked-in secrets. Use when creating or modifying container setups.
---

# Container Hygiene

Containers should be reproducible, minimal, least-privilege, and safe to inspect without exposing credentials or build clutter.

## Workflow

1. **Pin Base Images & Dependencies**
   - Pin explicit major/minor versions (and digests for `Product`-level images)—never use `:latest` in reproducible builds.
   - Install application dependencies from lockfiles (`uv.lock`, `poetry.lock`, `package-lock.json`, `packages.lock.json`, `go.sum`) and clean package manager caches in the same `RUN` layer.
2. **Use Multi-Stage Builds & `.dockerignore`**
   - Use multi-stage builds when compilers, SDKs, or dev tooling are needed at build time so the runtime image stays lean and has a smaller attack surface.
   - Maintain a `.dockerignore` excluding `.git`, `.env*`, caches, local venvs, test artifacts, and secrets.
3. **Run as a Non-Root User**
   - Create a dedicated non-root user/group, set minimal required ownership on app/data directories, and switch with `USER <non-root>` before `ENTRYPOINT`/`CMD`.
   - Use exec-form `CMD ["...", "..."]` so signals (`SIGTERM`) reach the main process cleanly.
4. **Add Healthchecks & Runtime Hygiene**
   - Define an explicit `HEALTHCHECK` (or orchestrator readiness/liveness probe) for long-running services.
   - Pass all configuration and secrets at runtime via environment/secret mounts—never bake them into layers.

## Hard Gates

- **Zero secrets in images:** Never `COPY .env`, SSH keys, cloud credentials, or pass tokens via `ARG`/`ENV` baked into image history. Use BuildKit secret mounts (`--mount=type=secret`) if build-time auth is unavoidable.
- **No root runtime:** Long-running service containers must not execute as `root` unless a kernel/system constraint explicitly requires it and is documented.
- **Verify the built image:** Build the image locally and verify runtime user (`id`), startup, and healthcheck before claiming done.

## Checklist

- [ ] Base image tags and app dependencies are pinned (no `:latest`).
- [ ] `.dockerignore` excludes `.git`, `.env*`, secrets, and local artifacts.
- [ ] Multi-stage build separates build-time toolchains from runtime image where applicable.
- [ ] Container runs as non-root with exec-form `CMD`/`ENTRYPOINT`.
- [ ] Healthcheck/probe configured for services; zero secrets in `Dockerfile` or image layers.
