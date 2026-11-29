from __future__ import annotations
import shutil
import uuid
from pathlib import Path

WORK = Path(__file__).resolve().parent / '.work'


def make_test_root(name: str = 'research-demo') -> Path:
    WORK.mkdir(parents=True, exist_ok=True)
    root = WORK / f'{name}-{uuid.uuid4().hex}'
    root.mkdir()
    return root


def cleanup_test_root(root: Path) -> None:
    try:
        shutil.rmtree(root)
    except OSError:
        # The Windows DSH sandbox can deny recursive deletion of Python-created
        # dirs. Test results must not depend on cleanup; .work is gitignored.
        pass

