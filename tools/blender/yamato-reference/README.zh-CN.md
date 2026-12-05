# 大和号 · 双底模版

[English](README.md) | **中文**

Blender 工程（`yamato-reference.blend`） 与[展览用 GLB](../../../runtime/yamato-reference/yamato.glb) 均包含贴图。Blender 的两个集合按网格作者分组，三座主炮塔各有独立父对象。项目首页的「大和号 · 双底模版」打开本版，「大和号单舰展览」打开原来的 1945 年 4 月展项。

![新版全舰](全舰预览.webp)

## 底模与改动

| 来源 | 本版使用的部分 | 装配与材质 |
| --- | --- | --- |
| tanklover，《Yamato》，作品说明另署 Forever17th。[作品页](https://sketchfab.com/3d-models/yamato-d6c3ff1f15344a31b1120f48fd2718c5) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | 舰壳、甲板、舰桥、烟囱、航空作业区、其余舾装和原作涂装 | 按舰壳首尾统一到 263 米。在保留原有 UV 的情况下拆出四副螺旋桨，以各自桨毂为转轴。为原文件中失去透明通道的网面补画孔隙。 |
| GuillaumeCote，《Battleship Yamato》。[作品页](https://blendswap.com/blend/5770) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) · [随包许可](../../../参考模型/Battleship%20Yamato/BLENDSWAP_LICENSE.txt) | 三座主炮塔的塔壳、炮管、帆布套等外件，以及烟囱两侧的四座探照灯 | 移除舰体底模的对应部件，按座圈和灯座装配。塔壳重新展开并使用 tanklover 的炮塔涂装图集，炮管、帆布和灯具另配材质。 |

在线展台和 Blender 使用同一套网格。Blender 中舰艏朝 −Y、Z 向上，GLB 中舰艏朝 +Z、Y 向上。点击三座主炮塔可观看演示，船底机位可观察四副螺旋桨。烟流起点依据新网格的烟囱口调整。

## 时期与外观

原作舰壳和甲板的材质名称带有 `Yamato_1944`。展项采用两份底模的综合外观，舰装月份待考。1945 年 4 月 7 日航拍用于对照整舰轮廓。炮塔顶附属设备、做旧色调和网孔间距仍有不确定性。[NH 62581 航拍档案](https://www.ibiblio.org/hyperwar/OnlineLibrary/photos/sh-fornv/japan/japsh-xz/yamato-n.htm) · [田宫最后出航状态模型](https://www.tamiya.com/english/products/78025/index.html)

[新旧版同机位对照](两版对照.jpg)取自两版实际展览，使用相同的视口、镜头、航行时刻和晨光。正侧看舰桥与后桅的剪影，俯视看前甲板的收窄与舰艉轮廓。炮塔近景可检查塔壳与座圈，舰桥近景可辨认烟囱两侧的探照灯，舰艉近景可看轨道与作业井。

### 漆面与甲板

本版采用轻度服役的陈列外观。舷侧大块钢板保留冷灰色，锚区、接缝和舾装周围透出原贴图中的少量锈色。浅木甲板的板缝与常用通道略深，船底铁红漆带有轻微磨痕。灰漆的反光也略微收敛。新旧程度与漆色为展览取色。[与上一版新涂装的同机位对照](表面翻新对照.jpg)

构建脚本从下载包读取原始贴图，以亮度细节保留铆接、板缝与木纹，再对木材、钢板和船底分别着色。钢制附件和塔壳沿用同组灰漆，并带有柔和的漆面反光。[表面分区图](surface-zones.png)的绿色通道覆盖木甲板，红色通道覆盖船底防污漆。结合原色筛选可保留甲板上的金属座圈、深色开口与亮色标识。

## 重建与浏览

在仓库根目录运行，构建输入为 `参考模型/ijn-yamato-battleship/source/yamato.zip` 和 `参考模型/Battleship Yamato/`。脚本在临时目录还原旧版 BlendSwap 的相对库路径，再将部件转入新版工程。已用 Blender 5.3 重开工程，检查 47 张内嵌贴图和全部库依赖。

```sh
rtk /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -Y --python-exit-code 1 -P tools/blender/yamato-reference/build.py
rtk make yamato-reference-exhibit
rtk make run
```

本地服务入口为 `/yamato-reference.html`。可直接在浏览器中打开[在线展览](https://animagus32.github.io/ww2-fleet-yamato/)，模型、海面、声音和历史照片随页面打包。
