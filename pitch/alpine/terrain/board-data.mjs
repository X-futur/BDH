const history='https://mp.weixin.qq.com/s?__biz=MjM5NzYyNDQ1Mg==&mid=2649580755&idx=1&sn=a6c70ae029b39ce4fe2786e58d53432e'
const opening='https://m.thepaper.cn/newsdetail_forward_34488092'
const engineering='https://www.sinomach.com.cn/xwzx/zgsdt/2024_qydt/202412/t20241224_502585.html'
const lift=(rate,basis,note,url)=>({rate,basis,note,url})
const published=rate=>lift(rate,'历史提速','雪场节假日提速公告，非当日实速。',history)
const future=lift(5,'模拟估值','开板资料仅确认新建 8 人吊厢。未查到索速，暂参照同场吊厢。',opening)
export const specs={
 A:future,B:published(4),C:published(4),D:published(5),E:published(5),
 UU:lift(2.5,'同线估值','改造前。U 索档案的 678 m 长、88 m 高差相符，但座位数不同，仅作参考。','https://www.skiresort.ch/skigebiet/sky-mountain-beidahu/liftebahnen/l113256/'),
 新UU:future,
 '5':lift(2.4,'模拟估值','导览图为双人吊椅。第三方档案为四人脱挂、5 m/s，型号冲突，保留原模拟值。','https://www.skiresort.com/en/ski-resort/beidahu/ski-lifts/l113255/'),
 G:published(5),
 大G:lift(6,'厂家上限','按北起院 F 索最大运行速度模拟，不代表常态速度。',engineering),
 H:published(4),K:published(5),J:published(5),M:published(5),
 O:lift(6,'设备参数','Skiresort 的 O 索设备档案标称值，未取得运行实测。','https://www.skiresort.ch/skigebiet/beidahu/liftebahnen/l124676/')
}
export const levels={
 初级道:['●','#067644','#96f0b9'],初中级道:['◐','#087378','#90f2ea'],
 中级道:['■','#1257a5','#a4d7ff'],中高级道:['◆','#603580','#eed1ff'],
 高级道:['◆','#19232e','#ffbc88'],连接道:['↔','#635548','#eee1bf']
}
const mixed=new Set(['D8','D13闪电道','H18南楼大道','D14青云大道'])
// 北大湖 2026–27 导览图雪道表（../../../references/spec.jpg），全道均宽，单位 m。
// width 和 half 用于建模，不能用来补齐未公布的宽度。
const meanWidths=Object.freeze({
 阳光大道:100,凌云大道:40,平步大道:35,回A下雪道:33,H10追风大道:38,星光大道:32,
 H5:25,H6岗梁道:30,H7:25,H11:55,H12:50,H13:45,H15:45,H16慕雪道:40,H18南楼大道:35,
 追光道:35,D3:40,D4:45,D5昆仑大道:32,林海雪原:10,D8:40,D9:40,D10:35,D11:32,D12:50,
 D13闪电道:12,D14青云大道:45,D15逍遥大道:12,挑战者之路:25,
 D16:40,D17:35,D18:35,D19:40,D20:40,D21:30,D22:40,D23:70,蘑菇道:40,
 D24:40,D25:40,D26:40,D27:40,D28:40,飞湖道:25,D29:40,D30:50,D30之字线:15,D30下段:50
})
export function annotate(data){
 for(const r of data.lifts){
  if(!specs[r.name])throw Error('未知索道 '+r.name)
  Object.assign(r,specs[r.name])
 }
 for(const r of data.trails){
  r.meanWidth=Object.hasOwn(meanWidths,r.name)?meanWidths[r.name]:null
  r.level=r.name==='林海雪原'?'连接道':mixed.has(r.name)?'初中级道':[null,'初级道','中级道','中高级道','高级道'][r.grade]
  if(!levels[r.level])throw Error('等级缺失 '+r.name)
  ;[r.symbol,r.levelColor,r.ink]=levels[r.level]
 }
 return data
}
export function clock(seconds){
 const t=Math.max(0,Math.ceil(seconds))
 return Math.floor(t/60)+':'+String(t%60).padStart(2,'0')
}
