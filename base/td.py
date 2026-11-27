"""TD globals (operator classes, `op`, `ui`, `project`, `ParMode`, ...) for modules loaded with `import`: TD injects them
into DATs only. Resolved from `__main__` when accessed, so importing this outside TD is safe; `td.pyi` types them."""


def __getattr__(name: str):
    import __main__
    return getattr(__main__, name)
