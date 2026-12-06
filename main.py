import os
from pathlib import Path
import shutil


def main():
    source = Path(__file__).resolve().with_name('entry.png')
    destination = Path(os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output')
    if destination.resolve() in source.parents:
        raise ValueError('The output directory must not contain the source files.')
    image_bytes = source.read_bytes()
    destination.mkdir(parents=True, exist_ok=True)
    for stale in destination.iterdir():
        if stale.is_symlink() or not stale.is_dir():
            stale.unlink()
        else:
            shutil.rmtree(stale)
    (destination / 'entry.png').write_bytes(image_bytes)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
