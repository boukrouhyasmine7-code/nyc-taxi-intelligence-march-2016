"""Execute the final notebook using this Python interpreter in a fresh Jupyter kernel."""
from pathlib import Path
import sys
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager

path=Path('submission/Boukrouh_notebook.ipynb')
book=nbformat.read(path,as_version=4)
manager=KernelManager(kernel_name='python3')
manager.kernel_spec.argv[0]=sys.executable
client=NotebookClient(book,km=manager,timeout=2400,allow_errors=False)
try:
    client.execute()
    nbformat.write(book,path)
finally:
    if manager.has_kernel:
        manager.shutdown_kernel(now=True)


