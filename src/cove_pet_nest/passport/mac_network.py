"""Inspect the Wi-Fi interface reported by macOS and its Bonjour name."""
import re
import subprocess
import sys


def mac_wifi():
    if sys.platform!='darwin':
        return {}
    def scutil(commands):
        return subprocess.run(['/usr/sbin/scutil'],input=commands+'\n',text=True,
                              capture_output=True,timeout=2,check=True).stdout
    try:
        keys=scutil('list State:/Network/Interface/.*/AirPort')
        for interface in re.findall(r'State:/Network/Interface/(en[0-9]+)/AirPort$',keys,re.M):
            base='State:/Network/Interface/'+interface
            info=scutil(f'show {base}/AirPort\nshow {base}/IPv4')
            profile=re.search(r'^  ProfileID : ([0-9a-fA-F]{64})$',info,re.M)
            address=re.search(r'^  Addresses : <array> \{\n\s*0 : ([0-9.]+)$',info,re.M)
            if profile and address:
                name=subprocess.check_output(['/usr/sbin/scutil','--get','LocalHostName'],
                                             text=True,stderr=subprocess.DEVNULL,timeout=2).strip()
                if re.fullmatch('[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',name):
                    return dict(interface=interface, profile=profile[1], host=address[1], name=name+'.local')
    except (OSError,ValueError,subprocess.SubprocessError):
        pass
    return {}
