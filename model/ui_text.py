"""Wording pass over the pages that keep their original components (services, vouchers, news, enquiry). Facts unchanged."""
def once(s,x,y):
    assert s.count(x)==1,(s.count(x),x[:90]); return s.replace(x,y)
PAIRS=[
 # services index
 ('e("What We ","我们能"),u.jsx("span",{className:"text-primary",children:e("Do","做什么")})','e("All ","全部"),u.jsx("span",{className:"text-primary",children:e("services","服务")})'),
 ('e("From wedding transport to tank driving, car crushing to film production — twelve different ways to put real military hardware to work for you.","从婚礼接送到坦克驾驶，从碾车到影视拍摄，真正的军用装备有十二种玩法。")',
  'e("From wedding transport to car crushing and film work. Pick one for what is included, the questions people ask and a price.","从婚礼接送到碾车和影视拍摄。点开任意一项，查看包含内容、常见问题和价格。")'),
 # vouchers
 ('e("The greatest gift on ","地表最强"),u.jsx("span",{className:"text-primary",children:e("earth","礼物")})','e("Give someone ","送人一份"),u.jsx("span",{className:"text-primary",children:e("a tank day","坦克体验")})'),
 ('e("Tank driving. Car crushing. The ultimate prom arrival. A day they\'ll never forget. Printed certificates posted UK-wide, or digital vouchers emailed instantly.","开坦克、碾汽车、最拉风的舞会入场，让收礼人终生难忘。纸质券全英邮寄，电子券即时发送。")',
  'e("Tank driving, car crushing or a prom arrival. Printed certificates posted UK-wide, or digital vouchers sent by email.","开坦克、碾汽车，或者坐装甲车去舞会。纸质券全英邮寄，电子券通过邮件发送。")'),
 # the WeChat block only appears once there is a code to show
 ('function oS(){const e=Tt(),[n,r]=b.useState(!1);return u.jsxs("div",{children:[','function oS(){const e=Tt(),[n,r]=b.useState(!1);if(n)return null;return u.jsxs("div",{children:['),
]
def apply(s):
    for a,b in PAIRS: s=once(s,a,b)
    return s
