# 北大湖 · 乘索与滑行 | 2026-12-17

用桌面 Chrome 直接打开 Ride.html，无需联网。原工程保留在上级目录。默认进入 C 索吊椅，左下换线。拖动画面可转头；「俯看索下」看侧前方，「回正」恢复。进度条可拖动，支持暂停、重新出发和 1/2/4 倍速。下方 m 是视点的近似海拔，不是离地高度。线路之间独立跳转，不代表可以在该位置直接换乘。

- C 索看阳光大道、坡面上的人、标志杆和林缘；H 索看酒店侧，出发后可转头看山下，两侧有 D16、D17；G 索看并行的大 G 和大顶子山方向，可对照 D10、D9。B 索上到高海拔林带。
- 选择「滑行」可沿 16 条线路之一自动下行，拖动看四周；「最陡百米」跳到模型中该段的中点，暂停可查看角度。S 或向下键可在滑行中减速。角度与百分数是同一段坡的两种表示，百分数不是度数。滑行速度用重力分量和简化阻力模拟，不是实滑记录，不具备自由选刃、压雪或碰撞模拟。
- Beidahu.blend 保留完整林木与静态索道模型。时间轴 1、41、81、121、161、201、241、281 帧分别是全景、雪具中心、追风、南楼山、G 索、酒店、C 索、D9。用 F12 查看；动态乘索与仪表在 Ride.html。Beidahu.glb 为不含林木的交换底模。

## 索道对照

|线路|本次设备表现|依据与限制|
|---|---|---|
|C|4 人敞开吊椅|导览图；模拟 4 m/s|
|B、H|6 人敞开吊椅|导览图；模拟 4 m/s|
|5|按图绘为 2 人吊椅|[Skiresort](https://www.skiresort.com/en/ski-resort/beidahu/ski-lifts/l113255/) 标 4 人，未解决，模拟 2.4 m/s|
|UU|4 人敞开吊椅|仅作改造前对照，模拟 2.2 m/s|
|G|6 人吊厢|原线，与大 G 区分；中站未精确重建|
|大 G、D、E、K、J、M、O|8 人吊厢|大 G 采用开通报道及设备资料；封闭类型统一模拟 5 m/s|
|A、新 UU|8 人吊厢|导览图及开板资料，按站区估位，不据此判断开放|

共 15 个可切换条目，包括旧线和计划方案。13 条采用公开地图端点，未取得逐塔坐标、逐跨弧垂、实时速度或当日开放数据。座位冲突不外推，所有速度均为模拟，不把设备上限当常态。近景座舱是表现结构，并非设备 CAD。参考：[导览图与实景](https://66ski.com/5/bdhbk3.html)、[雪场攻略](https://66ski.com/5/beidahuguide.html)、[吉林省政府雪季报道](http://jl.gov.cn/yaowen/202611/t20261117_3686608.html)、[11 月 14 日现场报道](https://finance.sina.cn/2026-11-14/detail-iniysztc4012586.d.html?vt=4)、[8 人吊厢](https://m.thepaper.cn/newsdetail_forward_34488092)、[厂家资料](https://www.sinomach.com.cn/xwzx/zgsdt/2024_qydt/202412/t20241224_502585.html)。原文选段在 lift-research/evidence.json。

## 数据与精度

- summary.csv：49 条或分段，42 条关联公开地图 way，7 条为手绘示意。标示长度和模型沿线长分列，分段和全程不可混比。H18 旧官网 4264 m、新图 6655 m，本次地图线模型 4477 m，不代表已包含扩建全段。参考 [度假区官网](https://www.beidahu.com/about/6.html)。FIS 登记及历史编号见 grade-research，仅涉及部分赛段。
- grades.csv：沿水平折线每 20 m 取样并附终点。用相邻 100 m 水平里程的首尾高差计算纵坡，靠近端点平移窗口。坡角 = atan(纵坡百分数 / 100)。最陡窗口按 2 m 间隔搜索模型剖面，是区间平均而非瞬时最大值。仪表按路径采样插值，数值有舍入差。A 为 [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) z13，B 为 [Copernicus GLO-30](https://registry.opendata.aws/copernicus-dem/) N43 E126，模型用 A 插值并局部平整；B 仅交叉对照。两者可能受林冠、站房、制图时间和道路偏位影响，差值不是误差界。采样步长不等于实测精度，横坡无实测，雪质、视野、结冰、人流和个人技术都会改变难度。
- transects.csv：每条索线上行侧每 0.5% 采样一次。以雪道中心线与设定半宽估计是否在脚下；左右显示 240 m 内符合方向的最近中心线平面距离，不表示必然看得见。小图上方指向上站，浅线是雪道，金色是所乘索线。林地、雪滩等为场景分类，林相与建筑参考卫星图及照片近似重建，不是每棵树实测或逐线实拍。不可作现场导航、开放或安全判断。
- 线位 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，经 OpenSnowMap 与 [Xionia](https://xionia.com/snow-atlas/piste-maps-r1/xionia-beidahu-ski-resort-pistes-r1.geojson)，源时间 2026-09-30。osm.geojson、ids.json、trails.txt、lifts.txt 和衍生地图数据库按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。Copernicus WorldDEM-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018 provided under COPERNICUS by the European Union and ESA. All rights reserved.
