#!/usr/bin/python3
"""Waybar label and one-click toggle for the two preferred audio outputs."""
import html
import json
import subprocess
import sys

USB = 'alsa_output.usb-Generic_USB2.0_Device_20170726905923-00.analog-stereo'
HEADSET = 'alsa_output.usb-Logitech_G_series_G435_Wireless_Gaming_Headset_202105190004-00.analog-stereo'
CHOOSER = '/home/brandonrobertniehaus/.local/bin/sound-output'

def output(*args):
    return subprocess.check_output(args, text=True, timeout=5).strip()

def main():
    current = output('pactl', 'get-default-sink')
    if len(sys.argv) > 1 and sys.argv[1] == 'toggle':
        target = HEADSET if current == USB else USB
        subprocess.run([CHOOSER, '--select', target], check=True, timeout=10)
        return
    label, cls = (' Speaker', 'speaker') if current == USB else (
        (' Headset', 'headset') if current == HEADSET else (' Other', 'other'))
    print(json.dumps({'text': label, 'class': cls,
        'tooltip': 'Left click: switch USB speaker / G435 headset\nRight click: choose any output\nMiddle click: sound settings'}))

if __name__ == '__main__':
    try:
        main()
    except (OSError, subprocess.SubprocessError) as exc:
        if len(sys.argv) > 1 and sys.argv[1] == 'toggle':
            sys.exit(1)
        print(json.dumps({'text': 'Audio unavailable', 'class': 'unavailable',
                          'tooltip': html.escape(str(exc))}))
