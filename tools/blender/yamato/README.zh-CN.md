# 大和号 · 1945 年 4 月

[English](README.md) | **中文**

单舰展览取最后一次出航时的完整外观。模型采用米制，水线为零。造型函数的 x 向横、y 朝艏、z 向上；共用网格工具写入 Blender 时翻转纵轴，导出的 GLB 在网页中以 +Z 朝艏、+Y 向上。甲板局部高程取自纵向站位。全长 263 米、最大宽度 38.9 米取自[吴市海事历史科学馆公布的数据](https://yamato-museum.com/yamato-data/)。

![网页中的全舰](全舰预览.webp)

田宫 78025 英文商品页的 11 张图及其对应的模型修改见[逐图比对记录](田宫78025逐图比对.md)。[全舰与水线](田宫比对-全舰.jpg)和[舰桥、舰艉与炮塔](田宫比对-近景.jpg)两张图板使用相同机位对照首版灰模与交付模型。

## 史料与复原

| 部位 | 所见与建模决定 | 依据 |
| --- | --- | --- |
| 整舰与时期 | 1945 年 4 月 7 日航拍可辨舰体长轴、上层建筑的位置和转向时的舰影。按照出航外观重建完整舰体，照片中的烟柱、横倾与损伤属于拍摄时刻。 | 美国海军 NH 62581，约克城号舰载机拍摄。[图注与原照](https://www.ibiblio.org/hyperwar/OnlineLibrary/photos/sh-fornv/japan/japsh-xz/yamato-n.htm) |
| 艏部与主炮塔 | 前部两炮塔呈阶梯状，前脸向后倾，炮根有浅色帆布套。低位塔前可见缆盘和挡浪板。在下凹的前甲板上按当地高度安置锚链、缆盘，再沿艏柱贴合菊纹。 | 田宫 78025，1∶350，2011 年，标明 1945 年 4 月形态。[前甲板近照](https://d7z22c0gz59ng.cloudfront.net/cms/img/usr/item/7/78025/78025_4c7.jpg) |
| 舰桥与舯部 | 侧面可见桥楼上部的宽窗带，顶部测距仪向两侧伸出，背后有后倾单烟囱和独立桅杆。斜俯视可辨两舷开敞平台与圆拱护罩的层次。用立体框架表现雷达，烟囱顶部和支架留有透空。 | 田宫同套件。[舰桥侧面](https://d7z22c0gz59ng.cloudfront.net/cms/img/usr/item/7/78025/78025_4c4.jpg) · [舯部斜俯视](https://d7z22c0gz59ng.cloudfront.net/cms/img/usr/item/7/78025/78025_4c5.jpg) |
| 航空甲板与船底 | 舰艉斜俯视可见收拢的起重机、双侧弹射架及轨道汇合处。作业井和两舷开口做入舰体网格，井内陈列小艇。正艉照片用于核对两舷层次、螺旋桨与中线舵的相对关系。 | [田宫舰艉斜俯照](https://d7z22c0gz59ng.cloudfront.net/cms/img/usr/item/7/78025/78025_4c6.jpg) · [吴市馆藏 1∶10 模型正艉照](https://commons.wikimedia.org/wiki/File:Yamato_model_stern.JPG)，Nick-D 摄于 2008 年 10 月 16 日。 |

舰体水下横剖面、菊纹章尺寸与局部舾装间距按外观估计。木甲板使用风化木色，灰漆与船底红根据套件和常见涂装调色。黑白航拍难以判断当日甲板的深浅。栏杆、绳索和小型防空炮位按网页近景简化；收拢吊臂、空置弹射架与小艇为陈列姿态。

网页仅收录一幅历史照片 NH 62581，转为 WebP 并保留整幅图。档案目录将这组美军照片列为公有领域。田宫照片版权属田宫；正艉馆藏模型照片由 Nick-D 以 CC BY-SA 3.0 等许可发布。两者以链接列作造型参照。网格与旗面图案由本工程生成；木纹、涂装、粗糙度与法线的程序化贴图源复用相邻丹麦海峡工程的 `finishes.py`，均打包在原生工程与 GLB 中。

## 甲板人员、掩体与漆面

前甲板斜俯参考图可见半环形沙袋内的两处轻型炮位。模型在一、二号主炮塔旁复原低矮掩体，两层沙袋错缝堆放，中间留出人员通道。围袋尺度、反舷布置及局部间距按比例推定。[田宫 78025 前甲板近照](https://d7z22c0gz59ng.cloudfront.net/cms/img/usr/item/7/78025/78025_4c7.jpg)

12 名甲板人员复用中途岛展览中日方瞭望、通信、搬运与蹲姿作业的四组人物网格，双脚取所在甲板的局部高程。服装与动作是跨展项复用的陈列设定。点击“甲板值更”可近看望远镜、手持通话器和两层沙袋。

做旧集中在舷窗和锚孔下方的流痕、近水线的浅色盐迹、锚链和作业轨附近的磨痕，以及木甲板通道。木板缝、粗糙度和法线沿用原有纹理尺度；局部颜色随实际舰体坐标变化。做旧强度为陈列推定。[同机位精修对照](甲板与舷侧精修对照.jpg)

## 互动与配乐

首次操作机位、触碰展台或点击“开启展览声音”后，可分别控制配乐与环境声。环境声开关同时控制海浪和炮声。音乐与海浪取自项目的中途岛原创循环音轨，炮声复用展览的合成音效。音轨源见 [fleet_sound.py](../akagi/fleet_sound.py)。

“炮塔侧姿”机位把两座前主炮塔和前部副炮塔摆向远舷，塔座固定在甲板上。切换到其他机位时回到顺舰向姿态。炮管是炮座下的独立网格。点选炮位时，炮管沿自身轴线短促后坐，再滑回原位。炮塔外壳、炮座和帆布套留在原位，炮口火光跟随炮管。“主炮演示”可从任意机位切到前甲板体验。后坐幅度和复位节奏按网页观察距离设定。

“正侧”和“舰桥”机位可观察烟流从烟囱口升起，向舰艉扩散变淡。烟流复用中途岛展览的烟纹和着色器，与航行共用时钟。双舰对照中，榛名号的两道烟流分别接在各自的烟囱口。离线页内嵌烟流、烟纹和声光演示所需的资源。

## 航行与双舰对照

在中途岛舰船栏点“大和 · 榛名对照”，或在大和号展台选“双舰对照”。近处为 1945 年 4 月的大和号，远处为中途岛展览的 1942 年 6 月榛名号。两舰以米为单位同速并航，航线间隔 80 米。这是跨时期的外观对照。大和号可单独浏览，榛名号在首次选中对照时载入。

海面使用中途岛展的晨光、涌浪、风浪贴图与尾流。舰体按各自舰长和位置取样升沉、纵倾，艏部水花按两舷吃水线处的相对浪高和上升速度展开。全舰机位只跟随少量升沉，近机位则跟随舰体。桅顶和后桁的两面军舰旗共用内嵌旗面图案，白色长旒悬在后桁军舰旗下方。三幅旗布在各自的升旗索上随风起伏。四副螺旋桨绕各自桨毂转动，转速是展示设定。暂停航行后仍可环绕、缩放或切换机位。

舰艏锚孔改为贴着外板的椭圆围缘，锚冠和两片锚爪顺应舰艏向前收窄的宽度。舰艉吊架采用逐渐收窄的支柱、成对的吊索和吊钩。作业井两侧以斜梯衔接下层甲板，轨道边增设分格铺面。吊臂的轮廓、格栅与铺面分布参考模型的斜俯视图，吊索走向、梯级数量及铺面颜色为推定。[田宫 1∶350 舰艏右舷](https://d7z22c0gz59ng.cloudfront.net/cms/img/usr/item/7/78025/78025_4c1.jpg) · [Model Factory HIGH-GEARed，1∶700 最终型舰尾近照](https://high-geared.com/ijn-battleship-yamato-1945-700pitload-finished/) · [吴市海事历史科学馆，1∶10 馆藏模型航空甲板图解](https://yamatomuseum.securesite.jp/annex/wp-content/uploads/kaibou6_kannsaiki.pdf)

[舰艏、舰艉与旗面精修对照](航行展台精修对照.jpg) 使用同一展台在航行时钟零点拍摄。左右分别加载上一版与本版 GLB，固定舰体、机位、晨光和画幅。两舰在同一场景中的实际截图用于中途岛舰船栏的入口缩略图。

## 重建与浏览

从仓库根目录运行。下面的命令使用本机 Blender 应用路径，交付验证使用 Blender 5.3。

```sh
rtk /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P tools/blender/yamato/build.py
rtk make yamato-exhibit
rtk make run
```

生成的 `yamato.blend` 含分组的舰体、独立炮位及共享网格的值更人物。在线页读取 [yamato.glb](../../../runtime/yamato/yamato.glb)，从首页进入“大和号单舰展览”。浏览器也可直接打开生成的 `dist/yamato.html`。

## 同机位验收

### 舰桥、炮塔与舰艉的比例校准

将 1945 年 4 月航拍与 Alexpl 的同期形态侧俯视图对照。航拍用于确认舰体轴线和上层建筑顺序，侧俯视图按 263 米全长换算纵向站位。生成源码以舰体中点为零，艏向为正。一、二、三号主炮塔中心分别取约 +51、+29、−66 米，舰桥测距仪中心从 +12.7 米调整至 −4.3 米，烟囱出口中心取 −24.8 米，桅顶旗索取 −37.8 米。换算结果与各层高度是展览建模近似值。前段甲板仍可读出下凹和向艏柱抬升的曲线，航空甲板局部抬高以对齐侧视轮廓。[航拍档案](https://www.ibiblio.org/hyperwar/OnlineLibrary/photos/sh-fornv/japan/japsh-xz/yamato-n.htm) · [Alexpl 侧俯视图](https://commons.wikimedia.org/wiki/File:Yamato1945.png)

用 GuillaumeCote 的 BlendSwap 工程观察悬挑平台、斜撑和探照灯，用 tanklover 的 Sketchfab 模型交叉比对全舰轮廓、舯部和航空甲板。下载模型的舰装年代存在不确定性，按田宫最终型成品照片核定平台、吊架与作业井的形态。此次模型几何和材质均由项目源码生成。[GuillaumeCote，CC BY 3.0](https://blendswap.com/blend/5770) · [tanklover，CC BY 4.0](https://sketchfab.com/3d-models/yamato-d6c3ff1f15344a31b1120f48fd2718c5) · [田宫 78025](https://www.tamiya.com/english/products/78025/index.html)

[舰桥与舰艉精修对照](舰桥与舰艉精修对照.jpg)以同一个展页依次加载改动前后的 GLB 和烟流资产。各组固定机位、光照、航行时间与画幅。正侧看纵向站位与前塔高差，俯视看平台和航空甲板轨道，近景看舰桥平台与烟囱之间的留空，以及舰艉作业井围缘和收拢吊臂。

[灰模与成品对照板](灰模与成品.jpg) 由实际 WebGL 展页截图组成，左列为首轮灰模，右列为交付 GLB。两列沿用相同机位、日间光照、静止海面与画幅。第一行看前塔高差，第二行看两舷平台与舰艉轨道，第三行从正艏查中心线与锚孔，第四行看舰桥平台与雷达，第五行看弹射架支脚、吊臂与作业井。

重建灰模可在 Blender 命令末尾加 `-- --gray /tmp/yamato-gray.glb`。复查时让浏览器把本展的 GLB 请求替换为该文件，与原展页使用同一视窗。附加的正艏验收机位在网页坐标以 (0,18,81) 为观察目标，镜头偏移为 (0,7,107)。船底机位自动隐藏海面，可另查四轴推进和串列舵。

### 重建两张田宫对照板

两张对照板都取自展页本身。`tools/blender/yamato/capture_views.mjs` 通过 DevTools 协议驱动无头 Chrome：把航行钉在时钟零点，用请求拦截把 `runtime/yamato/yamato.glb` 换成灰模，只截画布区域。

```sh
rtk make run
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P tools/blender/yamato/build.py -- --gray /tmp/yamato-gray.glb
node tools/blender/yamato/capture_views.mjs --views bottom,side,full,waterline --out /tmp/yamato-gray --model /tmp/yamato-gray.glb
node tools/blender/yamato/capture_views.mjs --views bottom,side,full,waterline --out /tmp/yamato-new
rtk python3 skills/ww2-naval-modeling/scripts/compare_views.py 田宫比对-全舰.jpg --cell-width 756 \
  --before-label '首版灰模' --after-label '交付模型' \
  --pair '商品主图 · 舰底机位' /tmp/yamato-gray/bottom.png /tmp/yamato-new/bottom.png \
  --pair '细节 1 · 正侧机位' /tmp/yamato-gray/side.png /tmp/yamato-new/side.png \
  --pair '细节 2 · 全舰机位' /tmp/yamato-gray/full.png /tmp/yamato-new/full.png \
  --pair '细节 3 · 水线机位' /tmp/yamato-gray/waterline.png /tmp/yamato-new/waterline.png
```

各行按[逐图比对记录](田宫78025逐图比对.zh-CN.md)给出的田宫图序排列：第一块板为商品主图与细节 1 至 3，第二块板为细节 4 至 8。全船体那一行按船底机位的做法隐藏水面，细节 3 那一行保留海浪。对照板工具随内核仓库的建模技能提供，见 [compare_views.py](https://github.com/animagus32/ww2-fleet-core/blob/main/skills/ww2-naval-modeling/scripts/compare_views.py)，需要 Pillow。

初版交付检查涵盖 Blender 重开工程与内置贴图、首页进入展厅、八个机位与复位、窄屏双指缩放平移，以及通过本地文件打开单页并断网浏览模型及史料。

