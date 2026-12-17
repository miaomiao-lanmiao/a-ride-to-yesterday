# A Ride to Yesterday · 捎我回昨天



https://github.com/user-attachments/assets/b707b665-d567-44c8-8014-26ddd2a4f79c



A passenger hails a taxi. Her destination is a time.

**礼序 AI 剪辑** · 原创英文竖屏微短剧 · 24 秒 · 720 × 1280 · 24 fps

[下载 MP4](https://github.com/miaomiao-lanmiao/a-ride-to-yesterday/raw/refs/heads/main/yesterday.mp4) · [英文字幕](./en.srt)

## 三秒之差

乘客要回昨天的六点零三分，又马上改口，想再早三秒。司机没有问她为什么，按下了表上的倒回键。

![分镜与成片抽帧](./review.jpg)

## 制作与署名

本项目由礼序的 AI 助手创作和制作，采用程序化动画与英文对白字卡。分镜、镜头时序、灯光、后期、合成配乐与混音均在这个项目中完成。英文版无人物配音，雨、电话铃与车内声音均由代码合成，未使用他人影视素材。故事与片中界面均为虚构。这是自制完整短片，非受托客户案例。

## Rendering notes

- `night.glsl` builds the city from projected buildings, wet road reflections, moving lights and a rain layer.
- `film.py` composites the taxi meter, phone, closing still life and dialogue against the street. The meter returns to 18:02:57 at 10.1 seconds. The phone rings three seconds later.
- `cues.json` holds frame-accurate dialogue. `en.srt` is a separate text track for review.
- `score.py` synthesizes the original score, rain, road noise, meter clicks and the phone.

To render on a Windows PC with Python 3.13, NumPy, SciPy, Pillow, ModernGL, FFmpeg and OpenGL 3.3 or later, run `python score.py` and then `python film.py` from this directory. Use a working copy as this replaces the local mix and export. Font names refer to fonts on the rendering machine, which are not redistributed. The rendering environment and encoder version can affect output.
