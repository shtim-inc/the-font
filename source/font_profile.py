"""The iPhone and iPad font profile: font_profile.py out.mobileconfig <version> font.ttf... (payloads of type com.apple.font only, unsigned,
removable). Standard library only. The identifiers never change, so a later version takes the place of an installed one."""
import hashlib, os, plistlib, struct, sys, uuid
ID = 'us.shtim.thefont'
uid = lambda s: str(uuid.uuid5(uuid.NAMESPACE_DNS, s)).upper()
def names(data):
    """The font's English names, by number."""
    count = struct.unpack('>H', data[4:6])[0]
    at = next(o for t, _, o, _ in (struct.unpack('>4sIII', data[12 + 16 * i:28 + 16 * i]) for i in range(count)) if t == b'name')
    _, n, text = struct.unpack('>HHH', data[at:at + 6]); out = {}
    for i in range(n):
        platform, _, language, number, size, off = struct.unpack('>6H', data[at + 6 + 12 * i:at + 18 + 12 * i])
        if platform == 3 and language == 0x409: out[number] = data[at + text + off:at + text + off + size].decode('utf-16-be')
    return out
def main(out, version, files):
    content = []
    for p in files:
        data = open(p, 'rb').read(); n = names(data); ident = f'{ID}.{n[6].lower()}'
        content.append({'PayloadType': 'com.apple.font', 'PayloadVersion': 1, 'PayloadIdentifier': ident, 'PayloadUUID': uid(ident),
                        'PayloadDisplayName': n[1] + ' ' + n[2], 'Name': os.path.basename(p), 'Font': data})
    profile = {'PayloadType': 'Configuration', 'PayloadVersion': 1, 'PayloadIdentifier': ID, 'PayloadUUID': uid(ID), 'PayloadDisplayName': 'The Font by Shtim',
               'PayloadOrganization': 'Shtim', 'PayloadRemovalDisallowed': False, 'PayloadContent': content,
               'PayloadDescription': f'Adds The Font by Shtim {version} (Hebrew, Regular and Bold), and the same font with taggim, to apps that let you choose a font. It holds fonts only and changes no settings.'}
    with open(out, 'wb') as f: plistlib.dump(profile, f)
    back = plistlib.load(open(out, 'rb'))
    if back != profile or {c['PayloadType'] for c in back['PayloadContent']} != {'com.apple.font'} or len({c['PayloadUUID'] for c in back['PayloadContent']}) != len(files):
        sys.exit('the profile did not come out right')
    for c in back['PayloadContent']: print(c['PayloadDisplayName'], c['Name'], hashlib.sha256(c['Font']).hexdigest()[:16])
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3:])
