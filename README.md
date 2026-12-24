# make-picture-book

> 从一组照片/视频，或一段场景描述，生成一本定制儿童绘本。
> 输出可翻页 HTML、PDF、无字原图、带文字的绘本图片。默认 2D 手绘水彩风，可指定 32 种风格中的任意一种或混搭。

![默认水彩风绘本预览](docs/watercolor-1.jpg)

## 这是什么

一个跨平台安装的 skill，给它一组家庭照片或一段视频，它会：

1. 提炼活动线，写出分镜和给 2–6 岁孩子念的文案；
2. 逐页调用 ImageGen 生成插画，用固定的人物描述和风格片段保证全书画风统一、主角不走样；
3. 排版：默认把文案放在画面下方的文字条里，文字条在画面之外，**永远不会压到人物**；也可以让文案不在底部，放到画面的空白处，**不遮挡画面主体**即可；
4. 输出翻页 HTML、PDF、无字原图和带文字的绘本图片。

也可以在已有绘本上「换一种风格重做」：把原插画当参考图、只改风格片段重出全套，人物和构图会保持住。

## 快速开始

```bash
git clone https://github.com/acelit/make-picture-book.git ~/.qoder/skills/make-picture-book
```

重启会话或执行 `/skills reload` 后，用 `/make-picture-book` 调用；`/skills list` 可确认已加载。

依赖：Python 3 + Pillow（拼联系表）、Chrome/Chromium（截图与导出 PDF）、poppler 的 `pdftoppm`（导出 PNG）、ffmpeg（视频抽帧，可选）。
Chrome 不在标准路径时用 `CHROME=/path/to/chrome` 指定。

## 实测产出：两本跑通的绘本

《之之两岁啦》——同一套分镜（18 页：封面 1 + 正文 16 + 封底 1）、同一套文案，两种风格，都用默认版式完整跑通并导出。

### 1. 默认风格 · 2D 手绘水彩绘本风

![水彩版 1–9 页](docs/watercolor-1.jpg)

![水彩版 10–18 页](docs/watercolor-2.jpg)

### 2. 粘土风（Clay Style）

![粘土版 1–9 页](docs/clay-1.jpg)

![粘土版 10–18 页](docs/clay-2.jpg)

### 两版对比

| | 默认水彩风 | 粘土风 |
| --- | --- | --- |
| 风格编号 | 13 水彩 + 15 彩铅（默认预设） | 01 粘土风 |
| 页数 | 18（封面 1 + 正文 16 + 封底 1） | 18（同上） |
| 页面尺寸 | 1792×1024（7:4） | 1792×1024（7:4） |
| 版式 | 封面封底整幅不裁切；正文上 954px 画面 + 下 70px 文字条 | 同上 |
| 无字原图 | 18 张，66.6 MB | 18 张，53.4 MB |
| PDF | 18 页，72.5 MB | 18 页，64.1 MB |
| 带文字绘本图片 | 18 张，50.5 MB | 18 张，37.2 MB |
| 调过 `focus` 的页 | 4 页（02 / 04 / 09 / 11） | 6 页（06 / 09 / 10 / 14 / 15 / 16） |

两版的分镜、文案、人物完全相同，只有画风不同。因为文字条在画面之外，两版都不需要为文字挪人物，
只需要按各自构图调 `focus`，保证正文那 954px 的裁切窗口不切头、不切脚。

仓库里的 `examples/watercolor/` 和 `examples/clay/` 各含 `book.json`（分镜、文案与 `focus`）、`book.html`（翻页书）
和 18 张原图，可直接打开看效果，也可重跑脚本验证流程：

```bash
python3 scripts/build_band.py examples/watercolor/book.json --out examples/watercolor/book.html
python3 scripts/shoot_pages.py examples/watercolor/book.html --out shots --full
python3 scripts/export_book.py examples/watercolor/book.html --pdf out.pdf --png-dir out
```

两套的 `book.html` 都由 `scripts/build_band.py` 生成，与实际交付的成品只差画面/文字条高度百分比的小数位
（模板写 4 位 `93.1641%` / `6.8359%`，成品是 2 位 `93.16%` / `6.84%`，换算后都是 954px / 70px）。

### 老版实例：文案不在底部（浮层文字框）

《杭钢公园一日游 · 之之和爸爸》——同一套分镜（18 页：封面 1 + 正文 16 + 封底 1），水彩与粘土两种风格。
文案是浮在画面上的文字框，**不都在底部**：画面下半部被人物或道具占住时，就把框挪到画面空白处。

![水彩版 封面 + 01–08 页](docs/overlay-watercolor-1.jpg)

![水彩版 09–16 页 + 封底](docs/overlay-watercolor-2.jpg)

![粘土版 封面 + 01–08 页](docs/overlay-clay-1.jpg)

![粘土版 09–16 页 + 封底](docs/overlay-clay-2.jpg)

水彩版里文案不在底部的页：

| 页 | 位置 | 文案 | 画面下半部 |
| --- | --- | --- | --- |
| 04 | 顶部居中 `left:37cqw; top:1.5cqw` | 爸爸带之之坐上小火车。车厢是木头做的。 | 台阶和铁轨 |
| 05 | 右上 `tr` | 呜——呜——小火车开动啦！ | 车厢和车窗里的人 |
| 06 | 右上 `tr` | 之之趴在窗边，外面的树一棵一棵跑过去。 | 窗框和趴在窗边的之之 |
| 08 | 顶部居中 `left:30cqw; top:2.5cqw` | 小火车到站了。之之挥挥手：再见，小火车！ | 站台、小火车和父女俩 |
| 11 | 右上 `tr`（`top:1.2cqw`） | 之之把最漂亮的叶子送给爸爸。爸爸说：谢谢你！ | 蹲在右下角的爸爸 |
| 14 | 左上 `tl` | 前面停着一辆大火车头。之之抬起头：哇，好高呀！ | 火车头和铁轨 |

粘土版构图不同：04 的框挪到 `left:39.5cqw`，09 从右下 `br` 改到左上 `tl`，其余页与水彩版一致。

仓库里的 `examples/overlay-watercolor/` 和 `examples/overlay-clay/` 各含 `book.json`（分镜、文案与每页 `pos`）、
`book.html` 和 18 张原图，可直接打开看效果，也可重跑脚本验证流程：

```bash
python3 scripts/build_book.py examples/overlay-watercolor/book.json --out examples/overlay-watercolor/book.html
python3 scripts/shoot_pages.py examples/overlay-watercolor/book.html --out shots --full
```

## 支持的 32 种风格

每种风格都配了一张参考图（`references/style-images/`）和一段可直接复用的英文提示词片段。
风格片段在**每一页**的 ImageGen prompt 里必须一字不差地复用，这是全书画风统一的关键。

### 默认预设：2D 手绘水彩绘本风

不指定风格时使用，是 13 水彩风 + 15 彩铅风的组合：

```
hand-painted watercolour and coloured-pencil picture-book illustration, soft transparent washes with visible paper grain, delicate hand-drawn outlines, warm gentle palette, gentle storybook mood
```

### 风格总览

<table>
<tr><td align="center"><img src="references/style-images/01-clay-style.jpg" width="200" alt="粘土风"><br><b>01 粘土风</b><br><sub>Clay Style</sub></td><td align="center"><img src="references/style-images/02-pixar-style.jpg" width="200" alt="皮克斯3D风"><br><b>02 皮克斯3D风</b><br><sub>Pixar Style</sub></td><td align="center"><img src="references/style-images/03-blind-box-style.jpg" width="200" alt="潮玩盲盒风"><br><b>03 潮玩盲盒风</b><br><sub>Blind Box Style</sub></td><td align="center"><img src="references/style-images/04-felt-style.jpg" width="200" alt="羊毛毡风"><br><b>04 羊毛毡风</b><br><sub>Felt Style</sub></td></tr>
<tr><td align="center"><img src="references/style-images/05-lego-style.jpg" width="200" alt="乐高积木风"><br><b>05 乐高积木风</b><br><sub>Lego Style</sub></td><td align="center"><img src="references/style-images/06-diorama-style.jpg" width="200" alt="微缩模型风"><br><b>06 微缩模型风</b><br><sub>Diorama Style</sub></td><td align="center"><img src="references/style-images/07-ghibli-style.jpg" width="200" alt="吉卜力风"><br><b>07 吉卜力风</b><br><sub>Ghibli Style</sub></td><td align="center"><img src="references/style-images/08-anime-style.jpg" width="200" alt="日系动漫风"><br><b>08 日系动漫风</b><br><sub>Anime Style</sub></td></tr>
<tr><td align="center"><img src="references/style-images/09-manga-style.jpg" width="200" alt="日式漫画风"><br><b>09 日式漫画风</b><br><sub>Manga Style</sub></td><td align="center"><img src="references/style-images/10-disney-style.jpg" width="200" alt="迪士尼动画风"><br><b>10 迪士尼动画风</b><br><sub>Disney Style</sub></td><td align="center"><img src="references/style-images/11-dreamworks-3d.jpg" width="200" alt="梦工厂3D动画风"><br><b>11 梦工厂3D动画风</b><br><sub>DreamWorks 3D</sub></td><td align="center"><img src="references/style-images/12-chibi-style.jpg" width="200" alt="Q版萌系风"><br><b>12 Q版萌系风</b><br><sub>Chibi Style</sub></td></tr>
<tr><td align="center"><img src="references/style-images/13-watercolor.jpg" width="200" alt="水彩风"><br><b>13 水彩风</b><br><sub>Watercolor</sub></td><td align="center"><img src="references/style-images/14-oil-painting.jpg" width="200" alt="油画风"><br><b>14 油画风</b><br><sub>Oil Painting</sub></td><td align="center"><img src="references/style-images/15-colored-pencil.jpg" width="200" alt="彩铅风"><br><b>15 彩铅风</b><br><sub>Colored Pencil</sub></td><td align="center"><img src="references/style-images/16-ink-wash.jpg" width="200" alt="水墨风"><br><b>16 水墨风</b><br><sub>Ink Wash</sub></td></tr>
<tr><td align="center"><img src="references/style-images/17-gouache.jpg" width="200" alt="水粉风"><br><b>17 水粉风</b><br><sub>Gouache</sub></td><td align="center"><img src="references/style-images/18-impressionism.jpg" width="200" alt="印象派风"><br><b>18 印象派风</b><br><sub>Impressionism</sub></td><td align="center"><img src="references/style-images/19-paper-cut-style.jpg" width="200" alt="纸雕风"><br><b>19 纸雕风</b><br><sub>Paper Cut Style</sub></td><td align="center"><img src="references/style-images/20-origami-style.jpg" width="200" alt="折纸风"><br><b>20 折纸风</b><br><sub>Origami Style</sub></td></tr>
<tr><td align="center"><img src="references/style-images/21-embroidery-style.jpg" width="200" alt="刺绣风"><br><b>21 刺绣风</b><br><sub>Embroidery Style</sub></td><td align="center"><img src="references/style-images/22-crochet-style.jpg" width="200" alt="钩织风"><br><b>22 钩织风</b><br><sub>Crochet Style</sub></td><td align="center"><img src="references/style-images/23-pixel-art.jpg" width="200" alt="像素风"><br><b>23 像素风</b><br><sub>Pixel Art</sub></td><td align="center"><img src="references/style-images/24-low-poly.jpg" width="200" alt="低多边形风"><br><b>24 低多边形风</b><br><sub>Low Poly</sub></td></tr>
<tr><td align="center"><img src="references/style-images/25-isometric.jpg" width="200" alt="等距视角风"><br><b>25 等距视角风</b><br><sub>Isometric</sub></td><td align="center"><img src="references/style-images/26-cyberpunk.jpg" width="200" alt="赛博朋克风"><br><b>26 赛博朋克风</b><br><sub>Cyberpunk</sub></td><td align="center"><img src="references/style-images/27-flat-illustration.jpg" width="200" alt="扁平插画风"><br><b>27 扁平插画风</b><br><sub>Flat Illustration</sub></td><td align="center"><img src="references/style-images/28-line-art.jpg" width="200" alt="极简线条风"><br><b>28 极简线条风</b><br><sub>Line Art</sub></td></tr>
<tr><td align="center"><img src="references/style-images/29-pop-art.jpg" width="200" alt="波普艺术风"><br><b>29 波普艺术风</b><br><sub>Pop Art</sub></td><td align="center"><img src="references/style-images/30-vintage-poster.jpg" width="200" alt="复古海报风"><br><b>30 复古海报风</b><br><sub>Vintage Poster</sub></td><td align="center"><img src="references/style-images/31-cinematic.jpg" width="200" alt="电影感风"><br><b>31 电影感风</b><br><sub>Cinematic</sub></td><td align="center"><img src="references/style-images/32-photorealism.jpg" width="200" alt="超写实摄影风"><br><b>32 超写实摄影风</b><br><sub>Photorealism</sub></td></tr>
</table>

### 提示词速查表

| 编号 | 风格 | 类别 | 提示词片段（每一页原样复用，不要改写） |
| --- | --- | --- | --- |
| 01 | 粘土风<br>Clay Style | 3D立体与玩具质感 | `handcrafted plasticine and polymer clay, stop-motion miniature diorama look, soft matte clay surfaces with visible fingerprints and tool marks, rounded chunky forms, tactile handmade charm` |
| 02 | 皮克斯3D风<br>Pixar Style | 3D立体与玩具质感 | `Pixar-style 3D animated film render, big expressive eyes, soft subsurface skin, cinematic 3D lighting, rich colour, polished stylised characters` |
| 03 | 潮玩盲盒风<br>Blind Box Style | 3D立体与玩具质感 | `designer vinyl toy blind-box figure look, big head on a small body, glossy moulded plastic, clean studio lighting, collectible figurine finish` |
| 04 | 羊毛毡风<br>Felt Style | 3D立体与玩具质感 | `needle-felted wool craft, fuzzy fibre texture, soft handmade plush look, slightly imperfect stitched shapes, gentle matte lighting` |
| 05 | 乐高积木风<br>Lego Style | 3D立体与玩具质感 | `built from interlocking plastic toy bricks, studded surfaces, bright primary colours, blocky stepped shapes, toy photography` |
| 06 | 微缩模型风<br>Diorama Style | 3D立体与玩具质感 | `miniature scale model diorama, handcrafted tiny world, shallow depth of field, macro photography, rich small-scale detail` |
| 07 | 吉卜力风<br>Ghibli Style | 动漫与电影动画 | `hand-painted anime film background look, soft watercolour washes, warm healing atmosphere, gentle natural light, simple expressive characters` |
| 08 | 日系动漫风<br>Anime Style | 动漫与电影动画 | `Japanese anime illustration, clean confident line art, large expressive eyes, vivid flat-shaded colour, cel shading` |
| 09 | 日式漫画风<br>Manga Style | 动漫与电影动画 | `black-and-white manga page art, ink line work, screentone shading, hatching, panel-style composition` |
| 10 | 迪士尼动画风<br>Disney Style | 动漫与电影动画 | `classic fairy-tale animated feature look, exaggerated friendly expressions, strong character silhouettes, bright warm colour` |
| 11 | 梦工厂3D动画风<br>DreamWorks 3D | 动漫与电影动画 | `expressive 3D animated comedy film look, exaggerated lively expressions, stylised sculpted characters, soft cinematic lighting` |
| 12 | Q版萌系风<br>Chibi Style | 动漫与电影动画 | `chibi proportion, big head on a tiny body, simplified cute features, soft rounded shapes, sticker-like clean outlines` |
| 13 | 水彩风<br>Watercolor | 绘画与传统艺术 | `hand-painted watercolour illustration, transparent washes, natural bleeding edges, visible paper grain, soft fresh colour` |
| 14 | 油画风<br>Oil Painting | 绘画与传统艺术 | `thick impasto oil painting, visible palette-knife and brush strokes, rich layered colour, textured canvas` |
| 15 | 彩铅风<br>Colored Pencil | 绘画与传统艺术 | `coloured pencil drawing, fine layered hatching, visible paper tooth, soft gentle colour, delicate hand-drawn lines` |
| 16 | 水墨风<br>Ink Wash | 绘画与传统艺术 | `Chinese ink wash painting, graded ink tones, generous empty space, soft wet-on-wet bleeding, restrained palette with subtle colour accents` |
| 17 | 水粉风<br>Gouache | 绘画与传统艺术 | `gouache illustration, opaque matte colour, flat saturated shapes, soft dry-brush edges, picture-book feel` |
| 18 | 印象派风<br>Impressionism | 绘画与传统艺术 | `impressionist painting, loose visible brush strokes, emphasis on light and atmosphere, broken colour, soft edges` |
| 19 | 纸雕风<br>Paper Cut Style | 手工艺与纸艺 | `layered paper-cut craft, stacked cut paper sheets with soft drop shadows, clear depth between layers, limited palette` |
| 20 | 折纸风<br>Origami Style | 手工艺与纸艺 | `folded paper origami, crisp geometric facets, visible creases, clean angular shapes, paper texture` |
| 21 | 刺绣风<br>Embroidery Style | 手工艺与纸艺 | `hand embroidery on linen, satin and running stitches, thread texture, fabric weave background, handmade sewn look` |
| 22 | 钩织风<br>Crochet Style | 手工艺与纸艺 | `amigurumi crochet, visible yarn stitches, soft rounded stuffed shapes, chunky handmade yarn texture` |
| 23 | 像素风<br>Pixel Art | 数字艺术与游戏 | `16-bit pixel art, visible square pixels, limited colour palette, crisp dithering, retro game sprite look` |
| 24 | 低多边形风<br>Low Poly | 数字艺术与游戏 | `low-poly 3D render, faceted geometric surfaces, flat shaded triangles, clean simple lighting` |
| 25 | 等距视角风<br>Isometric | 数字艺术与游戏 | `isometric 45-degree view, miniature isometric game map, clean geometric shapes, soft ambient occlusion` |
| 26 | 赛博朋克风<br>Cyberpunk | 数字艺术与游戏 | `cyberpunk neon aesthetic, glowing magenta and cyan lights, dark moody atmosphere, futuristic details` |
| 27 | 扁平插画风<br>Flat Illustration | 平面设计与插画 | `flat vector illustration, simple solid colour shapes, minimal shading, clean modern composition` |
| 28 | 极简线条风<br>Line Art | 平面设计与插画 | `minimal monoline drawing, single-weight continuous outlines, sparse detail, mostly white space, one accent colour` |
| 29 | 波普艺术风<br>Pop Art | 平面设计与插画 | `pop art, bold halftone dots, thick black outlines, high-saturation clashing colours, retro comic print feel` |
| 30 | 复古海报风<br>Vintage Poster | 平面设计与插画 | `vintage travel poster, aged paper, print grain, limited retro palette, flat shapes with subtle texture` |
| 31 | 电影感风<br>Cinematic | 摄影与真实质感 | `cinematic film still, dramatic composition, shallow depth of field, colour grading, moody volumetric light` |
| 32 | 超写实摄影风<br>Photorealism | 摄影与真实质感 | `photorealistic photograph, natural skin and material texture, realistic lighting and optics, true-to-life detail` |

### 使用注意

- **09 日式漫画风**：黑白无彩色，做绘本前先跟用户确认。
- **16 水墨风**：人物细节少，主角辨识度靠服装和发型撑着。
- **23 像素风**：像素化后人物表情细节会丢失，页数不宜多。
- **24 低多边形风**：几何切面会把人脸切成平面，慎用于特写页。
- **25 等距视角风**：固定 45° 俯视，构图受限，适合全景页。
- **26 赛博朋克风**：科技暗黑氛围，与儿童绘本基调冲突，使用前确认。
- **28 极简线条风**：极简线条，人物辨识度低，建议只做单色点缀。
- **31 电影感风**：电影感偏写实，2D 人物感会减弱。
- **32 超写实摄影风**：照片级写实，等于把照片重拍一遍，通常不是绘本想要的。

### 风格混搭

把两段片段用逗号拼接，例如「粘土 + 圣诞节」=
`handcrafted plasticine and polymer clay, ... , christmas theme`。拼接后仍要每页完全一致。

### 参考图怎么用

参考图可作为 ImageGen 的**第二张输入图**，并在 prompt 里写明
`Image 2 is a style reference only; do not copy its subject, composition or characters.`
如果参考图的主体明显会被带进画面（人物、动物、特殊场景），就**不要**传图，只靠文字片段。

## 输入与产出

| 输入 | 说明 |
| --- | --- |
| 一组照片 | 挑一张能看清主角正脸的作为角色参考图，后续每页都传 |
| 一段视频 | 先抽帧再当照片用：`ffmpeg -i in.mp4 -vf "fps=1/3,scale=1280:-2" frames/%03d.jpg` |
| 一段场景描述 | 没有参考图，人物一致性只能靠固定描述字符串；建议先要一张主角照片 |
| 风格 | 可选，32 种之一或混搭；不指定用默认水彩风 |

| 产出 | 路径 | 说明 |
| --- | --- | --- |
| 翻页 HTML | `<绘本名>.html` | 键盘/点击翻页，双击即可打开 |
| PDF | `<绘本名>.pdf` | 1792×1024 页面 |
| 无字原图 | `images/` | 封面 `00_cover.png`、正文 `NN.png`、封底 `NN_back.png` |
| 带文字绘本图片 | `PNG/` | `00_封面.png`、`NN.png`、`NN_封底.png` |

保留无损 PNG，默认不压缩；需要小体积时单独再出一份压缩版，不覆盖原文件。

## 工作流程

1. **确认输入**：主角名字、年龄、绘本标题、日期地点、风格，一次问完。
2. **写分镜**：一页一个动作，按时间顺序；文案短句、口语、**每页一句话**，一行排下（文字条只有一行，超过 38 个全角字就缩写）。先把分镜表给用户过目再出图——改分镜比改图便宜。
3. **生成插画**：逐页 ImageGen，`size: "1792x1024"`；输入图最多 3 张（主角照片 + 场景照片 + 风格参考图）；插画里**不放任何文字**，标题、页码、对话全部由 HTML 叠加。生成后逐页比对服装和脸，漂移就重生成该页。
4. **排版与裁切**：写 `book.json` → `build_band.py` → `shoot_pages.py --full` → `contact_sheet.py`，然后**看图核验**：联系表 → 拿不准的页单独 Read 原图量头顶和脚底所在的行号 → 头顶或脚被切到就调该页的 `focus` → 重新截图复验。不要凭坐标推断「应该没问题」，构图在生成时会有偏移。
5. **导出**：`export_book.py` 一次出 PDF 和逐页 PNG，并核对页数与页面尺寸。

## 版式与裁切规则

### 默认版式：上画面 + 下文字条

| 页 | 画面 | 文字 |
| --- | --- | --- |
| 封面 | 整幅 1792×1024，不裁切 | 无文字条；只在空白处叠一个标题 |
| 正文 | 上方 954px（`object-fit: cover`） | 下方 70px 米色文字条，居中一行，右下角页码 |
| 封底 | 整幅 1792×1024，不裁切 | 无 |

文字条在画面之外，**永远不会压到人物**，所以正文页要核验的只有一件事：裁切有没有切到头或脚。

源图 1024px 高，正文只显示 954px，纵向最多能挪 70px。`focus` 的纵向百分比决定窗口位置：
`y0 = round((1024 - 954) * fy)`，可见窗口 = `[y0, y0 + 954]`。

| `focus` | 可见行 | 用途 |
| --- | --- | --- |
| `"50% 0%"` | 0 – 954 | 主体贴顶（气球、彩灯顶到边） |
| `"50% 50%"`（默认） | 35 – 989 | 上下各裁 35px |
| `"50% 100%"` | 70 – 1024 | 主体贴底（礼物盒、脚） |

`build_band.py` 会把每页的可见行号窗口打印出来，先拿它核对，再看图。

文字条：`font-size: 2.2cqw; letter-spacing: .04em; line-height: 1.4; padding: 0 6cqw; white-space: nowrap`。
一行，1792px 宽下可用约 1577px，一个全角字约 41px → **最多约 38 个全角字**（半角按 0.5 个字算）。
放不下就缩写文案，**不要加行**——文字条只有一行高，加行会溢出。

几条硬规则：

- 正文裁切不切头、不切脚；脚底被切到鞋底边缘也要修。气球、彩灯、桌腿这类道具被裁掉一点无妨。
- 内容纵向超过 954px 时 `focus` 救不回来，**重出该页**，并在 prompt 的 `Composition/framing` 里写明上下留空、主体完整在画面内。
- 封面标题放空白处，别压脸。
- 不用 `max-width` 让浏览器自动折行，一律 `white-space: nowrap`。
- 像素启发式（按行取中位数、按亮度找头发/鞋底）在这类图上不可靠；可靠做法是 Read 局部放大图 + 画行号网格线，肉眼量行号。

### 老版：浮层文字框

文案**默认放在底部**；底部会压到人物或放不下时，也可以**不在底部**，把文字框放到画面的空白处
（天空、窗外、地面、树叶、车窗、路面），只要**不遮挡画面主体**（不压脸、不压身体、不压手脚）即可。
实例见上文「老版实例：文案不在底部」。

需要「文字框浮在画面上」的版式时改用 `scripts/build_book.py`。文字框是唯一会遮挡画面的东西，
规则目标是**永远落在画面的空白区**。

所有尺寸用 `cqw`（1cqw = 书框宽度的 1%），导出时书框宽 1792px：

| 量 | 公式（cqw） | 1792px 宽下的像素 |
| --- | --- | --- |
| 框宽 | `N × 2.29 + 4.4`，N = 最长一行的字数 | 例：13 字 → 34.2cqw → 577px |
| 框高 | `2.3 + L × 3.41`，L = 行数 | 2 行 ≈ 163px，3 行 ≈ 224px |

半角字符（数字、字母）按 0.5 个字算。预设四角类：`tl` 左上、`tr` 右上、`bl` 左下、`br` 右下（`left`/`right: 3cqw`，`top: 3cqw` 或 `bottom: 4cqw`；底部留 4cqw 是为了避开右下角页码）。四角都放不下时用内联坐标，如 `style="left:39.5cqw; top:1.5cqw"`。

- 底部的框最容易压到脚，人物站在画面下半部时优先选 `tl` / `tr`。
- 文字框和人物「贴边」也算不合格，留出肉眼能分辨的空隙。
- **不要**为了塞下文字框去挪人物，改文案。

## 目录结构

```
make-picture-book/
├── SKILL.md                      技能主文件（Qoder 读取 name + description 决定何时触发）
├── README.md                     本文件
├── assets/
│   ├── book-band-template.html   默认版式模板（{{TITLE}} / {{TOTAL}} / __PIC_PCT__ / __BAND_PCT__ / <!--PAGES-->）
│   └── book-template.html        老版浮层文字框模板（{{TITLE}} / {{TOTAL}} / <!--PAGES-->）
├── scripts/
│   ├── build_band.py             book.json → 默认版式翻页 HTML，并打印每页可见的源图行号窗口
│   ├── build_book.py             book.json → 老版翻页 HTML，并打印每页文字框矩形
│   ├── shoot_pages.py            逐页截图（#p=N 深链），--full 与导出页逐像素一致
│   ├── contact_sheet.py          把截图拼成联系表
│   └── export_book.py            HTML → PDF + 逐页 PNG
├── references/
│   ├── story.md                  分镜、主角一致性、文案、封面封底、落盘命名
│   ├── layout.md                 默认版式几何与裁切窗口算法、老版文字框公式、踩过的坑
│   ├── styles.md                 32 种风格的提示词片段与注意事项
│   └── style-images/             32 张风格参考图 + _index.json
├── examples/
│   ├── watercolor/               《之之两岁啦》水彩风成品（book.json + book.html + 18 张原图）
│   ├── clay/                     《之之两岁啦》粘土风成品（同上）
│   ├── overlay-watercolor/       《杭钢公园一日游》水彩风成品（老版浮层文字框，文案不都在底部）
│   └── overlay-clay/             《杭钢公园一日游》粘土风成品（同上）
└── docs/                         本 README 用的预览图
```

## 脚本

| 脚本 | 作用 |
| --- | --- |
| `scripts/build_band.py` | `book.json` → 默认版式翻页 HTML（正文上画面下文字条），并打印每页可见的源图行号窗口 |
| `scripts/build_book.py` | `book.json` → 老版翻页 HTML（文字框浮在画面上），并打印每页文字框矩形（cqw 与 1792px 两种单位） |
| `scripts/shoot_pages.py` | 逐页截图。`--full` 去掉导航条、书铺满 1792×1024 窗口，与导出页逐像素一致；排版核验一律加 `--full` |
| `scripts/contact_sheet.py` | 把截图拼成联系表，`--cols` / `--width` / `--label` |
| `scripts/export_book.py` | HTML → PDF + 逐页 PNG，核对页数与 MediaBox |

`--full` 必须配默认的 1792×1024 窗口：导出页是 1792×1024（7:4，不是 16:9），换尺寸会把书拉伸。

页码有两套编号，别混：`shoot_pages.py --pages` 把封面算第 1 页（正文第 k 页 = k+1）；`export_book.py` 的 PNG 按正文页码命名（封面 `00_封面.png`，正文 `01.png`）。所以截图 `p04.png` 对应导出图 `03.png`。

## 已知限制

- 只有场景描述、没有主角照片时，人物长相每页可能略有差异。
- 09 日式漫画风是黑白、26 赛博朋克风与儿童绘本基调冲突、32 超写实摄影风基本等于把照片重拍一遍——这几种要先跟用户确认。
- 23 像素风会丢表情细节，24 低多边形风会把人脸切成平面，16 水墨风人物细节少、辨识度靠服装和发型撑着。
- PDF 60–90 MB 属正常体积（无损 PNG 原图），不压缩。
