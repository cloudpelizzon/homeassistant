"""Stable host-network hardware fingerprint; contains no credential."""
import hashlib,json
from pathlib import Path

def hardware_fingerprint():
    macs=[]
    for p in Path('/sys/class/net').glob('*/address'):
        if p.parent.name.startswith(('lo','veth','docker','hassio','br-','tun','tailscale','wg')):continue
        value=p.read_text().strip()
        if value and value!='00:00:00:00:00:00':macs.append(value)
    if not macs:raise PermissionError('backup_hardware_identity_unavailable')
    return hashlib.sha256(json.dumps(sorted(macs),sort_keys=True,separators=(',',':')).encode()).hexdigest()
