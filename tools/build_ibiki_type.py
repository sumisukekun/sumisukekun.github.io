"""「いびきタイプ予想」ページ（質問＋結果8ページ＋SNS用画像）と sitemap を作る。
使い方: python3 tools/build_ibiki_type.py <snore-nudgeのwwwフォルダ>   動物の絵と名前はアプリの types.js から取る"""
import json, pathlib, sys
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = ROOT/'application/ibiki-tonton'
OUT = APP/'type'
BASE = 'https://sumisukekun.github.io/application/ibiki-tonton/'
STORE = 'https://apps.apple.com/jp/app/id6837640103'
js = (pathlib.Path(sys.argv[1])/'types.js').read_text()
EXTRA = {  # 結果ページのひとこと。体調や効果には触れない
 'hamster': ('となりの人が気づかないかも', '寝息だけの静かな夜になりそうなタイプ。自分では「かいてない」と思っていても、録音してみると小さな音が残っていることもあります。'),
 'cat': ('ときどき、ちょこっと', '軽い音がたまに出そうなタイプ。気になる夜と静かな夜の差を比べてみると、おもしろい発見があるかもしれません。'),
 'dog': ('寝ついた直後から全力', '布団に入ってすぐがにぎやかそうなタイプ。となりの人が寝つく前に始まっているかもしれません。'),
 'owl': ('みんなが寝静まったころに本番', '夜のまんなかに集まりそうなタイプ。自分では気づきにくい時間帯です。'),
 'rooster': ('朝が近づくほど元気', '明け方に向かって増えそうなタイプ。目覚ましより先に、家族を起こしているかもしれません。'),
 'whale': ('寄せては返す波のように', '静かな時間とにぎやかな時間が、一晩中くり返しそうなタイプ。寝返りのたびに変わっているのかもしれません。'),
 'bear': ('どっしり、長く、安定感', '同じ調子で長くつづきそうなタイプ。どれくらいの時間なのか、数字で見るとびっくりするかもしれません。'),
 'lion': ('寝室にひびく存在感', '音の大きさが自慢（？）のタイプ。家族から話を聞く前に、自分の耳で一度聞いてみませんか。'),
}
Q = [
 ('家族や友人に、いびきを言われたことは？', [('一度もない', {'hamster': 3}), ('たまに「小さくかいてた」', {'cat': 3}), ('よく言われる', {'whale': 1, 'bear': 1}), ('起こされたことがある', {'lion': 3}), ('ひとりで寝るので分からない', {'owl': 1, 'rooster': 1})]),
 ('布団に入ってから寝つくまでは？', [('5分もかからない', {'dog': 3}), ('15分くらい', {'whale': 1, 'cat': 1}), ('なかなか寝つけない', {'owl': 2}), ('日によってちがう', {'whale': 1, 'rooster': 1})]),
 ('いつもの寝かたは？', [('仰向けでほとんど動かない', {'bear': 3}), ('横向き', {'cat': 1, 'hamster': 2}), ('朝には向きが変わっている', {'whale': 3}), ('うつぶせ', {'owl': 1, 'rooster': 1})]),
 ('夜のお酒は？', [('ほとんど飲まない', {'hamster': 1, 'rooster': 1}), ('ときどき飲む', {'owl': 1, 'dog': 1}), ('よく飲む', {'bear': 2, 'lion': 1})]),
 ('旅行で大部屋。いちばん心配なのは？', [('寝てすぐ、かいてしまうこと', {'dog': 2}), ('夜中に自分だけうるさいこと', {'owl': 3}), ('朝方、みんなを起こすこと', {'rooster': 3}), ('音の大きさ', {'lion': 2}), ('とくに心配はない', {'hamster': 1, 'cat': 1, 'bear': 1})]),
]
def head(title, desc, url, img, up):
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{img}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="apple-itunes-app" content="app-id=6837640103">
  <link rel="icon" href="{up}img/favicon.png">
  <link rel="apple-touch-icon" href="{up}img/apple-touch-icon.png">
  <link rel="stylesheet" href="{up}style.css">
</head>
<body>
  <header class="nav"><div class="wrap">
    <a class="brand" href="{up}"><img src="{up}img/icon.png" alt="">AIいびきトントン</a>
    <nav><a href="{up}">アプリの紹介</a></nav>
  </div></header>
'''
def foot(up):
    return f'''  <footer><div class="wrap">
    <p><a href="{up}support.html">サポート</a><a href="{up}privacy.html">プライバシーポリシー</a><a href="https://businessmaker.net">運営：BusinessMaker</a></p>
    <p>質問の答えはこのページの中だけで使い、どこにも送信・保存しません。</p>
  </div></footer>
</body>
</html>
'''
NOTE = '<p class="disclaimer">質問の答えから選んだ、お楽しみの予想です。病気や体調の判定ではありません。眠っている間に呼吸が止まっていると言われた、日中に強い眠気がある、といった場合は医療機関に相談してください。AIいびきトントンは医療機器ではありません。</p>'
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1200, 'height': 630})
    g.set_content('<body></body>')
    g.evaluate("s=>{const e=document.createElement('script');e.textContent=s+';window.T=TYPES;window.S=typeSvg';document.body.append(e)}", js)
    T = g.evaluate('T.map(t=>({...t,svg:S(t.id,220)}))')
    ids = [t['id'] for t in T]
    # 全ての答え方を数えて、どのタイプにも偏りすぎず届くか確かめる
    import itertools, collections
    cnt = collections.Counter()
    for c in itertools.product(*[q[1] for q in Q]):
        s = collections.Counter()
        for _, w in c: s.update(w)
        cnt[max(ids, key=lambda i: (s[i], -ids.index(i)))] += 1
    tot = sum(cnt.values()); print({i: f'{cnt[i]/tot:.0%}' for i in ids})
    assert all(cnt[i] / tot > .04 for i in ids)
    css = '''<style>*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;background:linear-gradient(#0b1030,#232f73);color:#fff;font-family:"Noto Sans CJK JP",sans-serif;display:flex;align-items:center;gap:50px;padding:0 70px}svg{width:400px;height:auto;flex:none}
      small{font-size:34px;color:#c9d0f5;font-weight:700}h1{font-size:70px;line-height:1.25;margin:10px 0 14px;font-weight:900;white-space:nowrap}p{font-size:32px;line-height:1.5}.a{margin-top:30px;font-size:26px;color:#ffd36e;font-weight:700}</style>'''
    (OUT/'img').mkdir(parents=True, exist_ok=True)
    for t in T:
        g.set_content(css + f'{t["svg"]}<div><small>わたしのいびきタイプ予想は</small><h1 style="color:{t["color"]};font-size:{62 if len(t["name"])>8 else 70}px">{t["name"]}</h1><p>{EXTRA[t["id"]][0]}</p><p class="a">5問でわかる｜AIいびきトントン</p></div>')
        assert g.evaluate('document.documentElement.scrollWidth') <= 1200, t['name']
        g.screenshot(path=str(OUT/f'img/{t["id"]}.jpg'), type='jpeg', quality=88)
    g.set_content(css + '<style>body{flex-direction:column;justify-content:center;gap:34px;text-align:center}.r{display:flex;gap:18px}.r svg{width:122px}h1{font-size:82px}</style><div><h1>あなたのいびきは<span style="color:#ffd36e">何タイプ？</span></h1><p>5つの質問で、8種類の動物から予想します</p></div><div class="r">' + ''.join(t['svg'] for t in T) + '</div><p class="a" style="margin:0">無料・登録なし｜AIいびきトントン</p>')
    g.screenshot(path=str(OUT/'img/quiz.jpg'), type='jpeg', quality=88)
    b.close()
data = json.dumps([[q, [[a, w] for a, w in o]] for q, o in Q], ensure_ascii=False)
(OUT/'index.html').write_text(head('いびきタイプ予想｜あなたのいびきは8種類のどの動物？', '5つの質問に答えるだけで、あなたのいびきを8種類の動物から予想します。無料・登録なし。家族や友だちの分もどうぞ。', BASE+'type/', BASE+'type/img/quiz.jpg', '../') + f'''  <main class="quiz">
    <h1>あなたのいびきは<em>何タイプ？</em></h1>
    <p class="lead">5つの質問で、8種類の動物から予想します。無料・登録なし。</p>
    <div id="q" aria-live="polite"><noscript>このページを使うには JavaScript を有効にしてください。</noscript></div>
    <h2>8種類のいびきタイプ</h2>
    <div class="types">{''.join(f'<a href="{t["id"]}/">{t["svg"]}<b>{t["name"]}</b><span>{t["when"]}</span></a>' for t in T)}</div>
    {NOTE}
  </main>
  <script>
  const Q={data}, IDS={json.dumps(ids)}, box=document.getElementById('q'); let i=0, score={{}}, hist=[];
  function draw(){{
    const [q,opts]=Q[i];
    box.innerHTML='<div class="bar"><i style="width:'+(i/Q.length*100)+'%"></i></div><p class="n">質問 '+(i+1)+' / '+Q.length+'</p><h3>'+q+'</h3><div class="opts">'+opts.map((o,k)=>'<button type="button" data-k="'+k+'">'+o[0]+'</button>').join('')+'</div>'+(i?'<button type="button" class="prev">前の質問に戻る</button>':'');
  }}
  box.onclick=e=>{{
    if(e.target.matches('.prev')){{i--;hist.pop();draw();return;}}
    const k=e.target.dataset.k; if(k===undefined)return;
    hist.push(Q[i][1][k][1]); i++;
    if(i<Q.length){{draw();return;}}
    score={{}}; hist.forEach(w=>Object.entries(w).forEach(([t,n])=>score[t]=(score[t]||0)+n));
    const best=IDS.reduce((a,b)=>(score[b]||0)>(score[a]||0)?b:a);
    location.href=best+'/#r';
  }};
  window.addEventListener('pageshow',e=>{{if(e.persisted){{i=0;hist=[];draw();}}}});
  draw();
  </script>
''' + foot('../'))
from urllib.parse import quote
for t in T:
    i = t['id']; url = f'{BASE}type/{i}/'; msg = f'わたしのいびきタイプ予想は「{t["name"]}」でした。あなたは何タイプ？ #いびきタイプ'
    (OUT/i).mkdir(exist_ok=True)
    (OUT/i/'index.html').write_text(head(f'{t["name"]}｜いびきタイプ予想', f'{EXTRA[i][0]}。5つの質問で、あなたのいびきを8種類の動物から予想します。', url, f'{BASE}type/img/{i}.jpg', '../../') + f'''  <main class="quiz result" style="--c:{t["color"]}">
    <p class="n">いびきタイプ予想</p>
    <div class="animal">{t["svg"]}</div>
    <h1>{t["name"]}</h1>
    <p class="catch">{EXTRA[i][0]}</p>
    <p class="lead">{EXTRA[i][1]}</p>
    <div class="share">
      <a href="https://twitter.com/intent/tweet?text={quote(msg)}&amp;url={quote(url, safe='')}" target="_blank" rel="noopener">Xでシェア</a>
      <a href="https://social-plugins.line.me/lineit/share?url={quote(url, safe='')}" target="_blank" rel="noopener">LINEで送る</a>
    </div>
    <p><a href="../">自分もやってみる・もう一度やる</a></p>
    <div class="real">
      <h2>本当のタイプは、寝てみるとわかります</h2>
      <p>iPhoneアプリ「AIいびきトントン」は、枕元に置いて寝るだけ。AIがいびきを聞き分けて録音し、朝のレポートに、その夜の本当の「いびきタイプ」が出ます（無料）。いびきが続いたら、振動でお知らせします。</p>
      <a class="btn-store" href="{STORE}"><span><small>無料でダウンロード</small><b>App Store</b></span></a>
      <p class="note">Android版は「いびきタイプ」の対応を準備中です。</p>
    </div>
    {NOTE}
  </main>
''' + foot('../../'))
urls = [BASE, BASE+'support.html', BASE+'type/'] + [f'{BASE}type/{i}/' for i in ids]
(APP/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
