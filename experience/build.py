"""Build portable R2 previews. No network, publication or scientific execution.
Inputs are the verified private v0.1.0 release assets.
"""
from pathlib import Path
import base64, hashlib, json, re, zipfile
ROOT = Path(__file__).resolve().parent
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
assets['video-plan']=asset(ROOT/'VIDEO_PLAN.md',mime='text/markdown;charset=utf-8')
assets['thumbnail']=asset(ROOT/'THETA_THUMBNAIL_R2.png',mime='image/png')
payload={
 'product':'Theta Certificate Lab',
 'experienceRevision':'R2',
 'version':'0.1.0',
 'sourceEdition':'R9 / D2',
 'reviewDate':'2026-12-03',
 'embeddedDownloads':{
    'identity':'Verified private v0.1.0 release',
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
thumbnail_src='data:image/png;base64,'+assets['thumbnail']['data']
html=(ROOT/'index.source.html').read_text().replace('</style>', (ROOT/'typography.css').read_text()+'</style>', 1)
icons=json.loads((ROOT/'capability-icons.json').read_text())
for key, paths in icons.items():
    icon=f'<svg class="tab-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{paths}</svg>'
    html=html.replace(f'__ICON_{key.upper()}__',icon)
html=html.replace('__APP_DATA__',json_for_html(data)).replace('__APP_ASSETS__',json_for_html(assets)).replace('__THUMBNAIL_SRC__',thumbnail_src)
(ROOT/'Theta_Certificate_Lab_Experience_R2.html').write_text(html)
(ROOT/'dist/index.html').write_text(html)
invarianti_html, removed = re.subn(r'<div class="footer-name">.*?</div>', '', html, count=1)
if removed != 1:
    raise ValueError('Expected the standalone footer attribution')
(ROOT/'dist/invarianti-lab.html').write_text(invarianti_html)

(ROOT/'huggingface-space/index.html').write_text(html)
landing_source=ROOT/'landing.source.html'
if landing_source.exists():
    config=json.loads((ROOT/'deployment-config.json').read_text())
    landing=landing_source.read_text().replace('</style>', (ROOT/'typography.css').read_text()+'</style>', 1).replace('__THUMBNAIL_SRC__',thumbnail_src)
    landing=landing.replace('__DEPLOYMENT_CONFIG__',json_for_html(config)).replace('__LAB_HTML_BASE64__',base64.b64encode(html.encode()).decode())
    (ROOT/'Invarianti_Theta_Lab_Page_R2.html').write_text(landing)
    (ROOT/'dist/invarianti.html').write_text(landing)

print(json.dumps({'htmlBytes':len(html.encode()),'assets':len(assets),'landingBuilt':landing_source.exists(),'newScientificRuns':0}))
