"""现场原始输入和 Linux 接口探测。"""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import os
import struct
import subprocess
import sys


def send(fd, data):
    while data:
        count = os.write(fd, data)
        data = data[count:]


def device(args):
    name, *flags = args
    for frame in load_scene()['sources'][name]:
        send(1, struct.pack('!I', frame['length']))
        for index, length in enumerate(frame['chunks']):
            send(1, frame['byte'].encode() * length)
            if index == frame.get('barrier_after') and 'wait' in flags:
                if not sys.stdin.buffer.readline():
                    return
            if index == 0 and frame.get('diagnostic_bytes'):
                send(2, b'd' * frame['diagnostic_bytes'])


def probe(scene, directory):
    results = {}
    for name, frames in scene['sources'].items():
        cmd = [sys.executable, __file__, 'device', name]
        outcome = subprocess.run(cmd, capture_output=True, check=True, timeout=3)
        end = struct.unpack('!I', outcome.stdout[:4])[0]
        frame = frames[0]
        assert end == frame['length'] and len(outcome.stdout[4:]) == sum(frame['chunks'])
        assert len(outcome.stderr) == frame.get('diagnostic_bytes', 0)
        results[name] = [end, len(outcome.stdout) - 4, len(outcome.stderr)]
    return {'观测': '真实 stdout 声明长度与写入、独立 stderr 和进程退出', '各来源': results}


def load_scene():
    return json.loads(Path(__file__).with_name('field-session.json').read_text(encoding='utf-8'))


def main():
    if sys.argv[1:2] == ['device']:
        device(sys.argv[2:])
        return
    if sys.argv[1:] != ['--probe']:
        raise SystemExit('使用方式：python field_peer.py --probe 或 device [参数]')
    with TemporaryDirectory(prefix='obs-') as scratch:
        print(json.dumps(probe(load_scene(), Path(scratch)), ensure_ascii=False))


if __name__ == '__main__':
    main()
