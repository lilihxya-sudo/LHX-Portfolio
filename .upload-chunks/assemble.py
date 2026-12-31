from pathlib import Path
import json,hashlib

manifest=Path('.upload-chunks/manifest.json')
for item in json.loads(manifest.read_text()):
    destination=Path(item['path'])
    if destination.is_absolute() or '..' in destination.parts:
        raise ValueError('Invalid destination')
    destination.parent.mkdir(parents=True,exist_ok=True)
    checksum=hashlib.sha256()
    total=0
    with destination.open('wb') as output:
        for name in item['parts']:
            part=Path(name)
            if part.is_absolute() or '..' in part.parts or part.parts[0]!='.upload-chunks':
                raise ValueError('Invalid part')
            with part.open('rb') as source:
                while data:=source.read(1024*1024):
                    output.write(data)
                    checksum.update(data)
                    total+=len(data)
    if total!=item['bytes'] or checksum.hexdigest()!=item['sha256']:
        destination.unlink()
        raise ValueError('Video checksum mismatch')
    print('Verified',destination,total)
