"""Application runtime: run and manage ordinary applications from RMT.

This is the "Runtime Controller" the founding architecture named (RMT Platform
Core v0.2, 2026-07-28) and that was never built. It lives above the frozen
Core. An application is described in a config file; *how* it runs is a detail
of its runtime. The first runtime is the operating system's own service
manager (systemd user services), so no container engine is involved.

Off unless ``RMT_APPS_CONFIG`` names a config file.
"""
