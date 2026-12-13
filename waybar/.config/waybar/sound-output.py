#!/usr/bin/python3
"""Desktop Waybar actions. Waybar itself watches the live output and volume."""
from pathlib import Path
import re
import subprocess
import sys

USB = 'alsa_output.usb-Generic_USB2.0_Device_20170726905923-00.analog-stereo'
HEADSET = 'alsa_output.usb-Logitech_G_series_G435_Wireless_Gaming_Headset_202105190004-00.analog-stereo'
CHOOSER = Path.home() / '.local/bin/sound-output'


def current_sink():
    return subprocess.check_output(['pactl', 'get-default-sink'], text=True, timeout=5).strip()


def set_level(sink):
    name = {USB: 'USB speaker', HEADSET: 'G435 headset'}.get(sink, 'Output')
    result = subprocess.run(
        ['fuzzel', '--dmenu', '--prompt-only', f'{name}  ', '--width', '35',
         '--placeholder', 'Volume 0–300%'],
        text=True, stdout=subprocess.PIPE)
    value = result.stdout.strip()
    if result.returncode or not value:
        return
    # Reject large typos in direct input. Wheel and keyboard steps use wpctl.
    if not re.fullmatch(r'[0-9]{1,3}%?', value) or int(value.rstrip('%')) > 300:
        raise ValueError('Enter a whole percentage from 0 to 300.')
    # Never apply gain meant for a speaker to a headset selected mid-prompt.
    if current_sink() != sink:
        raise ValueError('Output changed. Reopen volume on the selected device.')
    subprocess.run(['pactl', 'set-sink-volume', sink, value.rstrip('%') + '%'],
                   check=True, timeout=5)


if __name__ == '__main__':
    try:
        current = current_sink()
        if sys.argv[1:] == ['toggle']:
            target = HEADSET if current == USB else USB
            sys.exit(subprocess.run([CHOOSER, '--select', target], timeout=10).returncode)
        elif sys.argv[1:] == ['level']:
            set_level(current)
        else:
            sys.exit('Usage: sound-output.py toggle|level')
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        subprocess.run(['notify-send', 'Sound output', str(exc)], check=False)
        sys.exit(1)
