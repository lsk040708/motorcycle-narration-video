"""核对成片画面连续、每句都有绑定分镜、素材文件存在。"""
import argparse
import json
import math
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('storyboard', type=Path)
parser.add_argument('captions', type=Path)
parser.add_argument('media_root', type=Path)
args = parser.parse_args()
board = json.loads(args.storyboard.read_text())
cues = json.loads(args.captions.read_text())
shots = board['shots']
fps = board['fps']
if not shots or not cues or fps <= 0:
    raise SystemExit('缺少分镜、字幕或有效帧率')
ids = {c['index'] for c in cues}
if len(ids) != len(cues):
    raise SystemExit('字幕序号重复')
cursor = 0
for shot in shots:
    if shot['from'] != cursor or shot['frames'] <= 0:
        raise SystemExit(f'第 {shot["shot"]} 镜与前镜之间有空档、重叠或时长无效')
    if not (args.media_root / shot['file']).is_file():
        raise SystemExit(f'找不到第 {shot["shot"]} 镜的素材 {shot["file"]}')
    if not set(shot['caption_ids']).issubset(ids):
        raise SystemExit(f'第 {shot["shot"]} 镜的字幕序号无效')
    cursor += shot['frames']
if cursor != board['frames']:
    raise SystemExit('最后一镜的结束帧与全片时长不符')
for cue in cues:
    if not 0 <= cue['start'] < cue['end'] <= cursor / fps + 1e-6:
        raise SystemExit(f'第 {cue["index"]} 句时间无效或越界')
    # 与 Remotion 逐帧判定 start <= t < end 保持一致。
    start = math.ceil(cue['start'] * fps - 1e-7)
    end = math.ceil(cue['end'] * fps - 1e-7)
    active = [s for s in shots if s['from'] < end and s['from'] + s['frames'] > start]
    if start >= end or not active or any(cue['index'] not in s['caption_ids'] for s in active):
        raise SystemExit(f'第 {cue["index"]} 句缺少覆盖整句的对应分镜')
print(f'已核对 {len(cues)} 句、{len(shots)} 镜，画面时长 {cursor / fps:.2f} 秒。')
