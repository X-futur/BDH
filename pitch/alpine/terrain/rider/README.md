# Mei · 北大湖单板滑手

[三视图](Mei-views.png) · [桌面刻滑](1440-Carve.jpg) · [手机搓雪](390-Short.jpg)

在 Chrome 打开上一级的 Terrain.html。播放滑行时默认跟拍，拖动环看，V 切换第一视角，F 换前脚。按 WASD 或空格接管滑行，空格触发一次 Ollie，长按不连跳。手动滑行中点击暂停保留镜头和姿势，再次点击继续；自动模式暂停、到达终点或离开滑行时隐藏人物。播放时拖动进度会重新定位跟拍。手机可收起地图和速度面板。

## 资产与动作

Mei.blend 含 11 组网格、14 根骨骼，材质和服装可以单独编辑。选中骨架后在动作编辑器切换动作。Mei.glb 是可独立导入的米制蒙皮模型，含 6 个动作。Three.js 中通过 GLTFLoader 加载，用 AnimationMixer 播放 animations 中相应的片段。板头朝局部 +X，绕 Y 轴转 90° 后朝 -Z。用外层节点控制前进，沿模型局部 Z 镜像切换前脚。

1. Carve：刻滑，前刃屈踝、后刃沉髋，最大立刃角设为 48°。
2. Edge：走刃，较浅的 21° 立刃和缓弧。
3. Short：搓雪小回，板尾横扫，躯干反拧，雪雾加重。
4. Butter：平花，前后压板衔接两次 180° 转体。
5. Ollie：屈膝、压板尾、起跳、收腿、落地缓冲。
6. Spin360：预拧后腾空转体一周。

数字键 1 至 6 对应上面顺序。动作是根据姿态参考制作的循环动画，角度、腾空高度及节奏是设计值，不是实测、动捕或滑雪教学。follow.js 负责沿路线推进时的横移、板刃采样、地形适配、镜头和雪雾，独立 GLB 不包含这些场景逻辑。

## 观察依据

- [Snowboard Addiction 刻滑课](https://snowboardaddiction.com/blogs/training-education/11018837-how-to-carve-on-a-snowboard)：看了实拍动图分帧，观察换刃、髋部和手臂。未观看整段 YouTube 视频。
- [侧滑对照](https://snowboardaddiction.com/blogs/training-education/round-smooth-turns)：参考板尾和雪雾，非规范小回完整连续示范。
- [平花教学文字](https://snowboardaddiction.com/blogs/training-education/how-to-add-ollies-nollies-on-a-snowboard-buttering-step-4)：参考压板和小幅弹跳的衔接。
- [686 上衣](https://cdn.shopify.com/s/files/1/1343/2655/files/M5WN330_WHITE-COLORBLOCK_2.jpg?v=1787006142)、[雪裤](https://cdn.shopify.com/s/files/1/1343/2655/files/M5WN436_LIMESTONE-HEART_1_cc67c22e-3cba-48fc-9422-d21972bf45d5.jpg?v=1787001572)：宽松剪裁、拼袖、裤脚堆褶。
- [Glade 白盔](https://cdn.shopify.com/s/files/1/1443/1260/files/tenmile_carousel_crops-14.jpg?v=1768260734)、[雪镜](https://cdn.shopify.com/s/files/1/1443/1260/files/adapt_3s_purple_midnight_navy.jpg?v=1789146094)、[ThirtyTwo 雪靴](https://cdn.shopify.com/s/files/1/0532/0278/0351/files/T.27.BTW.LDW.393-gallery-1.webp?v=1788484700)、[Union 固定器](https://cdn.shopify.com/s/files/1/0095/2254/4745/files/UN26_TRILOGY_VIOLET.jpg?v=1785333206)：护具和扣件结构。图片仅作参考，未打包到模型。

## 重建

从 terrain 目录运行。前两条会重新生成同名资产，修改过的 Blender 工程请另存。打包与测试复用当前工作区的 Three.js、esbuild、lucide 和 Playwright。

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P rider/mei.py
    /Applications/Blender.app/Contents/MacOS/Blender -b rider/Mei.blend -P rider/studio.py
    node snowboard.cjs
    node rider/check.cjs
    node verify.cjs
