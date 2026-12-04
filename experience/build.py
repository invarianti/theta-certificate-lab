"""Build portable R2 previews. No network, publication or scientific execution.
Inputs are the verified private v0.1.0 release assets.
"""
from argparse import ArgumentParser
from pathlib import Path
import base64, hashlib, json, re, zipfile
from shutil import copyfile

ROOT = Path(__file__).resolve().parent
MEDIA_FILES = ('accurate-enough.mp4', 'accurate-enough-poster.jpg')
parser = ArgumentParser(description=__doc__)
parser.add_argument('--huggingface-review-zip', type=Path,
                    help='Original Theta_Hugging_Face_Static_Space_R2.zip for the private Space')
args = parser.parse_args()
for folder in ('dist', 'huggingface-space'):
    (ROOT / folder).mkdir(exist_ok=True)
def asset_bytes(raw, name, mime='application/json'):
    return dict(name=name, mime=mime, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), data=base64.b64encode(raw).decode())
def asset(path, name=None, mime='application/json'):
    path=Path(path)
    return asset_bytes(path.read_bytes(),name or path.name,mime)
for line in (ROOT/'inputs/SHA256SUMS').read_text().splitlines():
    expected, name = line.split('  ', 1)
    if hashlib.sha256((ROOT/'inputs'/name).read_bytes()).hexdigest() != expected:
        raise ValueError(f'Release asset mismatch: {name}')
review_zip=ROOT/'inputs/theta-certificate-lab-0.1.0-source.zip'
archive=zipfile.ZipFile(review_zip)
members=archive.namelist()
roots=[name[:-len('pyproject.toml')] for name in members if name.endswith('/pyproject.toml') or name=='pyproject.toml']
if len(roots)!=1:
    raise ValueError('Expected one package root')
def source_bytes(relative):
    matches=[name for name in members if name==roots[0]+relative]
    if len(matches)!=1:
        raise ValueError(f'Expected one source member for {relative}: {matches}')
    return archive.read(matches[0])
reports={
 'source':'reports/demo/source_replay.json',
 'source-input':'reports/demo/source_moments_8192.json',
 'lag-positive':'reports/demo/lag_positive.json',
 'lag-negative':'reports/demo/lag_negative.json',
 'lag-tails':'reports/demo/lag_with_tails.json',
 'geometry':'reports/demo/geometry_two_sites.json',
 'refinement':'reports/demo/refinement_paper_example.json',
 'alias':'reports/demo/alias_error.json',
 'lag-input-positive':'examples/lag_positive.json',
 'lag-input-negative':'examples/lag_negative.json',
 'lag-input-tails':'examples/lag_with_tails.json',
 'narrow-input':'reports/narrow_dip_input.json',
 'narrow-inconclusive':'reports/narrow_dip_inconclusive.json',
 'narrow-witness':'reports/narrow_dip_witness.json'
}
assets={key:asset_bytes(source_bytes(rel),Path(rel).name) for key,rel in reports.items()}
data={key:json.loads(source_bytes(rel)) for key,rel in reports.items()}
assets['toolkit']=asset(review_zip,'theta-certificate-lab-0.1.0-source.zip','application/zip')
assets['wheel']=asset(ROOT/'inputs/theta_certificate_lab-0.1.0-py3-none-any.whl',mime='application/zip')
for key,rel in {
 'scope-doc':'docs/VERIFICATION_SCOPE.md',
 'moments-doc':'docs/MOMENT_CERTIFICATE.md',
 'lags-doc':'docs/LAG_CERTIFICATES.md',
 'geometry-doc':'docs/GEOMETRY_AND_REFINEMENT.md',
 'arithmetic-doc':'docs/ARITHMETIC.md',
 'readme':'README.md',
 'license':'LICENSE',
 'manifest':'MANIFEST_SHA256.json'
}.items():
    assets[key]=asset_bytes(source_bytes(rel),Path(rel).name,'text/plain;charset=utf-8')
payload={
 'product':'Theta Certificate Lab',
 'experienceRevision':'R2',
 'version':'0.1.0',
 'sourceEdition':'R9 / D2',
 'reviewDate':'2026-12-03',
 'embeddedDownloads':{
    'identity':'Verified GitHub v0.1.0 release',
    'sourceZip':{k:assets['toolkit'][k] for k in ('name','bytes','sha256')},
    'wheel':{k:assets['wheel'][k] for k in ('name','bytes','sha256')},
    'exampleReports':'historical package reports preserved byte for byte'
 },
 'release':json.loads((ROOT/'inputs/VERIFICATION.json').read_text()),
 'replayIndependence':'Replay shares the bundled generator and interval arithmetic.',
 'pageExecution':'Only the explicitly labelled one-lag exact rational illustration runs in this page.',
 'newScientificRunsInExperienceRevision':0,
 'publicationPerformed':False
}
(ROOT/'EXPERIENCE_PROVENANCE_R2.json').write_text(json.dumps(payload,indent=2)+'\n')
assets['provenance']=asset(ROOT/'EXPERIENCE_PROVENANCE_R2.json')
assets['release-verification']=asset(ROOT/'inputs/VERIFICATION.json')
assets['release-checksums']=asset(ROOT/'inputs/SHA256SUMS',mime='text/plain;charset=utf-8')
def json_for_html(value):
    return json.dumps(value,separators=(',',':')).replace('<','\\u003c')
thumbnail_src='./accurate-enough-poster.jpg'
html=(ROOT/'index.source.html').read_text().replace('</style>', (ROOT/'typography.css').read_text()+'</style>', 1)
icons=json.loads((ROOT/'capability-icons.json').read_text())
for key, paths in icons.items():
    icon=f'<svg class="tab-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{paths}</svg>'
    html=html.replace(f'__ICON_{key.upper()}__',icon)
# Inline the Lucide glyphs so that standalone pages need no icon font or CDN.
action_icons = {
    'DOWNLOAD': '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5m-5 5V3"/>',
    'BOOK': '<path d="M12 7v14M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
    'EXTERNAL': '<path d="M7 7h10v10M7 17 17 7"/>',
    'UP': '<path d="m5 12 7-7 7 7M12 19V5"/>',
    'TOOLKIT': '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    'START': '<polygon points="6 3 20 12 6 21 6 3"/>',
    'CODE': '<path d="m18 16 4-4-4-4 M6 8l-4 4 4 4 M14.5 4l-5 16"/>',
    'EVIDENCE': '<path d="M4 22h14a2 2 0 0 0 2-2V7l-5-5H6a2 2 0 0 0-2 2v4M14 2v4a2 2 0 0 0 2 2h4 M3 15 2 2 4-4"/>',
    'PACKAGE_CHECK': '<path d="m16 16 2 2 4-4M21 10V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l2-1.14M7.5 4.27l9 5.15M3.29 7 12 12l8.71-5M12 22V12"/>',
    'SCALE': '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1ZM2 16l3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1ZM7 21h10M12 3v18M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
    'FILE_JSON': '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7ZM14 2v4a2 2 0 0 0 2 2h4M10 12a1 1 0 0 0-1 1v1a1 1 0 0 1-1 1 1 1 0 0 1 1 1v1a1 1 0 0 0 1 1M14 18a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1 1 1 0 0 1-1-1v-1a1 1 0 0 0-1-1"/>',
    'RIGHT': '<path d="M5 12h14m-7-7 7 7-7 7"/>',
}
for key, paths in action_icons.items():
    icon = (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        f'{paths}</svg>'
    )
    html = html.replace(f'__ACTION_{key}__', icon)
html=html.replace('__APP_DATA__',json_for_html(data)).replace('__APP_ASSETS__',json_for_html(assets))
(ROOT/'Theta_Certificate_Lab_Experience_R2.html').write_text(html)
(ROOT/'dist/index.html').write_text(html)
for name in MEDIA_FILES:
    copyfile(ROOT/name, ROOT/'dist'/name)
invarianti_html, removed = re.subn(r'<footer class="footer">.*?</footer>', '', html, count=1, flags=re.S)
if removed != 1:
    raise ValueError('Expected the standalone footer')
# In the application, the shared header owns navigation. The direct preview
# and portable builds keep the original standalone header.
shell_header = """<script>
if (window.self !== window.parent) document.documentElement.setAttribute('data-invarianti-shell', '');
</script>
<style>
html[data-invarianti-shell] { scroll-padding-top: 0; }
html[data-invarianti-shell] .header { display: none; }
</style>
"""
invarianti_html = invarianti_html.replace('</head>', shell_header + '</head>', 1)
(ROOT/'dist/invarianti-lab.html').write_text(invarianti_html)

if args.huggingface_review_zip:
    archive_bytes = args.huggingface_review_zip.read_bytes()
    if hashlib.sha256(archive_bytes).hexdigest() != '0902142a04f63f9b24a29b7e24a7534df6dd8da76510f285e1b6db7cb4a37d45':
        raise ValueError('Expected the original two-file R2 Space archive')
    with zipfile.ZipFile(args.huggingface_review_zip) as review:
        original_html = review.read('index.html').decode()
    block = r'(<script[^>]*id="app-assets"[^>]*>)(.*?)(</script>)'
    original = json.loads(re.search(block, original_html, re.S)[2])
    private_assets = {
        key: original[key]
        for key in assets
        if key not in {'release-verification', 'release-checksums'}
    }
    for key, value in private_assets.items():
        if key not in {'toolkit', 'wheel', 'manifest', 'readme', 'provenance'} and value != assets[key]:
            raise ValueError(f'Unexpected change in retained R2 asset {key}')
    private_html = re.sub(block, lambda m: m[1] + json_for_html(private_assets) + m[3], html, count=1, flags=re.S)
    private_html = private_html.replace('preview-label--version">v0.1.0</li>', 'preview-label--version">v0.1.0 · Private preview</li>', 1)
    private_html = private_html.replace(
        'The wheel installs offline with no third-party runtime dependencies. The source ZIP includes',
        'The original review wheel installs offline with no third-party runtime dependencies. The matching source ZIP includes',
        1,
    )
    (ROOT/'huggingface-space/index.html').write_text(private_html)
    for name in MEDIA_FILES:
        copyfile(ROOT/name, ROOT/'huggingface-space'/name)
landing_source=ROOT/'landing.source.html'
if landing_source.exists():
    config=json.loads((ROOT/'deployment-config.json').read_text())
    landing=landing_source.read_text().replace('</style>', (ROOT/'typography.css').read_text()+'</style>', 1).replace('__THUMBNAIL_SRC__',thumbnail_src)
    landing=landing.replace('__DEPLOYMENT_CONFIG__',json_for_html(config)).replace('__LAB_HTML_BASE64__',base64.b64encode(html.encode()).decode())
    (ROOT/'Invarianti_Theta_Lab_Page_R2.html').write_text(landing)
    (ROOT/'dist/invarianti.html').write_text(landing)

print(json.dumps({'htmlBytes':len(html.encode()),'assets':len(assets),'landingBuilt':landing_source.exists(),'newScientificRuns':0}))
