# 摩托车视频制作

把一个车型选题、一份定稿或一段亲录，做成有真实声浪、双语字幕的摩托车解说视频。可以只做口播粗剪、只看分镜，也可以一路做到 Remotion 预览、成片和封面。

[下载技能 ZIP](https://lsk040708.github.io/motorcycle-narration-video/motorcycle-narration-video.zip) · [查看制作流程](SKILL.md) · [配镜与返修示例](references/制作复盘.md)

## 安装到 Codex

把 ZIP 交给能访问本地文件的 Codex，说“请安装压缩包里的《摩托车视频制作》技能”。也可以解压后，把里面的 `motorcycle-narration-video` 文件夹放进当前项目的 `.agents/skills/` 目录。打开该项目的新对话即可使用。以后更新时替换同名技能目录，拍摄素材和个人参考录音请放在自己的单期工程里。

第一次可以直接说：

> 用《摩托车视频制作》把这份稿做成视频。先剪我附的录音，给我听，再配画面。

若只有选题，可以先要求核对车型并写 80 秒口播稿。若只有定稿，可以提供自己的参考干声与逐字转写，或指定本机已有的常规音色。先用一条包含车型名和马力数字的短句试听。

## 运行配套脚本

已有录音可直接走气口粗剪。分镜检查脚本只需要 Python 3。执行前把 `SKILL_DIR` 设为解压后的技能路径，在单期工程中运行：

```sh
python3 "$SKILL_DIR/scripts/check_shots.py" visuals/storyboard.json audio/aligned_script.json preview/public
```

**可选的本地音色合成**适用于装好 MLX、mlx-audio、NumPy、SciPy 的 Apple 芯片 Mac。准备一个支持参考音色合成的本地 MLX Qwen3-TTS Base 模型目录、一段已授权的干净人声和逐字转写。在能导入这些包的 Python 环境运行，将示例路径换成自己的文件。可按下列本地验证环境选择依赖版本：Python 3.12、mlx-audio 0.6.5、mlx 0.32.4。

```sh
mkdir -p audio
python3 "$SKILL_DIR/scripts/narrate.py" audio/口播.txt audio/初版.wav --model "/path/to/local-model" --reference-audio raw/reference.wav --reference-text raw/reference.txt
```

用 `--language English` 可单独补录英文词组。其他系统可提供亲录或使用自己的配音工具生成 WAV，之后沿用同一套字幕、配镜、混音流程。视频预览与导出使用接收方环境的 Remotion 和媒体工具。技能包内包含工作流与辅助脚本，录音、素材和模型由每位创作者自行准备。
