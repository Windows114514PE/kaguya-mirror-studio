"""Check that the offline help entry does not claim an unpublished release."""
from pathlib import Path
import build
root=Path(__file__).resolve().parent.parent
html=(root/'docs/index.html').read_text(encoding='utf8')
readme=(root/'README.md').read_text(encoding='utf8')
assert build.DOWNLOAD==build.GITHUB+'#offline'
assert 'releases/latest/download/kaguya-studio.html' not in html
assert 'releases/latest/download/kaguya-studio.html' not in readme
assert '<a id="offline"></a>' in readme
assert build.DOWNLOAD in html
print('Offline help link and README anchor verified.')
