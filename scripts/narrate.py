"""用已录的本人干声生成新文案。每一个段落单独生成，空行分段。"""
from argparse import ArgumentParser
from pathlib import Path
import re

parser = ArgumentParser()
parser.add_argument('script', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--seed', type=int, default=41)
parser.add_argument('--language', choices=('Chinese', 'English'), default='Chinese',
                    help='整段使用的语言。英文专名可单独生成，随后剪回中文口播。')
parser.add_argument('--model', type=Path, required=True, help='本地 MLX Qwen3-TTS Base 模型目录')
parser.add_argument('--reference-audio', type=Path, required=True, help='本期创作者提供的参考干声 WAV')
parser.add_argument('--reference-text', type=Path, required=True, help='与参考干声逐字对应的 UTF-8 文本')
args = parser.parse_args()
if not args.script.is_file() or not args.reference_audio.is_file() or not args.reference_text.is_file():
    parser.error('请提供可读取的文稿、参考音频和逐字转写')
if not args.model.is_dir():
    parser.error('请用 --model 指定已经下载的本地 MLX 模型目录')
if not args.script.read_text(encoding='utf-8').strip():
    raise SystemExit('口播稿为空')
if args.output.exists():
    raise SystemExit(f'输出文件已存在：{args.output}')
reference_text = args.reference_text.read_text(encoding='utf-8').strip()
if not reference_text:
    parser.error('参考干声的逐字转写为空')
try:
    import numpy as np
    import mlx.core as mx
    from scipy.io import wavfile
    from mlx_audio.tts.utils import load_model
except ImportError as err:
    raise SystemExit('本地音色合成需要 MLX、mlx-audio、NumPy 和 SciPy；请参阅 README.md。') from err
model = load_model(str(args.model.resolve()))
rate = model.sample_rate
parts = []
def spoken(text):
    text = re.sub(r'(?<![a-zA-Z0-9])[sS]\s*(?:1000|一千)\s*(?:双\s*[rR]|[rR]\s*[rR])(?![a-zA-Z0-9])', 'S 一千双 R', text)
    text = re.sub(r'(?i)(?<![a-z0-9])V\s*4\s*S(?![a-z0-9])', 'V 四 S', text)
    return re.sub(r'(?i)(?<![a-z])panigani(?![a-z])', 'Panigale', text)

for i, para in enumerate(re.split(r'\n\s*\n', args.script.read_text(encoding='utf-8').strip())):
    render_text = ' '.join(para.splitlines())
    if args.language == 'Chinese':
        render_text = spoken(render_text)
    mx.random.seed(args.seed+i)
    pieces = list(model.generate(text=render_text, ref_audio=str(args.reference_audio.resolve()), ref_text=reference_text,
                                 lang_code=args.language, temperature=.68, top_p=.85,
                                 repetition_penalty=1.08, max_tokens=max(160,len(render_text)*12)))
    samples = np.concatenate([np.asarray(piece.audio).reshape(-1) for piece in pieces])
    if not np.isfinite(samples).all() or len(samples) < .3*rate:
        raise RuntimeError(f'第{i+1}段合成异常')
    edge = min(round(.007*rate),len(samples)//2)
    samples = samples.copy()
    samples[:edge] *= np.linspace(0,1,edge)
    samples[-edge:] *= np.linspace(1,0,edge)
    if i:
        parts.append(np.zeros(round(.19*rate),dtype=np.float32))
    parts.append(samples)
    print(i+1, len(samples)/rate, render_text, flush=True)
signal = np.concatenate(parts)
signal *= min(1.15,.89/max(np.max(np.abs(signal)),1e-8))
wavfile.write(args.output,rate,np.rint(signal*32767).astype(np.int16))
