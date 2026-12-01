"""将 AI团队_商品素材 zip 解压后的真实商品 xlsx 转为前端演示数据包 static/data/product-evidence.js。
用法：python3 scripts/build_product_evidence.py /tmp/goods_sample
选取 5 个导购 query × 前 4 个商品，字段完整保留（售后等长文本按要点截断）。
"""
import glob
import json
import os
import re
import sys

import openpyxl

SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/goods_sample'
OUT = os.path.join(os.path.dirname(__file__), '..', 'static', 'data', 'product-evidence.js')
PICK = ['091', '092', '095', '108', '112']  # 蜂花洗发水 / YSL粉气垫 / 波司登羽绒服 / 千元女包 / 范思哲香水
PER_QUERY = 4
NONE = '（本商品无此项数据）'


def bullets(text, limit=None):
    """'· a：b\\n· c：d' → ['a：b', ...]；• 开头同理"""
    if not text or text == NONE:
        return []
    items = [re.sub(r'^[·•\d.\s]+', '', ln).strip() for ln in str(text).split('\n') if ln.strip()]
    return items[:limit] if limit else items


def attr_pairs(text):
    out = []
    for ln in bullets(text):
        m = re.match(r'^([^：:]{1,20})[：:](.*)$', ln)
        if m:
            out.append([m.group(1).strip(), m.group(2).strip()])
        else:
            out.append(['', ln])
    return out


def first_img(text):
    if not text or text == NONE:
        return ''
    m = re.search(r'https?://[^\s（(]+', str(text))
    return m.group(0) if m else ''


queries, products = [], {}
for prefix in PICK:
    dirs = [d for d in glob.glob(os.path.join(SRC, prefix + '_*')) if os.path.isdir(d)]
    if not dirs:
        continue
    d = dirs[0]
    question = os.path.basename(d).split('_', 1)[1]
    skus = []
    for f in sorted(glob.glob(os.path.join(d, '*.xlsx')))[:PER_QUERY]:
        wb = openpyxl.load_workbook(f, data_only=True)
        ws = wb.worksheets[0]
        fields = {row[2]: row[4] for row in ws.iter_rows(min_row=2, values_only=True) if row[2]}
        g = lambda k: (str(fields[k]).strip() if fields.get(k) not in (None, '') else '')
        sku = g('商品编号') or os.path.basename(f).replace('.xlsx', '')
        products[sku] = {
            'sku': sku,
            'title': g('商品标题'),
            'link': g('商品访问链接'),
            'brand': g('品牌名称'),
            'brandEn': g('品牌英文名'),
            'cats': [g('一级品类'), g('二级品类'), g('三级品类')],
            'price': g('当前售价'),
            'marketPrice': g('市场价'),
            'discount': g('折扣力度'),
            'vipPrice': g('会员价信息'),
            'colors': bullets(g('可选颜色')),
            'sizes': bullets(g('各颜色可售尺码')),
            'attrs': attr_pairs(g('商品属性')),
            'reason': g('推荐理由'),
            'sellingPoints': bullets(g('商品卖点')),
            'audience': bullets(g('适用人群')),
            'afterSale': bullets(g('商品售后服务'), 6),
            'platformService': bullets(g('平台服务保障'), 6),
            'coupons': [] if g('可用优惠券') in ('', NONE) else bullets(g('可用优惠券')),
            'gifts': [] if g('赠品信息') in ('', NONE) else bullets(g('赠品信息')),
            'promos': [] if g('在售促销场次') in ('', NONE) else bullets(g('在售促销场次')),
            'image': g('商品主图（方图）'),
            'imageV': g('商品主图（竖图）'),
            'imageSet': [u for u in re.findall(r'https?://[^\s（(]+', g('方图集'))][:6],
            'crawledAt': g('抓取时间'),
        }
        skus.append(sku)
    queries.append({'qid': prefix, 'question': question, 'skus': skus})

data = {'queries': queries, 'products': products}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as fp:
    fp.write('/* 真实商品证据包（AI团队_商品素材_30个query 抽样 5 query × 4 商品，scripts/build_product_evidence.py 生成）*/\n')
    fp.write('window.WB_PRODUCT_EVIDENCE = ' + json.dumps(data, ensure_ascii=False) + ';\n')
print('queries:', len(queries), '| products:', len(products), '| bytes:', os.path.getsize(OUT))
