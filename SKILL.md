---
name: make-picture-book
description: 从一组照片/视频或一段场景描述生成定制儿童绘本：先写分镜，再用 ImageGen 逐页出插画，排成「正文上画面、下方一行文字条，封面封底整幅不裁切」的版式，最后输出可翻页的 HTML、PDF、无字原图和带文字的绘本图片。默认 2D 手绘水彩风，可指定 32 种风格（粘土、皮克斯、迪士尼、吉卜力、像素、水墨、折纸等）中的任意一种或混搭。当用户说"做绘本""儿童绘本""亲子绘本""把照片做成绘本""把视频做成绘本""宝宝绘本""定制绘本""照片书""纪念册"，或上传一组家庭/孩子照片希望做成故事书时使用；也用于"换一种风格重做""绘本文字遮挡人物"这类改版需求。
---

# 定制儿童绘本

把一组照片/视频，或一段场景描述，做成一本 1792×1024 的儿童绘本，交付 HTML 翻页书 + PDF + 无字原图 + 带文字的绘本图片。

## 版式（默认）

- **封面、封底**：整幅 1792×1024 画面，不裁切、不加文字条。封面只叠一个标题（`heading`），放在画面空白处。
- **正文**：上方 954px 画面（`object-fit: cover`），下方 70px 米色文字条，居中一行文字，右下角页码。

文字条在画面之外，永远不会压到人物，所以正文页只需要保证**裁切不切头、不切脚**。

需要老版「文字框浮在画面上」的版式时改用 `scripts/build_book.py`，见 `references/layout.md`。

## 交付物

工作目录 `<绘本名>/` 下固定产出：

| 产物 | 路径 | 说明 |
| --- | --- | --- |
| 翻页 HTML | `<绘本名>.html` | 键盘/点击翻页，可直接双击打开 |
| PDF | `<绘本名>.pdf` | 1792×1024 页面，60–90MB 属正常 |
| 无字原图 | `images/` | 封面 `00_cover.png`、正文 `NN.png`、封底 `NN_back.png` |
| 带文字绘本图片 | `PNG/` | `00_封面.png`、`NN.png`、`NN_封底.png` |

保留无损 PNG，默认不压缩（用户偏好保真）。需要小体积时单独再出一份压缩版，不要覆盖原文件。

## 流程

### 1. 确认输入

先问清两件事，一次问完，不要挤牙膏：

- **主角名字、年龄、绘本标题、日期地点**（做封面和文案要用）。
- **风格**：用户没说就用默认的 2D 手绘水彩风，并告知可换 32 种风格里的任意一种。

素材两种情况：

- **有照片/视频**：视频先抽帧再当照片用。
  ```bash
  ffmpeg -i in.mp4 -vf "fps=1/3,scale=1280:-2" frames/%03d.jpg
  ```
  挑出能看清主角正脸的一张作为**角色参考图**，后面每一页都要传。
- **只有场景描述**：没有参考图，人物一致性只能靠一段固定的人物描述字符串。
  这时先问用户要一张主角照片；拿不到就明确告知"人物长相每页可能略有差异"。

### 2. 写分镜

读 `references/story.md`。要点：

- 默认 18 页：封面 1 + 正文 16 + 封底 1，总页数 ≤ 20。
- 一页一个动作，按时间顺序排。
- 文案给 2–6 岁孩子念：短句、口语、**每页一句话**，一行排下（文字条只放一行，超过 38 个全角字就缩写）。
- **插画里不放任何文字**，标题、页码、对话全部由 HTML 叠加。

把分镜先写成一张表给用户过目（页码 / 场景 / 动作 / 文案），确认后再开始出图——出图很贵，改分镜比改图便宜。

### 3. 生成插画

读 `references/styles.md` 拿到风格提示词片段，再逐页调用 ImageGen：

- `size: "1792x1024"`，每页一次调用。
- prompt 用 imagegen 的分段写法，`Style/medium:` 一行**每页一字不差地复用同一段风格片段**，这是全书画风统一的关键。
- 输入图最多 3 张：主角照片（写明 `Image 1 is the character reference; keep the faces, hair, clothing and ages.`）+ 场景照片 +（可选）风格参考图（写明 `Image 2 is a style reference only; do not copy its subject, composition or characters.`）。
- 人物描述字符串每页原样复用，不要逐页改写。
- 返回的是随机文件名，复制改名为 `images/00_cover.png` / `images/NN.png` / `images/NN_back.png`。
- 生成完逐页比对服装和脸，漂移就重生成该页，不要靠改文字硬凑。

用户要在**已有绘本**上换风格时，把原插画当参考图、只改 `Style/medium:` 行重出全套，人物和构图会保持住。

### 4. 排版与裁切

读 `references/layout.md`。默认版式里文字条在画面之外，唯一要核验的是**画面裁切**：正文只显示源图 954px 高，源图是 1024px，所以纵向最多能挪 70px。

写 `book.json`（格式见 `scripts/build_band.py` 文件头），然后：

```bash
python3 scripts/build_band.py book.json --out <绘本名>.html
python3 scripts/shoot_pages.py <绘本名>.html --out shots --full
python3 scripts/contact_sheet.py shots/sheet.png --dir shots --cols 3
```

`build_band.py` 会打印每页可见的源图行号窗口（如 `35 - 989`），先拿它核对裁切。

**然后必须看图核验，不要凭坐标推断"应该没问题"**——构图在生成时会有偏移：

1. Read 联系表，看清每页人物在哪。
2. 拿不准的页单独 Read 原图，量出头顶和脚底所在的行号。
3. 头顶或脚被切到就调该页的 `focus`（`0%` 露顶、`100%` 露底）。
4. 内容纵向超过 954px 时 `focus` 也救不回来，**重出该页**，并在 prompt 的 `Composition/framing` 里写明上下留空、主体完整在画面内。
5. 改完重新截图复验，确认后再导出。

### 5. 导出

```bash
python3 scripts/export_book.py <绘本名>.html --pdf <绘本名>.pdf --png-dir PNG
```

脚本会核对 PDF 页数与 HTML 一致、打印 MediaBox、导出 1792×1024 的 PNG 并按正文页码重命名。

## 脚本

| 脚本 | 作用 |
| --- | --- |
| `scripts/build_band.py` | `book.json` → 默认版式翻页 HTML（正文上画面下文字条），并打印每页可见的源图行号窗口 |
| `scripts/build_book.py` | `book.json` → 老版翻页 HTML（文字框浮在画面上），并打印每页文字框矩形 |
| `scripts/shoot_pages.py` | 逐页截图（`#p=N` 深链）。`--full` 去掉导航条、书铺满 1792×1024 窗口，与导出页逐像素一致；排版核验一律加 `--full` |
| `scripts/contact_sheet.py` | 把截图拼成联系表 |
| `scripts/export_book.py` | HTML → PDF + 逐页 PNG |

页码有两套编号，别混：`shoot_pages.py --pages` 把封面算第 1 页（正文第 k 页 = k+1）；
`export_book.py` 的 PNG 按正文页码命名（封面 `00_封面.png`，正文 `01.png`）。所以截图 `p04.png` 对应导出图 `03.png`。

Chrome 不在标准路径时用 `CHROME=/path/to/chrome` 指定。导出 PNG 需要 `pdftoppm`（poppler）。

## 硬性规则

- 正文裁切不切头、不切脚；封面标题放空白处，别压脸。
- 文字条只放一行，放不下就缩写文案，不要加行。
- 不用 `max-width` 让浏览器自动折行，一律 `white-space: nowrap`，框宽才可控。
- 插画里不生成文字。
- 不为了塞文字去挪人物，改文案。
- 每页风格片段完全一致。
- 总页数 ≤ 20。

## 参考实现

`examples/` 下有两套完整成品，都用默认版式，可直接打开看效果，也可拿 `book.json` 重跑脚本验证流程：

- `examples/watercolor/` — 默认 2D 手绘水彩彩铅风（`book.json` + `book.html` + 18 张原图）
- `examples/clay/` — 粘土风（同一套分镜换风格重出，裁切窗口按新构图重排）

两套的 `book.html` 都由 `scripts/build_band.py` 生成。

## 资源

- `references/story.md` — 分镜、主角一致性、文案、封面封底、落盘命名规则
- `references/layout.md` — 默认版式的画面/文字条几何、裁切窗口算法、已踩过的坑；老版浮层文字框规则
- `references/styles.md` — 32 种风格的提示词片段与注意事项，默认水彩预设，风格混搭写法
- `references/style-images/` — 32 张风格参考图（`NN-<slug>.jpg`）+ `_index.json`
- `assets/book-band-template.html` — 默认版式模板（`{{TITLE}}`、`{{TOTAL}}`、`__PIC_PCT__`、`__BAND_PCT__`、`<!--PAGES-->`）
- `assets/book-template.html` — 老版浮层文字框模板（`{{TITLE}}`、`{{TOTAL}}`、`<!--PAGES-->`）
