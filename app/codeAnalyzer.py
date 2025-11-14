def analyze_files(files):
    """
    Basic file analysis stub.
    You can expand this later.
    """
    return {
        "files_count": len(files),
        "extensions": list({f.split('.')[-1] for f in files})
    }
