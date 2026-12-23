# 分镜与文案规则

## 规格

- 16:9，ImageGen 一律用 `size: "1792x1024"`。
- 总页数 ≤ 20。默认结构：封面 1 + 正文 16 + 封底 1 = 18 页。
- 画面里**不放任何文字**（标题、页码、对话都由 HTML 叠加），避免生图模型把字画错。

## 从素材到分镜

1. **清点素材**：列出用户给的照片/视频，按拍摄顺序排。
2. **视频先抽帧**：
   ```bash
   ffmpeg -i in.mp4 -vf "fps=1/3,scale=1280:-2" frames/%03d.jpg
   ```
   抽完再当照片用。
3. **提炼活动线**：按时间顺序列出做了什么（坐小火车、走铁轨、捡树叶……）。
4. **一页一个动作**：一页只讲一件事，不要把两个动作塞进同一页。
5. **每页定四件事**：场景 + 动作 + 景别（近/中/远）+ 文字。

## 主角一致性

这是整套流程里最容易翻车的地方。

- 从照片里提炼一段**固定的人物描述**，每页 prompt 原样复用，不要逐页改写。例：
  `a toddler boy about two years old wearing a cream bear-ear knit hat, a cream bear-pattern sweater, a gingham bib, navy star-print trousers and white sneakers; his father with short black hair, a black sweater, dark grey trousers and grey sneakers`
- 每次 ImageGen 都把主角的参考照片作为**第一张输入图**，并在 prompt 里写明
  `Image 1 is the character reference; keep the faces, hair, clothing and ages.`
- 一页最多 3 张输入图：主角照片 + 场景照片 +（可选）风格参考图。
- 生成后逐页比对服装和脸，发现漂移就重生成该页，不要靠改文字硬凑。

## 文案

- 给 2–6 岁孩子念的：短句、口语、允许重复和象声词（呜——呜——、哗啦）。
- 称呼用名字，不用"宝宝""小朋友"。
- 每页 1–3 句，拆成 2–3 行，**每行 ≤ 14 字**，用 `<br>` 手动断行。
- 句子长度先服从画面：文字框放不下就缩短句子，不要缩小字号。
- 结尾页要有情绪落点（例：「明天还要来！」）。
- 页码从正文第 1 页开始编，封面和封底不编号。

## 封面与封底

- **封面**：主角 + 主题元素（例：父子 + 铁轨上的火车）。标题放天空或空白处，别压脸。
- **封底**：留白场景（空铁轨、远去的车、夕阳），只放「完」+ 日期地点。

## 生成与落盘

- ImageGen 返回的路径是随机名，复制改名为 `images/NN.png`（封面 `00_cover.png`，封底 `17_back.png`）。
- 保留无损 PNG。PDF 约 80–90MB 是正常体积；用户偏好保真，默认不压缩，需要时再单独出压缩版。
